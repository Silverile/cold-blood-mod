"""Экспорт предоставленных карт CoC 1.4.22 из X-Ray v14 в glTF 2.0 (GLB)."""
import argparse
from collections import defaultdict, Counter
import io
import json
from pathlib import Path
import re
import struct
import subprocess

import numpy as np
from PIL import Image


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def u32(data, at=0):
    return struct.unpack_from('<I', data, at)[0]


def chunks(data):
    pos = 0
    while pos < len(data):
        tag, size = struct.unpack_from('<II', data, pos)
        pos += 8
        check(tag < 0x80000000 and pos + size <= len(data), 'Повреждённый или сжатый блок')
        yield tag, data[pos:pos+size]
        pos += size


def buffers(geom):
    # Декларации D3D9. Все три используемых формата имеют шаг 32 байта.
    v = geom[9]
    pos = 4
    vertices = []
    for _ in range(u32(v)):
        fields = []
        while True:
            stream, offset, kind, _, usage, index = struct.unpack_from('<HHBBBB', v, pos)
            pos += 8
            if stream == 255:
                break
            fields.append((offset, kind, usage, index))
        check(fields[:4] == [(0,2,0,0),(12,4,3,0),(16,4,6,0),(20,4,7,0)], fields)
        check(fields[4:] in ([(24,6,5,0),(28,6,5,1)], [(24,4,10,0),(28,6,5,0)],
                             [(24,7,5,0)]), fields)
        count = u32(v, pos)
        pos += 4
        raw = np.frombuffer(v, 'u1', count*32, pos).reshape(-1,32)
        pos += count*32
        xyz = raw.view('<f4')[:,:3].copy()
        xyz[:,2] *= -1
        normal = raw[:,[14,13,12]].astype('f') / 127.5 - 1
        normal[:,2] *= -1
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        tree = fields[4][1] == 7
        uv_start = 14 if fields[4][2] == 10 else 12
        uv = raw.view('<i2')[:,uv_start:uv_start+2].astype('f')
        if tree:
            uv /= 2048
        else:
            uv += raw[:,[19,23]] / 255.0
            uv /= 1024
        check(np.isfinite(xyz).all() and np.isfinite(normal).all(), 'NaN/Inf')
        vertices.append((xyz,normal,uv))
    check(pos == len(v), 'Размер VB')
    indices = []
    ib = geom[10]
    pos = 4
    for _ in range(u32(ib)):
        n = u32(ib,pos)
        indices.append(np.frombuffer(ib,'<u2',n,pos+4))
        pos += 4+2*n
    check(pos == len(ib), 'Размер IB')
    slides = []
    sw = geom[11]
    pos = 4
    for _ in range(u32(sw)):
        n = u32(sw,pos+16)
        check(n > 0, 'Пустой SWI')
        slides.append(struct.unpack_from('<IHH',sw,pos+20))
        pos += 20+8*n
    check(pos == len(sw), 'Размер SWI')
    return vertices, indices, slides


def pad(raw, char=b'\0'):
    return raw + char * (-len(raw) % 4)


class Scene:
    def __init__(self):
        self.data = bytearray()
        self.doc = dict(asset=dict(version='2.0', generator='Cold Blood CoC importer'),
                        scenes=[{'nodes':[]}], scene=0, nodes=[], meshes=[], accessors=[],
                        bufferViews=[])

    def add(self, group, item):
        items = self.doc.setdefault(group, [])
        items.append(item)
        return len(items)-1

    def view(self, raw):
        i = self.add('bufferViews',dict(buffer=0,byteOffset=len(self.data),byteLength=len(raw)))
        self.data.extend(pad(raw))
        return i

    def attr(self, values, position=False):
        is_index = values.ndim == 1
        values = np.ascontiguousarray(values, dtype='<u4' if is_index else '<f4')
        item = dict(bufferView=self.view(values.tobytes()),componentType=5125 if is_index else 5126,
                    count=len(values),type='SCALAR' if is_index else 'VEC'+str(values.shape[1]))
        self.doc['bufferViews'][item['bufferView']]['target'] = 34963 if is_index else 34962
        if position:
            item.update(min=values.min(axis=0).tolist(),max=values.max(axis=0).tolist())
        return self.add('accessors',item)

    def node(self, mesh, name, matrix=None):
        obj = dict(mesh=mesh,name=name)
        if matrix is not None:
            obj['matrix'] = matrix.flatten().tolist()
        self.doc['scenes'][0]['nodes'].append(self.add('nodes',obj))

    def save(self,path):
        self.doc['buffers'] = [dict(byteLength=len(self.data))]
        meta = pad(json.dumps(self.doc, separators=(',',':'), allow_nan=False).encode(), b' ')
        with path.with_suffix('.tmp').open('wb') as f:
            f.write(struct.pack('<4sIIII', b'glTF',2,28+len(meta)+len(self.data),len(meta),0x4e4f534a))
            f.write(meta)
            f.write(struct.pack('<I4s',len(self.data),b'BIN\0'))
            f.write(self.data)
        path.with_suffix('.tmp').replace(path)


def fetch(args, name, rel):
    target = args.raw / name / rel
    if not target.is_file():
        check(args.reader and args.core and args.maps, f'Нет {target}')
        target.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run([args.reader,args.core,args.maps/(name+'.db'),f'levels/{name}/{rel}',target],
                       stdout=subprocess.DEVNULL,check=True)
    return target


def collision(path, dest):
    raw = path.read_bytes()
    version,n,m = struct.unpack_from('<III',raw)
    check(version == 4 and len(raw)==36+12*n+16*m, 'Формат CFORM')
    p = np.frombuffer(raw,'<f4',n*3,36).reshape(-1,3).copy()
    f = np.frombuffer(raw,'<u4',m*4,36+12*n).reshape(-1,4)[:,:3]
    check(np.isfinite(p).all() and f.max()<n, 'Некорректная коллизия')
    # При сварке вершин X-Ray иногда оставляет треугольники с повтором индекса.
    f = f[(f[:,0]!=f[:,1]) & (f[:,1]!=f[:,2]) & (f[:,0]!=f[:,2])]
    p[:,2] *= -1
    scene = Scene()
    prim = dict(attributes={'POSITION':scene.attr(p,True)},indices=scene.attr(f[:,::-1].ravel()))
    scene.node(scene.add('meshes',dict(name='CFORM',primitives=[prim])),'CFORM')
    scene.save(dest)
    return dict(collision_triangles=len(f),removed_collision_faces=m-len(f),
                collision_min=p.min(axis=0).tolist(),collision_max=p.max(axis=0).tolist())


def convert(args, name):
    out = args.output / name
    out.mkdir(parents=True,exist_ok=True)
    level = dict(chunks(memoryview(fetch(args,name,'level').read_bytes())))
    geom = dict(chunks(memoryview(fetch(args,name,'level.geom').read_bytes())))
    check(level[1][0] == geom[1][0] == 14, 'Версия уровня')
    shaders = bytes(level[2][4:]).decode('cp1251').split('\0')[:-1]
    check(len(shaders)==u32(level[2]), 'Таблица шейдеров')
    vb, ib, slides = buffers(geom)
    scene = Scene()
    materials, trees, textures = {}, {}, {}
    batches = defaultdict(list)
    counts = Counter()
    normal_agree = [0,0]

    def material(sid):
        if sid in materials:
            return materials[sid]
        shader = shaders[sid]
        tex = shader.partition('/')[2].split(',')[0].replace('\\','/')
        pbr = dict(metallicFactor=0,roughnessFactor=0.9)
        if re.fullmatch(r'terrain/[\w-]+',tex):
            if tex not in textures:
                try:
                    dds = fetch(args,name,tex+'.dds')
                except subprocess.CalledProcessError:
                    textures[tex] = None
                else:
                    with Image.open(dds) as img:
                        png = io.BytesIO()
                        img.convert('RGB').save(png,format='PNG',compress_level=2)
                    image = scene.add('images',dict(bufferView=scene.view(png.getvalue()),mimeType='image/png'))
                    textures[tex] = scene.add('textures',dict(source=image))
            if textures[tex] is not None:
                pbr['baseColorTexture'] = dict(index=textures[tex])
        label = re.sub(r'[^\w]+','_',tex) or 'default'
        materials[sid] = scene.add('materials',dict(name=f'M_{name}_{sid}_{label}',
            pbrMetallicRoughness=pbr,doubleSided=True,extras={'xray_shader':shader}))
        return materials[sid]

    def primitive(sid,parts):
        arrays = list(zip(*parts))
        p,n,uv = [np.concatenate(a) for a in arrays[:3]]
        offsets = np.cumsum([0]+[len(a) for a in arrays[0][:-1]],dtype='u4')
        f = np.concatenate([i+off for i,off in zip(arrays[3],offsets)])
        a,b,c = p[f[::16]].transpose(1,0,2)
        dot = (np.cross(b-a,c-a)*n[f[::16,0]]).sum(axis=1)
        normal_agree[0] += int((dot>0).sum())
        normal_agree[1] += int((dot!=0).sum())
        return dict(attributes=dict(POSITION=scene.attr(p,True),NORMAL=scene.attr(n),
                                    TEXCOORD_0=scene.attr(uv)),
                    indices=scene.attr(f.reshape(-1)),material=material(sid))

    for visual, data in chunks(level[3]):
        c = dict(chunks(data))
        version, kind, sid = struct.unpack_from('<BBH',c[1])
        check(version==4 and kind in (0,1,2,6,7,11), (visual,version,kind))
        if kind in (1,6):  # Группы и дальние заменители уже учтённых объектов
            continue
        vid,base,n,iid,start,size = struct.unpack_from('<6I',c[21])
        if kind in (2,11):
            offset,triangles,used = (slides[u32(c[20])] if kind==11 else struct.unpack_from('<IHH',c[6],20))
            check(offset+3*triangles<=size and used<=n,'Окно LOD')
            start += offset
            size = 3*triangles
            n = used
        key = (vid,base,n,iid,start,size,sid)
        is_tree = kind in (7,11)
        counts['triangles_with_instances'] += size//3
        if not is_tree or key not in trees:
            p,norm,uv = [a[base:base+n] for a in vb[vid]]
            faces = ib[iid][start:start+size].reshape(-1,3)
            check(len(p)==n and faces.size==size and faces.max()<n, (name,visual,key))
            part = p,norm,uv,faces[:,::-1].astype('u4')
            counts['stored_triangles'] += len(faces)
            if is_tree:
                trees[key] = scene.add('meshes',dict(name=f'{name}_instance_{len(trees)}',
                                                       primitives=[primitive(sid,[part])]))
            else:
                batches[sid].append(part)
                counts['static_triangles'] += len(faces)
        if is_tree:
            matrix = np.frombuffer(c[12],'<f4',16).reshape(4,4).copy()
            matrix[2,:] *= -1
            matrix[:,2] *= -1
            check(np.isfinite(matrix).all() and np.allclose(matrix[:,3],[0,0,0,1]), 'Матрица')
            scene.node(trees[key],f'{name}_{visual}',matrix)
            counts['instances'] += 1
    # Ограничиваем число секций материала одного меша.
    ids = sorted(batches)
    for k in range(0,len(ids),32):
        label = f'{name}_static_{k//32:03d}'
        prims = [primitive(sid,batches[sid]) for sid in ids[k:k+32]]
        scene.node(scene.add('meshes',dict(name=label,primitives=prims)),label)
    scene.save(out/(name+'.glb'))
    stats = dict(name=name,**counts,materials=len(materials),terrain_textures=textures,
                 normal_agreement=normal_agree[0]/max(1,normal_agree[1]),
                 **collision(fetch(args,name,'level.cform'),out/(name+'_collision.glb')))
    (out/'report.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    (out/'materials.json').write_text(json.dumps({m['name']:m['extras']['xray_shader']
        for m in scene.doc['materials']},indent=2,ensure_ascii=False),encoding='utf8')
    print(name,counts['stored_triangles'],counts['instances'],round(stats['normal_agreement'],3),textures,flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ('maps','raw','output','core','reader'):
        parser.add_argument('--'+opt,type=Path,required=opt in ('raw','output'))
    parser.add_argument('levels',nargs='+')
    args = parser.parse_args()
    for level_name in args.levels:
        check(re.fullmatch('[a-z0-9_]+',level_name),level_name)
        convert(args,level_name)

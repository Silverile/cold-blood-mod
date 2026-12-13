"""Добавить базовые текстуры CoC к ранее экспортированным сценам GLB."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import re
import struct
from PIL import Image
from coc_maps import Scene, check


def index_files(directory):
    files = {}
    for table in sorted(directory.glob('textures.db*.index')):
        for line in table.read_bytes().decode('cp1251').splitlines():
            key, filename = line.split('\t')
            check(re.fullmatch(r'\d+\.dds', filename), filename)
            key = key.lower().removeprefix('textures\\').removesuffix('.dds')
            files[key] = directory / table.stem / filename
    check(files, 'Нет индексов DDS')
    return files


def parse(mat):
    shader, _, texture = mat['extras']['xray_shader'].partition('/')
    return shader.lower(), texture.split(',')[0].lower()


def encode(path, cache):
    name = hashlib.sha256(path.read_bytes()).hexdigest()
    dest = cache / (path.parent.name+'-'+path.stem+'-'+name+'.png')
    with Image.open(path) as image:
        check(image.format=='DDS',str(path))
        alpha = image.mode=='RGBA' and image.getextrema()[3][0]<255
        if not dest.exists():
            if not alpha:
                image = image.convert('RGB')
            image.save(dest,format='PNG',compress_level=2)
    return dest,alpha


def apply(scene,name,available,files):
    lookup = {}
    missing = set()
    counts = dict(total=0,terrain=0,matched=0,mask=0,blend=0)
    for mat in scene.doc['materials']:
        counts['total'] += 1
        pbr = mat['pbrMetallicRoughness']
        shader, tex = parse(mat)
        if 'baseColorTexture' in pbr:
            counts['terrain'] += 1
            continue
        if tex not in available:
            missing.add(tex)
            continue
        png,alpha = available[tex]
        if tex not in lookup:
            image = scene.add('images',dict(name=tex.replace('\\','_'),mimeType='image/png',
                                               bufferView=scene.view(png.read_bytes())))
            lookup[tex] = scene.add('textures',dict(source=image))
        pbr['baseColorTexture'] = dict(index=lookup[tex])
        counts['matched'] += 1
        if alpha and ('aref' in shader or 'leaf' in shader or 'objects_lod' in shader):
            mat.update(alphaMode='MASK',alphaCutoff=0.5)
            counts['mask'] += 1
        elif alpha and ('trans' in shader or shader.startswith('effects\\') or 'window' in shader):
            mat['alphaMode'] = 'BLEND'
            counts['blend'] += 1
        if tex+'_bump' in files:
            mat['extras']['xray_bump_source'] = tex+'_bump.dds'
    return dict(name=name,**counts,unique_dds=len(lookup),missing=sorted(missing))


def load_glb(path):
    scene = Scene()
    with path.open('rb') as f:
        magic,version,length,n,tag = struct.unpack('<4sIIII',f.read(20))
        check((magic,version,length,tag)==(b'glTF',2,path.stat().st_size,0x4e4f534a),path)
        scene.doc = json.loads(f.read(n))
        size,tag = struct.unpack('<I4s',f.read(8))
        check(tag==b'BIN\0' and size==scene.doc['buffers'][0]['byteLength'],path)
        scene.data = bytearray(size)
        check(f.readinto(scene.data)==size and not f.read(1),path)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source','output','textures','cache'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('levels',nargs='*')
    args = parser.parse_args()
    check(args.source.resolve()!=args.output.resolve(),'Выберите отдельный каталог вывода')
    args.cache.mkdir(parents=True,exist_ok=True)
    args.output.mkdir(parents=True,exist_ok=True)
    files = index_files(args.textures)
    names = args.levels or sorted(p.parent.name for p in args.source.glob('*/materials.json'))
    check(names,'Нет карт')
    available = {}
    stats = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        for name in names:
            check(re.fullmatch('[a-z0-9_]+',name),name)
            scene = load_glb(args.source/name/(name+'.glb'))
            needed = {parse(m)[1] for m in scene.doc['materials']} & (files.keys() - available.keys())
            # Два разных имени могут указывать на идентичные пиксели.
            results = pool.map(lambda key: encode(files[key],args.cache),sorted(needed))
            available.update(zip(sorted(needed),results))
            report = apply(scene,name,available,files)
            dest = args.output / name
            dest.mkdir(exist_ok=True)
            scene.save(dest/(name+'.glb'))
            (dest/'textures.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            stats.append(report)
            print(name,report['matched'],report['missing'],flush=True)
            del scene
    if not args.levels:
        with (args.output/'textures.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=stats[0].keys(),delimiter=';')
            writer.writeheader()
            writer.writerows(stats)


if __name__ == '__main__':
    main()

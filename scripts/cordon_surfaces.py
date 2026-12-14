"""Подготовить локальные материалы и мелкую геометрию деревни для UE."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from coc_textures import index_files, load_glb
from cordon_pilot import Scene, read_array

ROOT = Path(r'F:\ColdBlood')
OUT = ROOT / 'Assets/Pilot/Surfaces'
OUT.mkdir(parents=True, exist_ok=True)
files = index_files(ROOT / 'References/TextureSources')
mask = Image.open(files[r'terrain\terrain_escape_mask'])
mask.convert('RGB').save(OUT / 'Road.png')
rough = dict(wood=.78, mtl=.55, briks=.88, crete=.86, roof=.73, wall=.82,
             door=.7, floor=.74, tile=.52, veh=.58)


def unpack(key):
    # X-Ray хранит компоненты нормали в A, B и G.
    name = 'N_' + key.replace('\\', '_')
    path = OUT / (name + '.png')
    if not path.exists():
        with Image.open(files[key + '_bump']) as tex:
            _, z, y, x = tex.split()
            Image.merge('RGB', (x, y, z)).save(path)
    return name


def materials():
    result = {}
    scene = load_glb(ROOT / 'Assets/Pilot/CBCordon/CBCordon.glb')
    for mat in scene.doc['materials']:
        key = mat['extras']['xray_shader'].split('/')[1].split(',')[0].lower()
        kind = key.split('\\')[0]
        if kind in rough and key+'_bump' in files and 'alphaMode' not in mat:
            result[mat['name']] = [unpack(key), rough[kind]]
    for layer in ('earth', 'grass', 'asphalt', 'sand'):
        key = 'detail\\detail_grnd_' + layer
        Image.open(files[key]).convert('RGB').save(OUT / (layer + '.png'))
        unpack(key)
    (OUT / 'materials.json').write_text(json.dumps(result, indent=2))
    print(len(result), 'materials')
    return scene


def scatter(scene):
    rng = np.random.default_rng(42)
    batches = [[] for _ in range(5)]
    road = np.asarray(mask)
    for mesh in scene.doc['meshes']:
        for p in mesh['primitives']:
            if '_268_terrain_' not in scene.doc['materials'][p['material']]['name']:
                continue
            v = read_array(scene, p['attributes']['POSITION'])
            uv = read_array(scene, p['attributes']['TEXCOORD_0'])
            idx = read_array(scene, p['indices']).reshape(-1, 3)
            for face in idx[np.linalg.norm(v[idx].mean(1), axis=1) < 52]:
                a, b, c = v[face]
                area = np.cross(b-a, c-a)[1] / 2
                if area <= 0:
                    continue
                weights = rng.dirichlet([1,1,1], rng.poisson(area*9))
                for pos, tex in zip(weights @ v[face], weights @ uv[face]):
                    x, y, z = pos
                    if x*x+z*z > 43**2:
                        continue
                    u, w = (tex * 2048).astype(int)
                    _, _, blue, alpha = road[w,u]
                    if alpha > 70:
                        continue
                    if blue > 80:
                        if rng.random() < .18:
                            stone(batches[3+rng.integers(2)], pos, rng)
                        continue
                    # Пятна травы, с редкими просветами у дороги и у входа.
                    patch = np.sin(x*.81+z*.37)+np.sin(z*1.83-x*.32)+np.sin(x*2+z)
                    if patch < -.55 or (abs(x)<1.9 and 0<z<26):
                        continue
                    tuft(batches[rng.integers(3)], pos, rng, .13+.045*patch)
    out = Scene()
    colors = [[.12,.105,.032],[.19,.145,.05],[.075,.083,.027],[.115,.103,.08],[.22,.19,.15]]
    parts = []
    for j, tris in enumerate(batches):
        xyz = np.asarray(tris).reshape(-1,3)
        print(j, len(tris))
        assert len(tris)
        mat = out.add('materials', dict(name=f'CBField{j}', doubleSided=True,
            pbrMetallicRoughness=dict(baseColorFactor=colors[j]+[1], metallicFactor=0,roughnessFactor=.9)))
        parts.append(dict(attributes=dict(POSITION=out.attr(xyz,True)),
                          indices=out.attr(np.arange(len(xyz))),material=mat))
    out.node(out.add('meshes',dict(name='CBVerge',primitives=parts)), 'CBVerge')
    out.save(OUT / 'CBVerge.glb')


def tuft(batch, pos, rng, size):
    for angle in rng.uniform(0, 6.283, 7):
        dx, dz = np.cos(angle), np.sin(angle)
        d = np.array([dx,0,dz])
        w = np.array([dz,0,-dx])*rng.uniform(.005,.011)
        root = pos + d*rng.uniform(.01,.105) - [0,.013,0]
        height = rng.uniform(.48,1.35)*size
        mid = root + d*height*.22 + [0,height*.6,0]
        tip = root + d*height*.6 + [height*.15,height,0]
        batch.extend([(root-w,root+w,mid+w*.6),(root-w,mid+w*.6,mid-w*.6),(mid-w*.6,mid+w*.6,tip)])


def stone(batch, pos, rng):
    size = rng.uniform(.012,.065)
    ring = [pos+size*np.array([np.cos(a),.06,.7*np.sin(a)]) for a in np.arange(6)*np.pi/3]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        batch.extend([(a,pos+size*np.array([.16,.52,0]),b),(b,pos-[0,size*.4,0],a)])


if __name__ == '__main__':
    scatter(materials())

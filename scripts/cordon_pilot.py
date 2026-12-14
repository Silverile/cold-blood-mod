"""Участок деревни для проверки импорта Cold Blood. Только GLB из coc_maps.py."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
from coc_maps import Scene, check
from coc_textures import load_glb


def read_array(scene, index):
    info = scene.doc['accessors'][index]
    view = scene.doc['bufferViews'][info['bufferView']]
    shape = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[info['type']]
    dtype = {5126: '<f4', 5125: '<u4'}[info['componentType']]
    count = info['count'] * shape
    check(count*4 == view['byteLength'] and 'byteStride' not in view, 'Формат буфера')
    return np.frombuffer(scene.data, dtype, count, view['byteOffset']).reshape(-1, shape)


def make_tile(source, target, center, radius=None):
    original = load_glb(source)
    result = Scene()
    materials, textures = {}, {}
    batches = {}
    count = 0

    def copy_material(index):
        if index in materials:
            return materials[index]
        mat = deepcopy(original.doc['materials'][index])
        link = mat['pbrMetallicRoughness'].get('baseColorTexture')
        if link is not None:
            old = link['index']
            if old not in textures:
                img = deepcopy(original.doc['images'][original.doc['textures'][old]['source']])
                view = original.doc['bufferViews'][img['bufferView']]
                start = view['byteOffset']
                img['bufferView'] = result.view(original.data[start:start+view['byteLength']])
                textures[old] = result.add('textures', {'source': result.add('images', img)})
            link['index'] = textures[old]
        materials[index] = result.add('materials', mat)
        return materials[index]

    # Матрицы экземпляров запекаются в координаты, чтобы импортировать только меши.
    for node in original.doc['nodes']:
        transform = np.asarray(node.get('matrix', np.eye(4))).reshape(4,4).T
        a, t = transform[:3,:3], transform[:3,3] - center
        for primitive in original.doc['meshes'][node['mesh']]['primitives']:
            attrs = primitive['attributes']
            bounds = original.doc['accessors'][attrs['POSITION']]
            lo, hi = np.array(bounds['min']), np.array(bounds['max'])
            mid = a @ ((lo+hi)*0.5) + t
            half = np.abs(a) @ ((hi-lo)*0.5)
            if radius is not None and np.any(np.abs(mid[[0,2]]) > radius + half[[0,2]]):
                continue
            xyz = read_array(original, attrs['POSITION']) @ a.T + t
            indices = read_array(original, primitive['indices']).reshape(-1,3)
            def append_faces(cell, selected):
                use, remap = np.unique(selected.ravel(), return_inverse=True)
                data = {'POSITION': xyz[use]}
                if 'NORMAL' in attrs:
                    norms = read_array(original, attrs['NORMAL'])[use] @ np.linalg.inv(a)
                    data['NORMAL'] = norms/np.linalg.norm(norms, axis=1, keepdims=True)
                    data['TEXCOORD_0'] = read_array(original, attrs['TEXCOORD_0'])[use]
                if np.linalg.det(a) < 0:
                    remap = remap.reshape(-1,3)[:,::-1]
                cell.setdefault(primitive.get('material'), []).append((data, remap.ravel()))

            if radius is None:
                # Один треугольник принадлежит ровно одному сектору, включая границы.
                cells = np.floor(xyz[indices].mean(axis=1)[:,[0,2]] / 250).astype(int)
                keys, groups = np.unique(cells, axis=0, return_inverse=True)
                for group, key in enumerate(keys):
                    selected = indices[groups.ravel() == group]
                    append_faces(batches.setdefault(tuple(key), {}), selected)
                    count += len(selected)
                continue

            keep = np.ones(len(indices), dtype=bool)
            for axis in (0,2):
                v = xyz[:,axis][indices]
                keep &= (v.min(axis=1)<=radius) & (v.max(axis=1)>=-radius)
            if keep.any():
                append_faces(batches, indices[keep])
                count += int(keep.sum())

    check(count>0, 'Нет геометрии в заданной области')
    def section(sid, pieces):
        attr = {k:result.attr(np.concatenate([d[k] for d,_ in pieces]), k=='POSITION')
                for k in pieces[0][0]}
        offsets = np.cumsum([0]+[len(d['POSITION']) for d,_ in pieces[:-1]])
        faces = np.concatenate([r+start for (_,r),start in zip(pieces,offsets)])
        part = dict(attributes=attr,indices=result.attr(faces))
        if sid is not None:
            part['material'] = copy_material(sid)
        return part
    for cell in (batches.values() if radius is None else [batches]):
        sections = [section(sid, pieces) for sid, pieces in cell.items()]
        for i in range(0,len(sections),32):
            label = f"{target.stem}_{len(result.doc.get('meshes', [])):02}"
            mesh = result.add('meshes',dict(name=label,primitives=sections[i:i+32]))
            result.node(mesh,label)
    result.save(target)
    return dict(triangles=count,materials=len(materials),meshes=len(result.doc['meshes']),
                size=target.stat().st_size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', type=Path)
    parser.add_argument('--full', action='store_true')
    args = parser.parse_args()
    name = 'CBCordon' if args.full else 'CBVillage'
    dest = args.assets/'Pilot'/name
    dest.mkdir(parents=True,exist_ok=True)
    # Отметка земли вычислена на сетке CFORM под центром участка.
    origin = np.array([-210., -19.838584, 138.])
    radius = None if args.full else 30
    report = dict(origin_gltf_m=origin.tolist(),radius_m=radius)
    for folder,suffix in [('CoC-Textured',''),('CoC','_collision')]:
        src = args.assets/folder/'l01_escape'/f'l01_escape{suffix}.glb'
        dst = dest/f'{name}{suffix}.glb'
        report[dst.name] = make_tile(src,dst,origin,radius)
    (dest/'pilot.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)

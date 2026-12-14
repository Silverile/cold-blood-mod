"""Статическая поза предметов CoC из локальных индексов --props."""
import argparse
import re
import struct
from pathlib import Path
import numpy as np
from coc_maps import Scene, chunks, check, u32
from coc_textures import index_files, encode


def parts(raw):
    a = {}
    for tag, payload in chunks(raw):
        a[tag] = payload
        # У части файлов после скелета есть посторонние байты.
        if tag == 9:
            break
    check(a[1][0] == 4, 'OGF version')
    if 9 in a:
        for _, child in chunks(a[9]):
            yield from parts(child)
        return
    tex = bytes(a[2]).split(b'\0')[0].decode('cp1251').lower()
    data = a[3]
    fmt, count = struct.unpack_from('<II', data)
    # Шаг, смещение позиции и UV для 1–4 костей в исходной позе.
    fmt = {0x12071980: 1, 0x240e3300: 2}.get(fmt, fmt)
    stride, pos, uv = {1:(60,0,48), 2:(64,4,56), 3:(70,6,62), 4:(76,8,68)}[fmt]
    check(len(data) == 8+stride*count, f'format {fmt}')
    v = np.ndarray((count,6), '<f4', data, 8+pos, (stride,4))
    coords = np.ndarray((count,2), '<f4', data, 8+uv, (stride,4))
    p = v[:, :3] * [1, 1, -1]
    normal = v[:, 3:6] * [1, 1, -1]
    normal /= np.maximum(1e-8, np.linalg.norm(normal, axis=1, keepdims=True))
    f = np.frombuffer(a[4], '<u2', u32(a[4]), 4)
    if 6 in a:
        start, tris, _ = struct.unpack_from('<IHH', a[6], 20)
        check(start+tris*3 <= len(f), 'SWI')
        f = f[start:start+tris*3]
    check(f.max() < count, 'index')
    yield tex, p, normal, coords, f.reshape(-1, 3)[:, ::-1]


def export(name, data, files, out):
    scene = Scene()
    primitives = []
    for i, (tex, p, n, uv, faces) in enumerate(data):
        png, _ = encode(files[tex], out)
        image = scene.add('images', dict(name=f'T_{name}_{i}', mimeType='image/png',
                                         bufferView=scene.view(png.read_bytes())))
        texture = scene.add('textures', dict(source=image))
        mat = scene.add('materials', dict(name=f'M_{name}_{i}', doubleSided=True,
            pbrMetallicRoughness=dict(baseColorTexture=dict(index=texture),
                                      metallicFactor=0, roughnessFactor=.85)))
        attr = dict(POSITION=scene.attr(p, True), NORMAL=scene.attr(n), TEXCOORD_0=scene.attr(uv))
        primitives.append(dict(attributes=attr, indices=scene.attr(faces.ravel()), material=mat))
    scene.node(scene.add('meshes', dict(name=name, primitives=primitives)), name)
    scene.save(out/(name+'.glb'))


def inventory(root):
    for table in sorted(root.glob('props?.txt')):
        for line in table.read_text('utf-8-sig').splitlines():
            key, filename = line.split('\t')
            check(re.fullmatch(r'\d+\.ogf', filename), filename)
            yield key, root/table.stem/filename


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('models', nargs='+')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    files = index_files(args.source)
    for model in args.models:
        [path] = [path for key, path in inventory(args.source) if Path(key).stem == model]
        export(model, parts(path.read_bytes()), files, args.output)
        print(model)

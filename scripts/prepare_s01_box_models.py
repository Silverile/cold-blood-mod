#!/usr/bin/env python3
"""Make visible copies of unpacked CoC inventory-box OGF models, preserving geometry/collision."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
GHOST = b'glow\\glow_ghost'
TEXTURE = b'prop\\prop_dangerbox_2'
SHADER = b'models\\model'


def chunks(data):
    offset = 0
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError('Truncated OGF chunk header')
        key, size = struct.unpack_from('<II', data, offset)
        end = offset + 8 + size
        if end > len(data):
            raise ValueError('Truncated OGF chunk')
        yield key, data[offset + 8:end]
        offset = end


def pack(key, payload):
    return struct.pack('<II', key, len(payload)) + payload


def visible_copy(data):
    changed = 0
    def model(blob):
        nonlocal changed
        result = []
        for key, payload in chunks(blob):
            if key == 9:  # OGF_CHILDREN, containing one chunk per child model
                payload = b''.join(pack(child, model(body)) for child, body in chunks(payload))
            elif key == 2:  # OGF_TEXTURE: texture and shader, both zero-terminated
                fields = payload.split(b'\0')
                if fields[:2] != [GHOST, b'models\\model_aref']:
                    raise ValueError('Unexpected material; refusing to alter unknown model')
                payload = TEXTURE + b'\0' + SHADER + b'\0'
                changed += 1
            result.append(pack(key, payload))
        return b''.join(result)
    original = dict(chunks(data))
    if struct.unpack_from('<I', original[13])[0] != 1:
        raise ValueError('Expected native one-bone inventory-box model')
    ik = original[16]
    shape_offset = ik.index(b'\0', 4) + 1
    shape, flags = struct.unpack_from('<HH', ik, shape_offset)
    if shape != 1 or flags & 1:
        raise ValueError('Expected pickable box collision shape')
    output = model(data)
    if changed != 1:
        raise ValueError(f'Expected exactly one ghost material, got {changed}')
    transformed = dict(chunks(output))
    assert original.keys() == transformed.keys()
    for key in original:
        if key != 9:
            assert original[key] == transformed[key], f'Unexpected top-level change {key}'
    # Within children, all geometry, indices, bounds and other chunks remain exact.
    for (a, old), (b, new) in zip(chunks(original[9]), chunks(transformed[9])):
        assert a == b
        for (c, x), (d, y) in zip(chunks(old), chunks(new)):
            assert c == d and (c == 2 or x == y)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chip-source', type=Path, required=True, help='unpacked equipment_box_01_case.ogf')
    parser.add_argument('--ledger-source', type=Path, required=True, help='unpacked equipment_box_03_case.ogf')
    args = parser.parse_args()
    directory = ROOT / 'mod/gamedata/meshes/cb/s01'
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for role, source in [('chip_box', args.chip_source), ('ledger_box', args.ledger_source)]:
        raw = source.read_bytes()
        output = visible_copy(raw)
        destination = directory / (role + '.ogf')
        destination.write_bytes(output)
        records.append({'role': role, 'source': source.name, 'source_sha256': hashlib.sha256(raw).hexdigest(),
                        'output': str(destination.relative_to(ROOT)), 'output_sha256': hashlib.sha256(output).hexdigest(),
                        'bytes': len(output), 'shape': 'one pickable box bone; original IK/geometry unchanged'})
    report = ROOT / 'tools/engine_tests/cb_s01_box_models.json'
    metadata = json.loads(report.read_text()) if report.exists() else {}
    metadata.update({'source': 'installed CoC meshes.db; native inventory_box visuals in all.spawn',
                     'material': {'texture': TEXTURE.decode(), 'shader': SHADER.decode()},
                     'models': records, 'runtime': 'Not game-tested'})
    report.write_text(json.dumps(metadata, indent=2) + '\n')
    print('Prepared 2 visible native inventory-box model copies; only material chunks changed')


if __name__ == '__main__':
    main()

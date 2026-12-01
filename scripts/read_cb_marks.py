#!/usr/bin/env python3
"""Read cb_tp's ASCII LTX and print decoded names and coordinates as JSON."""
import argparse
import configparser
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    ini = configparser.ConfigParser(interpolation=None)
    ini.read_string(args.file.read_text(encoding='ascii'))
    if ini.get('meta', 'version') != '1' or ini.get('meta', 'names') != 'utf8_hex':
        parser.error('Unsupported cb_marks format')
    points = []
    for section in ini.sections():
        if section == 'meta':
            continue
        if not section.startswith('point_'):
            parser.error(f'Unknown section: {section}')
        point = {'name': bytes.fromhex(section[6:]).decode('utf-8'), 'level': ini[section]['level']}
        for key in ('x', 'y', 'z', 'game_vertex', 'level_vertex'):
            if key in ini[section]:
                value = ini.getfloat(section, key)
                point[key] = int(value) if key.endswith('_vertex') else value
        point['entry_only'] = 'x' not in point
        points.append(point)
    print(json.dumps(points, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

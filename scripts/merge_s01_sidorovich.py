#!/usr/bin/env python3
"""Append one actor_dialog to the original Sidorovich descriptor, preserving all other bytes."""
import argparse
from pathlib import Path
import re


def merge(data):
    pattern = rb'(<specific_character\b[^>]*\bid="esc_2_12_stalker_trader"[^>]*>)(.*?)(</specific_character>)'
    found = list(re.finditer(pattern, data, re.S))
    if len(found) != 1:
        raise ValueError('Expected exactly one native Sidorovich specific_character')
    match = found[0]
    body = match.group(2)
    dialog = b'<actor_dialog>cb_s01_contact</actor_dialog>'
    if dialog in body:
        return data
    newline = b'\r\n' if b'\r\n' in data else b'\n'
    return data[:match.start(3)] + b'    ' + dialog + newline + b'    ' + data[match.start(3):]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_bytes(merge(args.base.read_bytes()))

#!/usr/bin/env python3
"""Create half-offset/2x2 diagnostic PNGs without modifying the input texture.

Standard library only. Supports non-interlaced RGB8/RGBA8 PNGs. Edge statistics
are diagnostics, not proof of visually seamless tiling. Output files are previews,
not repaired textures, and must not be used as material inputs.
"""

import argparse
import json
from pathlib import Path
import struct
import zlib


def read_png(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG")
    pos, compressed, header = 8, [], None
    while pos < len(data):
        size = struct.unpack(">I", data[pos:pos + 4])[0]
        tag, payload = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + size]
        crc = struct.unpack(">I", data[pos + 8 + size:pos + 12 + size])[0]
        if zlib.crc32(tag + payload) & 0xFFFFFFFF != crc:
            raise ValueError("PNG CRC mismatch")
        if tag == b"IHDR":
            header = struct.unpack(">IIBBBBB", payload)
        if tag == b"IDAT":
            compressed.append(payload)
        pos += size + 12
    if header is None:
        raise ValueError("Missing IHDR")
    width, height, depth, color, compression, filtering, interlace = header
    if width < 2 or height < 2:
        raise ValueError("Texture must be at least 2 by 2 pixels")
    if depth != 8 or color not in (2, 6) or any((compression, filtering, interlace)):
        raise ValueError("Only non-interlaced RGB8/RGBA8 PNGs supported")
    channels = 3 if color == 2 else 4
    stride = width * channels
    raw = zlib.decompress(b"".join(compressed))
    if len(raw) != height * (stride + 1):
        raise ValueError("Unexpected PNG scanline length")
    rows, previous = [], bytearray(stride)
    for y in range(height):
        offset = y * (stride + 1)
        mode = raw[offset]
        if mode > 4:
            raise ValueError("Invalid PNG filter")
        row = bytearray(raw[offset + 1:offset + 1 + stride])
        for x in range(stride):
            left = row[x - channels] if x >= channels else 0
            above = previous[x]
            upper_left = previous[x - channels] if x >= channels else 0
            if mode == 0:
                prediction = 0
            elif mode == 1:
                prediction = left
            elif mode == 2:
                prediction = above
            elif mode == 3:
                prediction = (left + above) // 2
            else:
                target = left + above - upper_left
                distances = (abs(target - left), abs(target - above), abs(target - upper_left))
                prediction = (left, above, upper_left)[distances.index(min(distances))]
            row[x] = (row[x] + prediction) & 255
        rows.append(bytes(row))
        previous = row
    return width, height, channels, rows


def write_png(path, width, height, channels, rows):
    def chunk(tag, payload):
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", width, height, 8, 2 if channels == 3 else 6, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row for row in rows)))
                     + chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    width, height, channels, rows = read_png(args.source)
    args.output.mkdir(parents=True, exist_ok=True)
    names = {name: args.output / f"{args.source.stem}_{name}.{extension}"
             for name, extension in (("half_offset", "png"), ("repeat_2x2", "png"), ("seam_metrics", "json"))}
    if args.source.resolve() in [path.resolve() for path in names.values()]:
        parser.error("Outputs must not overwrite input")
    xoffset, yoffset = (width // 2) * channels, height // 2
    shifted = [rows[(y + yoffset) % height][xoffset:] + rows[(y + yoffset) % height][:xoffset]
               for y in range(height)]
    write_png(names["half_offset"], width, height, channels, shifted)
    write_png(names["repeat_2x2"], width * 2, height * 2, channels, [row + row for row in rows] * 2)
    def pixel_difference(first, second):
        return sum(abs(first[c] - second[c]) for c in range(3)) / 3
    horizontal = sum(pixel_difference(row[:channels], row[-channels:]) for row in rows) / height
    vertical = sum(pixel_difference(rows[0][x:x + channels], rows[-1][x:x + channels])
                   for x in range(0, width * channels, channels)) / width
    # Compare with ordinary adjacent pixels at several interior scanlines.
    interior_h = sum(pixel_difference(row[x - channels:x], row[x:x + channels])
                     for row in rows[::max(1, height // 16)]
                     for x in range(channels, width * channels, channels))
    h_count = len(rows[::max(1, height // 16)]) * (width - 1)
    sample_columns = list(range(0, width * channels, max(1, width // 16) * channels))
    interior_v = sum(pixel_difference(rows[y - 1][x:x + channels], rows[y][x:x + channels])
                     for y in range(1, height) for x in sample_columns)
    metrics = {"source": str(args.source), "width": width, "height": height,
               "mode": "RGB8" if channels == 3 else "RGBA8",
               "alpha_range": [min(row[c] for row in rows for c in range(3, len(row), 4)),
                               max(row[c] for row in rows for c in range(3, len(row), 4))] if channels == 4 else None,
               "edge_mean_absolute_rgb_difference_0_255": {"left_right": horizontal, "top_bottom": vertical},
               "sampled_interior_adjacent_mean_difference": {"horizontal": interior_h / h_count,
                                                            "vertical": interior_v / ((height - 1) * len(sample_columns))},
               "note": "Diagnostic only; inspect half-offset center cross and 2x2 repetition visually."}
    names["seam_metrics"].write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False))


if __name__ == "__main__":
    main()

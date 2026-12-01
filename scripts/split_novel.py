#!/usr/bin/env python3
"""Split the supplied UTF-8 novel, ignoring its duplicate table of contents.

Run from any directory: python3 scripts/split_novel.py
For another book, pass --source PATH --output DIRECTORY. For example, from
the project root:
  python3 scripts/split_novel.py \
    --source 'Glushkov_Roman_[S_T_A_L_K_E_R_#16]_Svintsovyiy_zakat.txt' \
    --output tools/chapters/book2
Omitting both arguments retains the first book's source and output defaults.
All offsets count Unicode characters; line numbers are one-based. Chapter files
include their heading. first_line is the first nonblank line after the heading.
Front/back matter are preserved separately so the source can be reconstructed.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "Glushkov_Roman_[S_T_A_L_K_E_R_#10]_Holodnaya_krov.txt"
HEADING = re.compile(r"^Глава ([1-9][0-9]*)[ \t]*$", re.MULTILINE)
# The first book's export has an empty notes section after the final separator.
TRAILER = re.compile(r"\n\* \* \*\n(?:[ \t]*\n)*notes\n(?:[ \t]*\n)*Notes\n[ \t\n]*\Z")


def split_text(text):
    headings = list(HEADING.finditer(text))
    starts = [i for i, match in enumerate(headings) if match.group(1) == "1"]
    if len(starts) != 1:
        raise ValueError("Expected exactly one standalone 'Глава 1' body heading")
    # In both supplied books the TOC starts with 'Роман ГлушковГлава 1'.
    # All standalone headings before the real chapter 1 belong to that TOC.
    headings = headings[starts[0]:]
    numbers = [int(match.group(1)) for match in headings]
    if numbers != list(range(1, len(headings) + 1)):
        raise ValueError(f"Chapter headings are not a consecutive sequence: {numbers}")
    trailer = TRAILER.search(text, headings[-1].end())
    body_end = trailer.start() if trailer else len(text)
    parts = [("front_matter", 0, "Вступительные материалы", "00_front_matter.txt", 0, headings[0].start())]
    for i, match in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else body_end
        content = text[match.end():end]
        if not content.strip():
            raise ValueError(f"Chapter {i + 1} has no body")
        parts.append(("chapter", i + 1, match.group().strip(), f"{i + 1:02d}_glava_{i + 1}.txt", match.start(), end))
    if trailer:
        parts.append(("back_matter", len(headings) + 1, "Пустая секция notes экспорта", f"{len(headings) + 1:02d}_back_matter.txt", body_end, len(text)))
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE,
                        help="UTF-8 input file (default: first book)")
    parser.add_argument("--output", type=Path, default=ROOT / "tools" / "chapters",
                        help="Output directory (default: tools/chapters for first book)")
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    raw = source.read_bytes()
    # Strict decoding: never silently replace characters or guess a legacy codec.
    text = raw.decode("utf-8")
    parts = split_text(text)
    if any(output / part[3] == source for part in parts) or output / "index.json" == source:
        raise ValueError("Output must not overwrite the source")
    index = {
        "schema_version": 1,
        "source": source.name,
        "source_encoding": "utf-8",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_chars": len(text),
        "chapter_count": sum(part[0] == "chapter" for part in parts),
        "chapters": [],
        "auxiliary": [],
    }
    output.mkdir(parents=True, exist_ok=True)
    for kind, number, title, filename, start, end in parts:
        chunk = text[start:end]
        lines = chunk.splitlines()
        first_line = next((line for line in (lines[1:] if kind == "chapter" else lines) if line.strip()), "")
        (output / filename).write_bytes(chunk.encode("utf-8"))
        item = {"number": number, "title": title, "file": filename,
                "chars": len(chunk), "first_line": first_line,
                "start_line": text.count("\n", 0, start) + 1,
                "start_char": start, "end_char": end, "kind": kind}
        index["chapters" if kind == "chapter" else "auxiliary"].append(item)
    (output / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {index['chapter_count']} chapters and {len(index['auxiliary'])} auxiliary sections to {output}")


if __name__ == "__main__":
    main()

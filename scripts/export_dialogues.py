#!/usr/bin/env python3
"""Export slice-01 Markdown rows to an intermediate CSV, NOT a TextTool import.

Run from any directory; override --source and --output as needed. Text is
preserved verbatim after trimming table cell padding and unescaping table pipes.
Conditions, stage directions and effects are authoring notes, not executable code.
"""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "docs/design/slice-01-dialogues.md"
DEFAULT_OUTPUT = ROOT / "mod/text/slice01_ru.csv"
ID_PATTERN = re.compile(r"CB_S01_[A-Z0-9]+_[0-9]{3}\Z")
DEFINITION = re.compile(r"^\s*\|\s*`?(CB_S01_[A-Z0-9_]+)`?\s*\|", re.MULTILINE)
FIELDS = ("ID", "Speaker", "Text", "Comment")
IMPLICIT_SPEAKERS = {
    **{f"CB_S01_ORD_{n:03d}": "Document" for n in range(1, 4)},
    **{f"CB_S01_LED_{n:03d}": "Document" for n in range(1, 4)},
    **{f"CB_S01_AGR_{n:03d}": "Солдат" for n in range(10, 13)},
    "CB_S01_PRK_001": "UI",
    "CB_S01_PRK_002": "Kalter",
    "CB_S01_PDA_003": "Kalter",
    "CB_S01_PDA_032": "Kalter",
}


def cells(line):
    """Split escaped GFM pipes without interpreting other Markdown markup."""
    result, current = [], []
    for char in line.strip():
        if char == "|":
            slashes = len(current) - len("".join(current).rstrip("\\"))
            if slashes % 2:
                current.pop()
                current.append("|")
                continue
            result.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    result.append("".join(current).strip())
    if result and not result[0]:
        result.pop(0)
    if result and not result[-1] and not line.rstrip().endswith("|"):
        # A missing closing pipe must not conceal a missing final column.
        return result
    if line.rstrip().endswith("|"):
        result.pop()
    return result


def export_rows(text):
    rows, warnings = [], []
    headings, context = {}, []
    table_context, header = "", None
    in_fence = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)", line)
        if heading:
            depth = len(heading[1])
            headings = {level: value for level, value in headings.items() if level < depth}
            headings[depth] = heading[2]
            header, context = None, []
            continue
        if not line.lstrip().startswith("|"):
            header = None
            if line.strip() and line.strip() != "---":
                context.append(line.strip())
            continue
        values = cells(line)
        if values and values[0] == "ID":
            header = values
            if len(set(header)) != len(header) or not {"ID", "Текст"}.issubset(header):
                raise ValueError(f"Line {number}: invalid header {header}")
            if set(header) - {"ID", "Кто", "От", "Текст", "Эффект"}:
                raise ValueError(f"Line {number}: unsupported header {header}")
            table_context = " / ".join(headings.values())
            if context:
                table_context += " | Контекст перед таблицей (дословно): " + " ".join(context)
            context = []
            continue
        if not values or not values[0].strip("`").startswith("CB_S01_"):
            continue
        item_id = values[0].strip("`")
        if not ID_PATTERN.fullmatch(item_id) or header is None:
            raise ValueError(f"Line {number}: malformed or unheaded ID {item_id!r}")
        extra_effect = ""
        if len(values) != len(header):
            # Explicit, narrow exception in the supplied document. Never silently
            # discard extra cells or infer future unknown table formats.
            if item_id == "CB_S01_SID_041" and header == ["ID", "Кто", "Текст"] and len(values) == 4:
                extra_effect = values[-1]
                values = values[:-1]
                warnings.append(f"Line {number}: {item_id}: extra effect cell preserved in Comment")
            else:
                raise ValueError(f"Line {number}: expected {len(header)} cells, got {len(values)}")
        fields = dict(zip(header, values))
        spoken = fields["Текст"]
        if not spoken:
            raise ValueError(f"Line {number}: empty text for {item_id}")
        speaker = fields.get("Кто", fields.get("От", ""))
        if speaker == "К:":
            speaker = "Kalter"
        if not speaker:
            if item_id not in IMPLICIT_SPEAKERS:
                raise ValueError(f"Line {number}: no speaker mapping for {item_id}")
            speaker = IMPLICIT_SPEAKERS[item_id]
        notes = [f"Source line: {number}", table_context]
        effect = fields.get("Эффект", "") or extra_effect
        if effect:
            notes.append("Эффект (авторская заметка): " + effect)
        inline = re.match(r"^(\[[^\]]+\])", spoken)
        if inline:
            notes.append("Условие в исходном тексте: " + inline[1])
        rows.append(dict(zip(FIELDS, (item_id, speaker, spoken, " | ".join(notes)))))
    counts = Counter(row["ID"] for row in rows)
    duplicates = sorted(key for key, count in counts.items() if count > 1)
    if duplicates:
        raise ValueError("Duplicate IDs: " + ", ".join(duplicates))
    definitions = DEFINITION.findall(text)
    if not rows or Counter(definitions) != counts:
        raise ValueError("Source definition audit failed: missing, malformed or unexported IDs")
    return rows, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Output must not overwrite source")
    try:
        rows, warnings = export_rows(args.source.read_text(encoding="utf-8-sig"))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        # BOM makes Cyrillic readable in common Windows spreadsheet editors.
        with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"Export failed: {error}\n")
    for warning in warnings:
        print("WARNING: " + warning, file=sys.stderr)
    print(f"Exported {len(rows)} unique rows to {args.output} (intermediate CSV; not a verified TextTool import)")


if __name__ == "__main__":
    main()

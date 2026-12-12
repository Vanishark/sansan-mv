"""Fill the published glyph layout with a local two-column UTF-8 text file."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=ROOT / "lyrics.example.tsv")
    parser.add_argument("--replace", action="store_true", help="Overwrite the existing local glyph timeline")
    args = parser.parse_args()
    rows = json.loads((ROOT / "timeline/layout.json").read_text(encoding="utf-8"))
    lines = args.source.read_text(encoding="utf-8-sig").splitlines()
    if len(lines) != len(rows):
        parser.error(f"Expected {len(rows)} rows, found {len(lines)}")
    for number, (line, row) in enumerate(zip(lines, rows), 1):
        fields = line.split("\t")
        if len(fields) != 2 or not all(text.strip() for text in fields):
            parser.error(f"Line {number} requires Japanese text, a tab and the Chinese caption")
        jp, row["zh"] = fields
        jp = "".join(ch for ch in jp if ch not in "「」、" and not ch.isspace())
        slots = [g for g in row["glyphs"] if g["ch"] is None]
        if len(jp) != len(slots):
            parser.error(f"Line {number} expects {len(slots)} characters, found {len(jp)}")
        for ch, g in zip(jp, slots):
            # Only truthiness is used by the renderer. Do not invent phonetic readings.
            g["ch"] = ch
            g["reading"] = ch
    target = ROOT / "timeline/glyphs.json"
    if target.exists() and not args.replace:
        parser.error("timeline/glyphs.json already exists. Back it up before using --replace.")
    result = json.dumps(rows, ensure_ascii=False, indent=2)
    with target.open("w" if args.replace else "x", encoding="utf-8") as file:
        file.write(result + "\n")
    (ROOT / "assets").mkdir(exist_ok=True)
    print(f"Prepared {len(rows)} rows in {target}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""List the sentences of the source document that are not in the skills.

Usage: python3 tools/check_source.py <source.md>

Export the Google Doc as Markdown first. After a new version of the document,
the output is the list of new or changed sentences to move into the skills.
"""
import pathlib
import re
import sys


def norm(text):
    text = re.sub(r"\\(.)", r"\1", text)          # Google Docs escapes
    text = re.sub(r"^\s*(?:[-*]|\d+[a-z]?\.|[a-z]\))\s+", " ", text, flags=re.M)
    text = re.sub(r"_[^_\n]{1,60}\._ ", " ", text)  # labels added by the split
    text = re.sub(r"[*_`#|>\s-]+", " ", text)
    return text.strip()


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
if len(sys.argv) != 2:
    sys.exit(__doc__)
root = pathlib.Path(__file__).resolve().parent.parent / "skills"
pack = " \n ".join(norm(p.read_text(encoding="utf-8")) for p in sorted(root.rglob("*.md")))
source = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
total, missing = 0, []
for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*#|]|\\-|\d+\\?\.)\s?)", source):
    for sentence in re.split(r"(?<=[.!?:;])\s+", norm(block)):
        if len(sentence) < 12:
            continue
        total += 1
        if sentence not in pack:
            missing.append(sentence)
if not total:
    sys.exit("No sentence in this file. Was the document exported as Markdown?")
print(f"{total} sentences checked, {len(missing)} not in the skills")
for sentence in missing:
    print("-", sentence)
sys.exit(bool(missing))

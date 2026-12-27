#!/usr/bin/env python3
"""Colour the user lines of dialog cells in a Flight Book, and check them.

A dialog cell holds one turn per line: "A: ..." the agent, "U: ..." the user. User lines are bold
blue (#0000FF). A plain value write (update_values) leaves the whole cell black, also when the cell was
right before it. So never write a dialog that way:

1. Write or change dialogs: put the whole texts into a file
   {"sheetId": 575752966, "cells": {"C9": "A: Hello.\\nU: Hi.", "C10": "..."}}
   python3 dialog_cells.py write new.json     prints the requests for update_spreadsheet: text and
   colour in one write. Send them.
2. Read back with get_spreadsheet: ranges ["Test Cases!C9:C60"], fields
   ["sheets.properties", "sheets.data.startRow", "sheets.data.startColumn",
    "sheets.data.rowData.values.formattedValue", "sheets.data.rowData.values.textFormatRuns"].
   Save the answer to a file.
3. python3 dialog_cells.py check read.json [--translated]
   Exit code 0 when every user line is bold blue. With --translated (the agent's language is not
   English) every spoken line must also carry its English translation in brackets.
4. Cells that are black already: python3 dialog_cells.py fix read.json     prints the requests for the
   wrong cells only; they change the colour, never the text. Send them and go back to step 2.

Standard library only. Python 3.8 or newer.
"""
import json
import re
import sys

USER = re.compile(r"\s*U\s*:")
AGENT = re.compile(r"\s*A\s*:")
BLUE = {"bold": True, "foregroundColorStyle": {"rgbColor": {"blue": 1}}}
BLACK = {"bold": False, "foregroundColorStyle": {"rgbColor": {}}}


def u16(text):
    """Length as Google Sheets counts it: UTF-16 units (an emoji is two)."""
    return len(text.encode("utf-16-le")) // 2


def lines_of(text):
    """(start, line, is_user) for each line; a line with no prefix belongs to the speaker above."""
    start, user = 0, False
    for line in text.split("\n"):
        if USER.match(line):
            user = True
        elif AGENT.match(line):
            user = False
        yield start, line, user
        start += u16(line) + 1


def runs_for(text):
    runs, last = [], None
    for start, line, user in lines_of(text):
        if line and user != last:
            runs.append({"startIndex": start, "format": BLUE if user else BLACK})
            last = user
    return runs


def is_blue(fmt):
    colour = fmt.get("foregroundColorStyle", {}).get("rgbColor", fmt.get("foregroundColor", {}))
    return bool(fmt.get("bold")) and colour.get("blue", 0) > 0.9 and not (
        colour.get("red", 0) > 0.1 or colour.get("green", 0) > 0.1)


def wrong_lines(text, runs):
    """Lines whose look does not fit their speaker, at any point of the line."""
    runs = sorted(runs, key=lambda r: r.get("startIndex", 0))
    bad = []
    for start, line, user in lines_of(text):
        if not line.strip():
            continue
        end = start + u16(line)
        at_start = [r for r in runs if r.get("startIndex", 0) <= start]
        inside = [r for r in runs if start < r.get("startIndex", 0) < end]
        # No run at the start of the line: its first characters have the cell's own look, plain black.
        looks = [is_blue(r.get("format", {})) for r in at_start[-1:] or [{}]] + [
            is_blue(r.get("format", {})) for r in inside]
        if any(look != user for look in looks):
            bad.append(line.strip())
    return bad


def dialog_cells(answer):
    """(sheet title, sheet id, row, column, text, runs), row and column from 0."""
    from book_check import content_of  # not at the top: book_check may use this file too
    for sheet in content_of(answer):
        props = sheet.get("properties", {})
        for block in sheet.get("data", []):
            for r, row in enumerate(block.get("rowData", []), block.get("startRow", 0)):
                for c, cell in enumerate(row.get("values", []), block.get("startColumn", 0)):
                    text = cell.get("formattedValue", "")
                    lines = text.split("\n")
                    if any(map(USER.match, lines)) and any(map(AGENT.match, lines)):
                        yield props.get("title"), props.get("sheetId", 0), r, c, text, cell.get(
                            "textFormatRuns", [])


def name(row, column):
    letters = ""
    column += 1
    while column:
        column, rest = divmod(column - 1, 26)
        letters = chr(65 + rest) + letters
    return f"{letters}{row + 1}"


def write_requests(new):
    """The requests that write each dialog with its colour. new: {"sheetId": 7, "cells": {"C9": text}}"""
    requests = []
    for cell, text in new["cells"].items():
        place = re.fullmatch(r"([A-Z]+)([1-9]\d*)", cell)
        if not place:
            sys.exit(f"'{cell}' is not a cell, for example C9")
        if not any(map(USER.match, text.split("\n"))):
            sys.exit(f"{cell}: no line starts with 'U:'. Every turn stands on a line of its own.")
        column = 0
        for letter in place[1]:
            column = column * 26 + ord(letter) - 64
        requests.append({"updateCells": {
            "start": {"sheetId": new["sheetId"], "rowIndex": int(place[2]) - 1, "columnIndex": column - 1},
            "rows": [{"values": [{"userEnteredValue": {"stringValue": text}, "textFormatRuns": runs_for(text)}]}],
            "fields": "userEnteredValue,textFormatRuns"}})
    return requests


def main(args):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    flags = {a for a in args if a.startswith("--")}
    args = [a for a in args if not a.startswith("--")]
    if len(args) != 2 or args[0] not in ("write", "fix", "check") or flags - {"--translated"}:
        sys.exit(__doc__)
    with open(args[1], encoding="utf-8") as file:
        data = json.load(file)
    if args[0] == "write":
        print(json.dumps(write_requests(data), ensure_ascii=False, separators=(",", ":")))
        return 0
    cells = list(dialog_cells(data))
    if not cells:
        sys.exit("No dialog cell (A: and U: lines) in this file. Was the range read with its data?")
    if args[0] == "fix":
        requests = [
            {"updateCells": {
                "start": {"sheetId": sheet, "rowIndex": r, "columnIndex": c},
                "rows": [{"values": [{"textFormatRuns": runs_for(text)}]}],
                "fields": "textFormatRuns"}}
            for _, sheet, r, c, text, runs in cells if wrong_lines(text, runs)]
        print(json.dumps(requests, ensure_ascii=False, separators=(",", ":")))
        print(f"{len(requests)} of {len(cells)} dialog cells to colour", file=sys.stderr)
        return 0
    failed = 0
    for title, _, r, c, text, runs in cells:
        problems = [f"wrong colour: {line[:70]}" for line in wrong_lines(text, runs)]
        if "--translated" in flags:
            problems += [f"no English in brackets: {line.strip()[:70]}" for _, line, _ in lines_of(text)
                         if (USER.match(line) or AGENT.match(line))
                         and re.search(r"[^\W\d_]", re.sub(r"\[[^\[\]]*\]", "", line.split(":", 1)[1]))  # directions are in English
                         and not re.search(r"\([^()]+\)", line)]
        failed += bool(problems)
        for problem in problems:
            print(f"{title}!{name(r, c)}  {problem}")
    print(f"{len(cells) - failed} of {len(cells)} dialog cells are right")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

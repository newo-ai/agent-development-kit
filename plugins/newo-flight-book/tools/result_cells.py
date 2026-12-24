#!/usr/bin/env python3
"""Write and check the result cells of the Test Cases tab: grade, link to the recording, comment.

One result, always in this order, one item per line:
    Fail
    https://portal.newo.ai/customer/<agent IDN>/recording/<recording ID>
    D-07: why it got this grade
Success A ends after the link. Several results in one cell: the newest on top, one empty line between two.
No audio (a text chat, a call without a recording): line 2 is "No recording" + " · " + the full session ID.
The session ID of every result is in the cell's note, one line per result, the newest on top.

A plain value write leaves the link as dead text, so "add" gives one request with text, link and note.

1. Read the run columns with get_spreadsheet: ranges ["Test Cases!F1:Z200"], fields ["sheets.properties",
   "sheets.data.startRow", "sheets.data.startColumn", "sheets.data.rowData.values.formattedValue",
   "sheets.data.rowData.values.textFormatRuns", "sheets.data.rowData.values.note"]. Save the answer to a file.
2. python3 result_cells.py add read.json F12 --grade Fail --session <session ID> --recording <URL or ID>
       --comment "D-07: ..."
   prints the requests for update_spreadsheet. The earlier results of the cell stay below the new one. Send it, and
   read again before the next "add" to the same cell. --recording none: a chat, or no recording.
3. python3 result_cells.py check read.json [--all]
   Exit code 0 when every result of the newest run column (--all: of every run column) has this form.

Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import re
import sys

from dialog_cells import name, u16

GRADES = ("Success A", "Success B", "Fail")
STATES = ("NOT RUN", "BLOCKED", "RETEST")
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
LINK = re.compile(r"https://portal\.newo\.ai/customer/(\w+)/recording/(%s)" % UUID)
SILENT = re.compile(r"No recording · %s" % UUID)
FIRST_ROW, FIRST_COLUMN, IDN_ROW = 8, 5, 1  # from 0: row 9, column F, row 2


def results(text):
    """The results of a cell, the newest first, each as its lines."""
    return [part.split("\n") for part in re.split(r"\n(?:[ \t]*\n)+", text.strip())]


def problems(text, idn=""):
    """What is wrong with the form of a result cell; an empty list when it is right."""
    found = []
    for number, lines in enumerate(results(text), 1):
        where = "result %d: " % number
        first = lines[0].strip()
        if first.startswith(STATES):
            continue
        if any(re.fullmatch(r"-{3,}", line.strip()) for line in lines):
            found.append(where + "a line of dashes; one empty line stands between two results")
        if first not in GRADES:
            found.append(where + "line 1 is '%s', not the bare grade" % first[:40])
            continue
        second = lines[1].strip() if len(lines) > 1 else ""
        link = LINK.fullmatch(second)
        if not link and not SILENT.fullmatch(second):
            found.append(where + "line 2 is not the link to the recording")
        elif link and idn and link.group(1) != idn:
            found.append(where + "the link belongs to another agent than row 2 of this column")
        comment = " ".join(lines[2:]).strip()
        if first == "Success A" and comment:
            found.append(where + "Success A has text after the link")
        if first != "Success A" and not comment:
            found.append(where + "no explanation of the grade")
    return found


def link_runs(text):
    """textFormatRuns that make every recording address in the cell clickable."""
    runs = []
    for hit in LINK.finditer(text):
        start = u16(text[:hit.start()])
        end = start + u16(hit.group())
        runs.append({"startIndex": start, "format": {"link": {"uri": hit.group()}}})
        if end < u16(text):
            runs.append({"startIndex": end, "format": {}})
    return runs


def dead_links(text, runs):
    """Recording addresses that are plain text in the sheet."""
    live = {(r.get("startIndex", 0), r.get("format", {}).get("link", {}).get("uri")) for r in runs}
    return [r["format"]["link"]["uri"] for r in link_runs(text)
            if "link" in r["format"] and (r["startIndex"], r["format"]["link"]["uri"]) not in live]


def read(path):
    """{(row, column): cell} from 0, and the sheet's ID."""
    with open(path, encoding="utf-8") as file:
        answer = json.load(file)
    answer = answer.get("content", answer) if isinstance(answer, dict) else answer
    if isinstance(answer, str):
        answer = json.loads(answer)
    sheet = next((s for s in answer["sheets"] if s.get("properties", {}).get("title") == "Test Cases"), None)
    if sheet is None or "sheetId" not in sheet["properties"]:
        sys.exit("No Test Cases tab with its sheet ID in this file. Was it read with the field sheets.properties?")
    cells = {}
    for block in sheet.get("data", []):
        for r, row in enumerate(block.get("rowData", []), block.get("startRow", 0)):
            for c, cell in enumerate(row.get("values", []), block.get("startColumn", 0)):
                cells[r, c] = cell
    return cells, sheet["properties"]["sheetId"]


def text_of(cells, row, column):
    return cells.get((row, column), {}).get("formattedValue", "")


def add(args):
    cells, sheet = read(args.file)
    place = re.fullmatch(r"([A-Z]+)(\d+)", args.cell)
    if not place:
        sys.exit("The cell is a letter and a number, for example F12.")
    column = 0
    for letter in place.group(1):
        column = column * 26 + ord(letter) - 64
    row, column = int(place.group(2)) - 1, column - 1
    if row < FIRST_ROW or column < FIRST_COLUMN:
        sys.exit("Results stand from row 9 down and from column F on.")
    idn = text_of(cells, IDN_ROW, column).strip()
    if not re.fullmatch(UUID, args.session):
        sys.exit("--session is the full session ID.")
    if args.recording == "none":
        second = "No recording · " + args.session
    else:
        recording = args.recording.rstrip("/").split("/")[-1]
        if not re.fullmatch(UUID, recording):
            sys.exit("--recording is the recordingUrl of the call's conversation_ended event, or its last part.")
        if recording == args.session:
            sys.exit("This is the session ID. The recording has an ID of its own: recordingUrl in conversation_ended.")
        if not re.fullmatch(r"C_\w+", idn):
            sys.exit("Row 2 of this column has no agent IDN: write the run header first.")
        second = "https://portal.newo.ai/customer/%s/recording/%s" % (idn, recording)
    comment = [line.strip() for line in args.comment.split("\n") if line.strip()]
    new = "\n".join([args.grade, second] + comment)
    wrong = problems(new, idn)
    if wrong:
        sys.exit("\n".join(wrong))
    old, note = text_of(cells, row, column).strip(), cells.get((row, column), {}).get("note", "").strip()
    text = new + ("\n\n" + old if old else "")
    value = {"userEnteredValue": {"stringValue": text}, "textFormatRuns": link_runs(text),
             "note": "%s · session %s" % (args.grade, args.session) + ("\n" + note if note else "")}
    print(json.dumps([{"updateCells": {
        "start": {"sheetId": sheet, "rowIndex": row, "columnIndex": column},
        "rows": [{"values": [value]}], "fields": "userEnteredValue,textFormatRuns,note"}}], ensure_ascii=False))
    return 0


def check(args):
    cells, _ = read(args.file)
    filled = {(r, c): cell for (r, c), cell in cells.items()
              if r >= FIRST_ROW and c >= FIRST_COLUMN and cell.get("formattedValue", "").strip()}
    if not filled:
        print("No results yet.")
        return 0
    newest = max(c for _, c in filled)
    failed = count = 0
    for (r, c), cell in sorted(filled.items()):
        if c != newest and not args.all:
            continue
        count += 1
        text, note = cell["formattedValue"], cell.get("note", "")
        wrong = problems(text, text_of(cells, IDN_ROW, c).strip())
        wrong += ["not clickable: " + link for link in dead_links(text, cell.get("textFormatRuns", []))]
        graded = sum(lines[0].strip() in GRADES for lines in results(text))
        if len(re.findall(UUID, note)) < graded:
            wrong.append("the note has not the session ID of every result")
        failed += bool(wrong)
        for problem in wrong:
            print("Test Cases!%s  %s" % (name(r, c), problem))
    print("%d of %d result cells are right" % (count - failed, count))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("add")
    one.add_argument("file")
    one.add_argument("cell")
    one.add_argument("--grade", required=True, choices=GRADES)
    one.add_argument("--session", required=True)
    one.add_argument("--recording", required=True)
    one.add_argument("--comment", default="")
    one.set_defaults(run=add)
    two = commands.add_parser("check")
    two.add_argument("file")
    two.add_argument("--all", action="store_true")
    two.set_defaults(run=check)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

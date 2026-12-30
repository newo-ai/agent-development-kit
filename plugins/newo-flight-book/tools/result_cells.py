#!/usr/bin/env python3
"""Write and check the result cells of the Test Cases tab: grade, link to the recording, comment.

One result, always in this order, one item per line:
    Fail
    https://portal.newo.ai/customer/<agent IDN>/recording/<recording ID>
    D-07: why it got this grade
Success A ends after the link, unless its grade was changed (--regrade). Several results in one cell: the newest on
top, one empty line between two.
No audio (a text chat, a call without a recording): line 2 is "No recording" + " · " + the full session ID.
A session nobody knows any more (older books): "session unknown" in place of the ID.
BLOCKED and RETEST: "RETEST: the reason", and the link on line 2 when there was a call. NOT RUN stands alone on
line 1, its reason on line 2.
The session ID of every result is in the cell's note, one line per result, the newest on top, with the details that
do not fit the cell: "Fail · session <ID> · v26 · WebRTC".

A plain value write leaves the link as dead text, so "add" gives one request with text, link and note.

1. Read the run columns with get_spreadsheet: ranges ["Test Cases!F1:Z200"], fields ["sheets.properties",
   "sheets.data.startRow", "sheets.data.startColumn", "sheets.data.rowData.values.formattedValue",
   "sheets.data.rowData.values.textFormatRuns", "sheets.data.rowData.values.note"]. Save the answer to a file.
2. python3 result_cells.py add read.json G12 --grade Fail --session <session ID> --recording <URL or ID>
       --comment "D-07: ..." --detail "v26 · phone"
   prints the requests for update_spreadsheet. The earlier results of the cell stay below the new one. Send it, and
   read again before the next "add" to the same cell. --recording none: a chat, or no recording. NOT RUN, BLOCKED,
   RETEST need --comment; session and recording if any.
   --regrade: whoever tests disagrees with the grade of a call in the cell. The new grade takes its place, with
   "Changed from Fail: <--comment>" below it; the old reason goes into the note. One call has one grade.
3. python3 result_cells.py check read.json [--all]
   Exit code 0 when every result of the newest run column (--all: of every run column) has this form.
4. python3 result_cells.py fix read.json [--all]
   prints the requests that make dead links clickable, for cells written by hand. It changes no text.

Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import re
import sys

from dialog_cells import name, u16

GRADES = ("Success A", "Success B", "Fail")
STATES = ("NOT RUN", "BLOCKED", "RETEST")
CHANGED = "Changed from "
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
LINK = re.compile(r"https://portal\.newo\.ai/customer/(\w+)/recording/(%s)" % UUID)
SILENT = re.compile(r"No recording · (?:%s|session unknown)" % UUID)
SESSION = re.compile(r"\bsession (?:%s|unknown)" % UUID)
FIRST_ROW, HEADER_ROW, IDN_ROW = 8, 7, 1  # from 0: row 9, row 8, row 2


def first_run(header):
    """The column of Run 1, counted like the keys of {column: text of row 8}: behind "Requirement IDs". Books from
    before version 3.20 have no column "Before you call", so their runs start one column earlier."""
    for column, text in sorted(header.items()):
        if text.startswith("Requirement ID"):
            return column + 1
    return min((column for column, text in header.items() if re.match(r"Run\b", text)), default=None)


def results(text):
    """The results of a cell, the newest first, each as its lines."""
    return [part.split("\n") for part in re.split(r"\n(?:[ \t]*\n)+", text.strip())]


def problems(text, idn=""):
    """What is wrong with the form of a result cell; an empty list when it is right."""
    found = []
    for number, lines in enumerate(results(text), 1):
        where = "result %d: " % number
        first = lines[0].strip()
        if any(re.fullmatch(r"-{3,}", line.strip()) for line in lines):
            found.append(where + "a line of dashes; one empty line stands between two results")
        if first.startswith(STATES):
            continue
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
        if first == "Success A" and comment and not comment.startswith(CHANGED):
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
    from book_check import content  # here, because book_check takes `problems` from this file
    try:
        sheets = content(path)
    except (OSError, ValueError, TypeError, LookupError) as error:
        sys.exit("%s is not a saved answer of get_spreadsheet (%s)." % (path, type(error).__name__))
    sheet = next((s for s in sheets if s.get("properties", {}).get("title") == "Test Cases"), None)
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


def run_columns(cells):
    """The first run column, from 0. Without row 8 in the read: column F, the first run of the older books."""
    first = first_run({c: cell.get("formattedValue", "") for (r, c), cell in cells.items() if r == HEADER_ROW})
    return 5 if first is None else first


def add(args):
    cells, sheet = read(args.file)
    print(json.dumps(add_request(cells, sheet, args.cell, args.grade, args.session, args.recording, args.comment, args.detail, args.regrade),
                     ensure_ascii=False))
    return 0


def add_request(cells, sheet, cell, grade, session="", recording="", comment="", detail="", regrade=False):
    """The request that puts one result on top of a cell, or in place of the earlier grade of the same call."""
    place = re.fullmatch(r"([A-Z]+)(\d+)", cell)
    if not place:
        sys.exit("The cell is a letter and a number, for example G12.")
    column = 0
    for letter in place.group(1):
        column = column * 26 + ord(letter) - 64
    row, column = int(place.group(2)) - 1, column - 1
    first = run_columns(cells)
    if row < FIRST_ROW or column < first:
        sys.exit("Results stand from row 9 down and from column %s on." % name(0, first)[:-1])
    if row > max([199] + [r for r, _ in cells]) or column > max([25] + [c for _, c in cells]):
        sys.exit("%s was not read, so what stands there would be lost. Read a range that holds it." % cell)
    old, note = text_of(cells, row, column).strip(), cells.get((row, column), {}).get("note", "").strip()
    idn, state = text_of(cells, IDN_ROW, column).strip(), grade in STATES
    if state and not comment.strip():
        sys.exit("%s needs its reason: --comment." % grade)
    if bool(session) != bool(recording) or not (state or session):
        sys.exit("A call needs both --session and --recording (or --recording none).")
    if session and not re.fullmatch(UUID, session):
        sys.exit("--session is the full session ID.")
    if session and session in note + old and not regrade:
        sys.exit("This call is already in this cell. Another grade for the same call: add --regrade.")
    if not session:
        second = ""
    elif recording == "none":
        second = "No recording · " + session
    else:
        audio = recording.rstrip("/").split("/")[-1]
        if not re.fullmatch(UUID, audio):
            sys.exit("--recording is the recordingUrl of the call's conversation_ended event, or its last part.")
        if audio == session:
            sys.exit("This is the session ID. The recording has an ID of its own: recordingUrl in conversation_ended.")
        if not re.fullmatch(r"C_\w+", idn):
            sys.exit("Row 2 of this column has no agent IDN: write the run header first.")
        second = "https://portal.newo.ai/customer/%s/recording/%s" % (idn, audio)
    remarks = [line.strip() for line in comment.split("\n") if line.strip()]
    parts, notes, at, was = re.split(r"\n(?:[ \t]*\n)+", old), note.split("\n"), None, ""
    if regrade:
        at = next((i for i, part in enumerate(parts) if session and (second in part or session in part)), None)
        if at is None:
            sys.exit("--regrade: this call is not in this cell. Give the --session and --recording that stand there.")
        if not remarks:
            sys.exit("--regrade needs the reason for the change: --comment.")
        was = " ".join(line.strip() for line in parts[at].split("\n") if line.strip() != second)
        remarks[0] = CHANGED + next((g for g in GRADES + STATES if was.startswith(g)), "another grade") + ": " + remarks[0]
    new = "\n".join(filter(None, ["%s%s%s" % (grade, "\n" if grade == "NOT RUN" else ": ", " ".join(remarks)), second] if state else [grade, second] + remarks))
    wrong = problems(new, idn)
    if wrong:
        sys.exit("\n".join(wrong))
    if old and not regrade and problems(old):
        print("The results below are in the old form (%s). Bring them into the new one: \"Older books\" in "
              "requirements-and-test-cases-tabs.md." % problems(old)[0], file=sys.stderr)
    line = next((i for i, text in enumerate(notes) if regrade and "session " + session in text), None)
    if line is not None and not detail.strip():
        detail = notes[line].partition("session " + session)[2].strip(" ·")
    said = [grade] + ["session " + session] * bool(session) + [detail.strip()] * bool(detail.strip()) + ["was " + was] * bool(was)
    text = "\n\n".join(parts[:at] + [new] + parts[at + 1:]) if regrade else new + ("\n\n" + old if old else "")
    notes[line or 0:0 if line is None else line + 1] = [" · ".join(said) if len(said) > 1 else ""]
    value = {"userEnteredValue": {"stringValue": text}, "textFormatRuns": link_runs(text), "note": "\n".join(filter(None, notes))}
    return [{"updateCells": {
        "start": {"sheetId": sheet, "rowIndex": row, "columnIndex": column},
        "rows": [{"values": [value]}], "fields": "userEnteredValue,textFormatRuns,note"}}]


def results_of(cells, every):
    """[((row, column), cell)] with a result: the newest run column, or every one."""
    first = run_columns(cells)
    filled = {(r, c): cell for (r, c), cell in cells.items()
              if r >= FIRST_ROW and c >= first and cell.get("formattedValue", "").strip()}
    newest = max((c for _, c in filled), default=0)
    return [(place, cell) for place, cell in sorted(filled.items()) if every or place[1] == newest]


def fix(args):
    cells, sheet = read(args.file)
    requests = [{"updateCells": {
        "start": {"sheetId": sheet, "rowIndex": r, "columnIndex": c},
        "rows": [{"values": [{"textFormatRuns": link_runs(cell["formattedValue"])}]}], "fields": "textFormatRuns"}}
        for (r, c), cell in results_of(cells, args.all) if dead_links(cell["formattedValue"], cell.get("textFormatRuns", []))]
    print(json.dumps(requests, ensure_ascii=False))
    return 0


def check(args):
    cells, _ = read(args.file)
    failed, found = 0, results_of(cells, args.all)
    if not found:
        print("No results in this file, so nothing was checked. Right only before the first run; else read the run columns, F1:Z200.")
        return 1
    for (r, c), cell in found:
        text, note = cell["formattedValue"], cell.get("note", "")
        wrong = problems(text, text_of(cells, IDN_ROW, c).strip())
        wrong += ["not clickable: " + link for link in dead_links(text, cell.get("textFormatRuns", []))]
        graded = sum(lines[0].strip() in GRADES for lines in results(text))
        if len(SESSION.findall(note)) < graded:
            wrong.append("the note has not \"session <ID>\" for every result")
        failed += bool(wrong)
        for problem in wrong:
            print("Test Cases!%s  %s" % (name(r, c), problem))
    print("%d of %d result cells are right" % (len(found) - failed, len(found)))
    return 1 if failed else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("add")
    one.add_argument("file")
    one.add_argument("cell")
    one.add_argument("--grade", required=True, choices=GRADES + STATES)
    one.add_argument("--session", default="")
    one.add_argument("--recording", default="")
    one.add_argument("--comment", default="")
    one.add_argument("--detail", default="", help="for the note: contract version, line")
    one.add_argument("--regrade", action="store_true")
    one.set_defaults(run=add)
    for name_of, command in (("check", check), ("fix", fix)):
        two = commands.add_parser(name_of)
        two.add_argument("file")
        two.add_argument("--all", action="store_true")
        two.set_defaults(run=command)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

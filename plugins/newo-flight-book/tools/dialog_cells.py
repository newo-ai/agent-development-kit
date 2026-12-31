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
    "sheets.data.rowData.values.formattedValue", "sheets.data.rowData.values.textFormatRuns", "sheets.data.rowData.values.hyperlink"].
   Save the answer to a file.
3. python3 dialog_cells.py check read.json [--translated]
   Exit code 0 when every user line is bold blue. With --translated (the agent's language is not
   English) every spoken line must also carry its English translation in brackets.
4. Cells that are black already: python3 dialog_cells.py fix read.json     prints the requests for the
   wrong cells only; they change the colour, never the dialog, and give a link of an older book its new words. Send them
   and go back to step 2.

All call links of the book at once, from what the book holds: python3 sheet_sync.py links. By hand, one case:
The link "CLICK HERE TO CALL" (Test Cases only) is line 1 of the cell, bold blue as the user lines, underlined, 12 pt;
line 2 is empty; then the dialog. It opens a page where a person plays the case with a microphone. Give the case as an object instead of a text:
   {"sheetId": 575752966, "agent": "C_NE_...", "org": "Olive Bistro, a restaurant", "cells": {"C9":
      {"case": "SDU-01", "title": "Book a table on the patio", "phone": "16505550101", "name": "Maya Carter",
       "situation": "You are a guest of the restaurant. You have no reservation yet.",
       "goal": "Book a table for four next Tuesday at 7 PM, on the patio.", "text": "A: ...\\nU: ..."}}}
"org" is whom the person calls; "name" and "phone" are the invented ones of the test user, "email" too, only when the case
uses it. "pass" next to "agent" is the pass that lets everybody with the book call this one test agent; it stays when a cell
is written again for the same agent, and a new case takes it from the other cases in the second file (below). "pass": ""
takes it out. The output of "write" holds it inside the links; no message prints it.
When the case needs a day and an hour, add "date": "2026-12-28", "time": "19:00" to the case and "zone": "America/New_York" next to "org".
The words and the dialog stand behind "#" in the address: they never reach a server, and a long dialog fits.
Cells that already hold their dialog: leave "text" out and give the read answer of step 2 as a second file:
   python3 dialog_cells.py write new.json read.json
A cell that has a link already keeps its case, number, day and words: give only what changes, {"C9": {"text": "..."}}.
The link carries a copy of the dialog, so write it again after every change; "check" finds an old copy.

Standard library only. Python 3.8 or newer.
"""
import json
import re
import sys
from urllib.parse import parse_qs, quote, urlsplit

USER = re.compile(r"\s*U\s*:")
AGENT = re.compile(r"\s*A\s*:")
BLUE = {"bold": True, "foregroundColorStyle": {"rgbColor": {"blue": 1}}}
BLACK = {"bold": False, "foregroundColorStyle": {"rgbColor": {}}}
CALL = "CLICK HERE TO CALL"
OLD_CALLS = ("Start a Web Call", "CLICK HERE TO START A CALL")  # the words of older books: read as the link, and "fix" writes the new ones
LINK = {**BLUE, "underline": True, "fontSize": 12}
PAGE = "https://app.knowledge.newo.ai/test-call"
PLACEHOLDER = re.compile(r"X{4}|[<>]")  # C_NE_XXXXXXXX, <C_NE_...>: no agent yet
GREETING = 100  # a longer greeting stands in the link as "A: (greeting)"
MOST = {"title": 120, "name": 80, "email": 120, "org": 120, "situation": 600, "goal": 300, "lines": 12000}  # characters that the page shows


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


def split_call(text):
    """(has the line with the link, the dialog without it)"""
    first, _, rest = text.partition("\n")
    return (True, rest.lstrip("\n")) if first.strip() in (CALL, *OLD_CALLS) else (False, text)


def call_link(agent, case, phone, dialog, role, date="", time="", zone=""):
    """The address of the page that plays this case. role: name, org, situation and goal, which the page shows; title and
    email when the case has them, and the pass. Without the dialog when it is longer than the page takes."""
    email, key = str(role.get("email") or "").strip(), str(role.get("pass") or "").strip()
    role = {k: " ".join(str(role.get(k) or "").replace("+", " ").split()) for k in ("title", "name", "org", "situation", "goal")}
    if PLACEHOLDER.search(agent):
        raise ValueError("the link calls an agent that does not exist (a placeholder): write the links after the agent is created")
    phone = re.sub(r"[ ()+-]", "", str(phone))
    for right, what in ((re.fullmatch(r"[A-Z]{1,4}(_[A-Za-z0-9]{2,40}){1,3}", agent), "agent (its IDN)"), (case, "case (its ID)"),
                        (re.fullmatch(r"[1-9]\d{7,14}", phone), "phone (digits with the country code)"),
                        (bool(date) == bool(time), "date and time together"),
                        (not date or re.fullmatch(r"\d{4}-\d\d-\d\d", date), "date as YYYY-MM-DD"),
                        (not time or re.fullmatch(r"\d\d:\d\d", time), "time as HH:MM"), (not date or zone, "zone"),
                        (not email or re.fullmatch(r"[^\s@+&#]+@[^\s@+&#]+\.[^\s@+&#]+", email), 'email (a plain address, without "+")'),
                        (not key or re.fullmatch(r"tcp_[A-Za-z0-9_-]{43}", key), "pass (as the tool gave it)")):
        if not right:
            raise ValueError(f"the link needs {what}")
    lacks = [k for k, words in role.items() if not words and k != "title"]  # a link of an older book has none
    if lacks:
        raise ValueError("the link needs " + ", ".join(lacks))
    for k, words in [*role.items(), ("email", email)]:
        if len(words) > MOST[k]:
            raise ValueError(f"{k} is longer than {MOST[k]} characters")
    parts = [("agent", agent), ("case", case), ("phone", phone)]
    parts += [("date", date), ("time", time), ("zone", zone)] if date else []
    lines = "\n".join(spoken(dialog))
    behind = [(k, v) for k, v in [*role.items(), ("email", email), ("pass", key)] if v] + ([("lines", lines)] if len(lines) <= MOST["lines"] else [])
    return PAGE + "?" + "#".join("&".join(f"{k}={quote(v, safe='')}" for k, v in half) for half in (parts, behind))


def link_parts(link):
    """{"agent": ..., "lines": ...}: what stands before and behind the "#"."""
    address = urlsplit(link)
    return {k: v[0] for part in (address.query, address.fragment) for k, v in parse_qs(part).items()}


def spoken(dialog):
    """The dialog as the link carries it: no empty lines, no "+" (an address reads it as a space), no long greeting."""
    lines = [" ".join(line.replace("+", " ").split()) for line in dialog.split("\n") if line.strip()]
    first = next((i for i, line in enumerate(lines) if AGENT.match(line)), None)  # the caller may stand first: "U: [is silent]"
    if first is not None and len(lines[first]) > GREETING:
        lines[first] = "A: (greeting)"
    return lines


def call_problems(text, runs, case=""):
    """What is wrong with the first two lines of a cell that starts with the link."""
    has, dialog = split_call(text)
    if not has:
        return []
    found = []
    if text.split("\n")[1:2] != [""] or not (USER.match(dialog) or AGENT.match(dialog)):
        found.append("line 2 is not empty, or the dialog does not start in line 3")
    look = next((r.get("format", {}) for r in runs if not r.get("startIndex", 0)), {})
    if old_look(text, runs):
        found.append(f'line 1 is not "{CALL}" in bold blue, underlined, 12 pt: dialog_cells.py fix')
    link = look.get("link", {}).get("uri", "")
    if not link.startswith(PAGE + "?"):
        return found + [f'"{CALL}" has no link to the call page']
    said = link_parts(link)
    if case and said.get("case") != case:
        found.append(f"the link is for case {said.get('case')}")
    try:
        right = link_parts(call_link(said.get("agent", ""), said.get("case", ""), said.get("phone", ""), dialog, said,
                                     said.get("date", ""), said.get("time", ""), said.get("zone", ""))).get("lines", "")
    except ValueError as error:
        return found + [str(error)]
    # A person may have shortened another greeting: such a line fits every line of the agent.
    old, new = spoken(said.get("lines", "")), spoken(right)
    if len(old) != len(new) or any(a != b and not ("A: (greeting)" in (a, b) and AGENT.match(a) and AGENT.match(b)) for a, b in zip(old, new)):
        found.append("the link holds another dialog than the cell: write the cell again")
    return found


def old_look(text, runs):
    """Line 1 is the link, but not with the words and the look of today."""
    look = next((r.get("format", {}) for r in runs if not r.get("startIndex", 0)), {})
    return split_call(text)[0] and not (
        text.split("\n")[0].strip() == CALL and is_blue(look) and look.get("underline") and look.get("fontSize") == 12)


def runs_for(text, link=""):
    has, dialog = split_call(text)
    if has:
        start = u16(text) - u16(dialog)
        return [{"startIndex": 0, "format": {**LINK, **({"link": {"uri": link}} if link else {})}}] + [
            {**run, "startIndex": run["startIndex"] + start} for run in runs_for(dialog)]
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
    bad, linked = [], split_call(text)[0]
    for start, line, user in lines_of(text):
        if not line.strip() or linked and not start:  # the link has a look of its own: call_problems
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
                        yield props.get("title"), props.get("sheetId", 0), r, c, text, runs_of(cell)


def runs_of(cell):
    """The textFormatRuns of a cell that was read. A link that came with a file belongs to the whole cell and is read as "hyperlink":
    it is put where a typed one stands, into the first run."""
    runs, link = cell.get("textFormatRuns") or [], cell.get("hyperlink")
    if not link or link_of(runs) or not split_call(str(cell.get("formattedValue") or ""))[0]:
        return runs
    first = next((r for r in runs if not r.get("startIndex", 0)), {})
    return [{**first, "format": {**first.get("format", {}), "link": {"uri": link}}}, *(r for r in runs if r.get("startIndex", 0))]


def name(row, column):
    letters = ""
    column += 1
    while column:
        column, rest = divmod(column - 1, 26)
        letters = chr(65 + rest) + letters
    return f"{letters}{row + 1}"


def link_of(runs):
    return next((r.get("format", {}).get("link", {}).get("uri", "") for r in runs if not r.get("startIndex", 0)), "")


def write_requests(new, read=None):
    """The requests that write each dialog with its colour. new: {"sheetId": 7, "cells": {"C9": text}}; a cell with the
    link is an object (see the top of this file), and read may give its dialog."""
    there = {(sheet, name(r, c)): (text, link_parts(link_of(runs))) for _, sheet, r, c, text, runs in dialog_cells(read)} if read else {}
    passes = {parts["pass"] for _, parts in there.values() if parts.get("pass") and parts.get("agent") == new.get("agent")}
    requests = []
    for cell, text in new["cells"].items():
        link = ""
        if isinstance(text, dict):
            old, parts = there.get((new["sheetId"], cell), ("", {}))
            # The pass belongs to one agent: a link to another one does not take it along.
            gone = ("agent", "lines") if parts.get("agent") == new.get("agent") else ("agent", "lines", "pass")
            case, text = {**{k: v for k, v in parts.items() if k not in gone}, **text}, text.get("text") or old
            if not text:
                sys.exit(f"{cell}: no dialog. Give \"text\", or the read answer of the cells as a second file.")
            dialog = split_call(text)[1]
            if "pass" in new:  # an empty one takes the old one out
                case["pass"] = new["pass"]
            elif "pass" not in case and passes:  # a new case of the book
                if len(passes) > 1:
                    sys.exit(f'{cell}: the other cases have different passes. Give "pass" next to "agent" and write all cells again.')
                case["pass"], = passes
            try:
                if not str(case.get("title") or "").replace("+", " ").strip():
                    raise ValueError("the link needs title, the short name of the case")
                link = call_link(new.get("agent", ""), case.get("case", ""), case.get("phone", ""), dialog, {**case, "org": case.get("org") or new.get("org")},
                                 case.get("date", ""), case.get("time", ""), case.get("zone") or new.get("zone", ""))
            except ValueError as error:
                sys.exit(f"{cell}: {error}")
            if "lines" not in link_parts(link):
                print(f"{cell}: the dialog is too long for the link; the page shows none, the tester reads the cell", file=sys.stderr)
            text = f"{CALL}\n\n{dialog}"
        elif split_call(text)[0]:
            sys.exit(f'{cell}: starts with the link: give the case as an object, so that the link is written too.')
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
            "rows": [{"values": [{"userEnteredValue": {"stringValue": text}, "textFormatRuns": runs_for(text, link)}]}],
            "fields": "userEnteredValue,textFormatRuns"}})
    return requests


def open_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def main(args):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    flags = {a for a in args if a.startswith("--")}
    args = [a for a in args if not a.startswith("--")]
    if len(args) != 2 and not (len(args) == 3 and args[0] == "write") or args[0] not in (
            "write", "fix", "check") or flags - {"--translated"}:
        sys.exit(__doc__)
    data, *read = [json.loads(open_text(file)) for file in args[1:]]
    if args[0] == "write":
        print(json.dumps(write_requests(data, *read), ensure_ascii=False, separators=(",", ":")))
        return 0
    cells = list(dialog_cells(data))
    if not cells:
        sys.exit("No dialog cell (A: and U: lines) in this file. Was the range read with its data?")
    if args[0] == "fix":
        requests, skipped = [], []
        for _, sheet, r, c, text, runs in cells:
            if not (wrong_lines(text, runs) or old_look(text, runs)):
                continue
            if split_call(text)[0] and not link_of(runs):  # new runs would cut a link that this read does not show
                skipped.append(name(r, c))
                continue
            words = {"userEnteredValue": {"stringValue": f"{CALL}\n\n{split_call(text)[1]}"}} if text.split("\n")[0].strip() in OLD_CALLS else {}
            new = words["userEnteredValue"]["stringValue"] if words else text
            requests.append({"updateCells": {
                "start": {"sheetId": sheet, "rowIndex": r, "columnIndex": c},
                "rows": [{"values": [{**words, "textFormatRuns": runs_for(new, link_of(runs))}]}],
                "fields": ",".join([*words, "textFormatRuns"])}})
        print(json.dumps(requests, ensure_ascii=False, separators=(",", ":")))
        print(f"{len(requests)} of {len(cells)} dialog cells to colour", file=sys.stderr)
        if skipped:
            print(f"Not touched, no link in this read: {', '.join(skipped)}. Read again with the field hyperlink, or run sheet_sync.py links", file=sys.stderr)
            return 1
        return 0
    failed = 0
    for title, _, r, c, text, runs in cells:
        problems = [f"wrong colour: {line[:70]}" for line in wrong_lines(text, runs)] + call_problems(text, runs)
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

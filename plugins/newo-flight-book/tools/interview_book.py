#!/usr/bin/env python3
"""Write the kit of an interview agent into its Flight Book, and stop the work while the book is not filled.

1. get_spreadsheet with fields ["sheets.properties"]; save the answer to titles.json.
2. python3 interview_book.py parts <kit> school.json titles.json --name "Name of the agent" [--agent C_NE_... --phone +1...] -o parts
   writes parts/01-....json, 02-... Each file is one call: "tool" (update_values or update_spreadsheet) and "arguments";
   add the spreadsheetId and send them in order, unchanged. No part is longer than about 20,000 characters.
   They fill Requirements, Sample Dialogs, Test Cases A to F, Test Users, and, with --agent, Agents and the call links in
   column C. Without --agent column C holds the dialogs without a link: when the agent exists, run it again with --agent and
   --only Agents, and write the links with "sheet_sync.py links", which also keeps the proof for the first test run.
3. python3 interview_book.py gate <kit> text.json --before creation
   python3 interview_book.py gate <kit> text.json look.json --before calls --report report.json
   text.json and look.json: the two reads that "book_check.py ranges titles.json" prints. Exit code 0: go on.
   report.json: the agent's install report; without it book_check.py takes Contract Design as not compared.
   creation: every dialog, case and requirement of THIS kit stands in the book, and no <placeholder> and no example of the
   template is left in the tabs that need no agent. calls: the same, and book_check.py finds nothing to fix in any tab.

The other tabs: Contract Design with contract_tab.py from the installed contract; Executive Summary, Implementation Plan,
Working Group, Scenario Blocks, Defects and Implementation Log by hand.
Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import book_check
import book_state
from contract_tab import load as contract_load
from dialog_cells import split_call, write_requests

PART = 20000
EARLY = ("Executive Summary", "Implementation Plan", "Working Group", "Requirements", "Sample Dialogs", "Test Cases", "Test Users")
LATER = re.compile(r"C_NE_|IDN|phone|link|harness version|run|recording|who ran", re.I)  # placeholders that wait for the agent
HOLE = re.compile(r"<[A-Za-z0-9][^<>\n]{0,200}>")


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for _ in range(6):  # an answer of a connector, as the app saves it
        if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict) and data[0].get("type") == "text":
            data = json.loads(data[0]["text"])
        elif isinstance(data, dict) and "content" in data and "sheets" not in data:
            data = data["content"]
        elif isinstance(data, str):
            data = json.loads(data)
        else:
            break
    return data


def plain(value):
    """The sheet reads a value as if it was typed: an apostrophe keeps text that begins like a formula, a number or a quote."""
    return "'" + value if isinstance(value, str) and value[:1] in ("'", "+", "=", "-", "@") else value


def chunks(rows):
    """Rows in parts of at most PART characters; a row is never cut."""
    part, size = [], 0
    for row in rows:
        n = len(json.dumps(row, ensure_ascii=False))
        if part and size + n > PART:
            yield part
            part, size = [], 0
        part.append(row)
        size += n
    if part:
        yield part


def asked(plans, phone):
    """What the plan of this caller number holds, in a few words."""
    entry = plans.get("byCaller", {}).get(phone, {})
    plan = entry.get("plan") or {}
    late = "; loaded after %s s" % entry["delaySeconds"] if entry.get("delaySeconds") else ""
    if not plan.get("questions"):
        return ("the interview is closed" if plan.get("action") == "end_interview" else "no plan of its own") + late
    return "%d questions; at most %s follow-ups; %s min%s" % (
        len(plan["questions"]), plan.get("maxAiFollowUps", 0) if plan.get("aiFollowUpsEnabled") else 0, plan.get("durationMinutes") or "no limit in", late)


def parts(kit, school, titles, name, agent="", phone="", only=()):
    kit = Path(kit)
    sheets = {s["properties"]["title"]: s["properties"] for s in titles["sheets"]}
    for tab in ("Requirements", "Sample Dialogs", "Test Cases", "Test Users", "Agents"):
        if "gridProperties" not in sheets.get(tab, {}):
            sys.exit("%s: no tab of this name in titles.json, or read without its size. Read the sheet again with the fields ['sheets.properties']" % tab)
    made = {n: load(kit / (n + ".json")) for n in ("requirements", "dialogs", "cases", "cells", "plans")}
    out = []

    def values(tab, first, rows, width, clear=0):
        """The rows from line `first`; `clear` more empty rows wipe what the template had below them."""
        rows = [[plain(x) for x in (list(r) + [""] * width)[:width]] for r in rows]
        have = sheets[tab]["gridProperties"]["rowCount"]
        blank = min(clear, max(0, have - (first - 1 + len(rows))))
        if first - 1 + len(rows) > have:
            out.append((tab, "update_spreadsheet", {"requests": [{"appendDimension": {
                "sheetId": sheets[tab]["sheetId"], "dimension": "ROWS", "length": first - 1 + len(rows) - have}}]}))
        at = first
        for part in chunks(rows + [[""] * width] * blank):
            out.append((tab, "update_values", {"range": "%s!A%d:%s%d" % (tab, at, chr(64 + width), at + len(part) - 1), "values": part}))
            at += len(part)

    def title(tab, text):
        out.append((tab, "update_values", {"range": tab + "!A1", "values": [[text]]}))

    title("Requirements", "Requirements · " + name)
    values("Requirements", 4, made["requirements"], 9, clear=20)
    title("Sample Dialogs", "Sample Dialogs (%d) · %s" % (len(made["cases"]), name))
    needs = {c[0]: c[5] for c in made["cases"]}
    heads = [n for n, r in enumerate(made["dialogs"]) if len(r) == 1 and " · " in r[0] and r[0].split(" · ")[0] in needs]
    values("Sample Dialogs", 4, [r + [""] * 8 + [needs[r[0].split(" · ")[0]]] if n in heads else r for n, r in enumerate(made["dialogs"])], 10, clear=60)
    sheet = sheets["Sample Dialogs"]["sheetId"]
    grid = lambda a, b: {"sheetId": sheet, "startRowIndex": a, "endRowIndex": b, "startColumnIndex": 0, "endColumnIndex": 10}
    copy = lambda a, b, to, end: {"copyPaste": {"source": grid(a, b), "destination": grid(to, end), "pasteType": "PASTE_FORMAT"}}
    # the look of the template's example block: row 4 its title, row 5 its source, row 6 a line
    look = [copy(5, 6, 6, 3 + len(made["dialogs"]))] + [copy(3, 5, 3 + n, 5 + n) for n in heads if n]
    out.append(("Sample Dialogs", "update_spreadsheet", {"requests": look}))
    title("Test Cases", "Test Cases (%d) · %s" % (len(made["cases"]), name))
    first = 9
    rows = [[c[0], c[1], None, c[3], c[4], c[5]] for c in made["cases"]]  # None: column C is not touched here
    values("Test Cases", first, rows, 6, clear=12)
    cells = {"C%d" % (first + n): made["cells"][c[0]] if agent else c[2] for n, c in enumerate(made["cases"])}
    new = {"sheetId": sheets["Test Cases"]["sheetId"], "cells": cells}
    if agent:
        new.update(agent=agent, org="%s, admissions interview" % school["program"])
    for part in chunks(write_requests(new)):
        out.append(("Test Cases", "update_spreadsheet", {"requests": part}))
    title("Test Users", "Test Users · " + name)
    spaced = lambda p: "+%s %s %s %s" % (p[0], p[1:4], p[4:7], p[7:])
    values("Test Users", 4, [["TU-%s" % c[0].split("-")[1], school["candidate"], "N/A", "N/A", spaced(made["cells"][c[0]]["phone"]), "N/A",
                              "None: the agent asks for nothing; the caller number decides the plan", made["cells"][c[0]]["goal"],
                              asked(made["plans"], made["cells"][c[0]]["phone"]), c[0]] for c in made["cases"]], 10, clear=12)
    if agent:
        title("Agents", "Agents · " + name)
        values("Agents", 4, [[agent, name, "https://portal.newo.ai/customer/%s/agent-configuration" % agent, "Tested agent", "<version, from the agent's projects>", phone, "Bench", "<who, date>", "A test agent for the interview template: made-up candidate and plans, no real applicant"]], 9, clear=4)
    return [(tab, tool, arguments) for tab, tool, arguments in out if not only or tab in only]


def table(read):
    """{tab: [[text of a cell, ...] for each row]} of the "text" read."""
    found = {}
    for sheet in read.get("sheets", []):
        rows = found.setdefault(sheet["properties"]["title"], {})
        for block in sheet.get("data", []):
            for n, row in enumerate(block.get("rowData", []), block.get("startRow", 0)):
                for m, cell in enumerate(row.get("values", []), block.get("startColumn", 0)):
                    text = cell.get("formattedValue") or cell.get("userEnteredValue", {}).get("stringValue", "")
                    if text:
                        rows.setdefault(n, {})[m] = str(text)
    return found


def gate(kit, read, before):
    """What keeps the work from going on: the kit against the book."""
    tabs, red = table(read), []
    kit = Path(kit)
    same = lambda a, b: " ".join(str(a).split()) == " ".join(str(b).split())
    column = lambda tab, c: {row.get(0, ""): row.get(c, "") for row in tabs.get(tab, {}).values()}
    for tab in EARLY:
        if not tabs.get(tab):
            red.append("%s: empty or not read" % tab)
    for tab in ("Executive Summary", "Implementation Plan", "Working Group"):  # by hand: a title or a header alone is an empty tab
        if tabs.get(tab) and sum(len(row) > 1 for row in tabs[tab].values()) < 2:
            red.append("%s: only a title or a header" % tab)
    for tab, file, c in (("Requirements", "requirements.json", 1), ("Test Cases", "cases.json", 2)):
        have = column(tab, c)
        want = {r[0]: r[c] for r in load(kit / file)}
        bad = [i for i, text in want.items() if not same(split_call(have.get(i, ""))[1] if c == 2 else have.get(i, ""), text)]
        extra = [i for i in have if re.fullmatch(r"(R|SDU|SDA)-\d+", i) and i not in want]
        red += ["%s: missing or not as in the kit: %s" % (tab, ", ".join(bad))] if bad else []
        red += ["%s: left from the template or an older kit: %s" % (tab, ", ".join(extra))] if extra else []
    have, want = column("Sample Dialogs", 4), {r[0]: r[4] for r in load(kit / "dialogs.json") if len(r) > 4}
    bad = [i for i, text in want.items() if not same(have.get(i, ""), text)]
    extra = [i for i in have if re.fullmatch(r"SD[UA]-\d+\.\d+", i) and i not in want]
    red += ["Sample Dialogs: %d of %d lines missing or not as in the kit, first %s" % (len(bad), len(want), bad[0])] if bad else []
    red += ["Sample Dialogs: %d lines left from the template or an older kit, first %s" % (len(extra), extra[0])] if extra else []
    for tab in EARLY:
        for n, row in sorted(tabs.get(tab, {}).items()):
            for m, text in sorted(row.items()):
                hole = HOLE.search(text)
                if hole and (before == "calls" or not LATER.search(hole.group())):
                    red.append("%s, row %d, column %s: %s" % (tab, n + 1, chr(65 + m), hole.group()[:80]))
    return red


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="do", required=True)
    a = sub.add_parser("parts")
    for name in ("kit", "school", "titles"):
        a.add_argument(name)
    a.add_argument("--name", required=True)
    a.add_argument("--agent", default="")
    a.add_argument("--phone", default="")
    a.add_argument("--only", action="append", default=[])
    a.add_argument("-o", "--out", required=True)
    g = sub.add_parser("gate")
    g.add_argument("kit")
    g.add_argument("text")
    g.add_argument("look", nargs="?")
    g.add_argument("--before", choices=("creation", "calls"), required=True)
    g.add_argument("--report")
    args = p.parse_args(argv)
    if args.do == "parts":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        old = sorted(out.glob("[0-9][0-9]-*.json"))
        if old:
            print("RED  %s holds parts of an earlier run: use a new folder" % out)
            return 1
        for n, (tab, tool, arguments) in enumerate(parts(args.kit, load(args.school), load(args.titles), args.name, args.agent, args.phone, args.only), 1):
            path = out / ("%02d-%s.json" % (n, tab.lower().replace(" ", "-")))
            path.write_text(json.dumps({"tool": tool, "arguments": arguments}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            print("%s  %s  %d characters" % (path, tool, path.stat().st_size))
        return 0
    if args.before == "calls" and not args.look:
        p.error("--before calls needs both reads, text.json and look.json")
    red = gate(args.kit, load(args.text), args.before)
    print("\n".join("RED  " + r for r in red) or "the kit stands in the book")
    code = 1 if red else 0
    unsure = [row[0] for row in load(Path(args.kit) / "requirements.json") if row[7] == "OPEN"]
    if unsure:
        print("LOOK %d requirements are OPEN: enough for a test agent, not for a real candidate (interview_kit.py ready)" % len(unsure))
    if args.before == "calls":
        opened = next(filter(None, (book_state.book_id(Path(name).read_text(encoding="utf-8")) for name in (args.text, args.look))), "")
        sheets = [dict(sheet, book=opened) for name in (args.text, args.look) for sheet in book_check.content(name)]
        code = max(code, 1 if book_check.check(sheets, contract_load(args.report) if args.report else None) else 0)
    print("STOP: fill the Flight Book first" if code else "go on")
    return code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

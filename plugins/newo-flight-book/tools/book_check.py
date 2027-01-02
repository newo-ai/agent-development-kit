#!/usr/bin/env python3
"""Check that every tab of a Flight Book has the current form AND real content.

1. get_spreadsheet with fields ["sheets.properties.title"]; save the answer to titles.json.
2. python3 book_check.py ranges titles.json     prints two reads, "text" and "look", each with "ranges" and "fields".
3. get_spreadsheet for each of them; save the answers to text.json and look.json (a client that saves a
   long answer to a file by itself: use that file).
4. python3 book_check.py check text.json look.json --report report.json
   report.json: the agent's attribute project_attributes_private_dynamic_cv2_install_report. It shows a Contract
   Design that is older than the installed contract, and an install after which nobody wrote a row in the
   Implementation Log. Only before the agent exists the check runs without it; later it is a FIX of Contract Design.
A demo agent (Executive Summary, "Agent type" starts with "Demo") needs only the demo's tabs
(skill nfb-demo).

It prints one line for each tab (OK, NOT YET, or FIX with every reason) and ends with exit code 0 only
when nothing is left to fix. Only then does the sheet get the current Harness version. A LOOK line does not count.
Use the printed "fields" as they are: without the formulas in the text read, every formula looks typed over.
Standard library only. Python 3.8 or newer.
"""
import datetime
import json
import pathlib
import re
import sys
import time

import book_state
import chat_check
import roles
import tasks
from contract_forge import DAY, case_id, chat_only
from dialog_cells import CALL, PLACEHOLDER, USER, call_problems, lines_of, link_of, link_parts, name as cell_name, runs_of, split_call, wrong_lines
from result_cells import first_run, problems, results

# tab: (first cell of the header row, columns in order, names the tab had in older versions)
TABS = {
    "Executive Summary": ("Item", ["Item", "Value", "Source, as of"], []),
    "Implementation Plan": ("Step", ["Step", "Name", "Status", "Progress", "", "Time", "What we need from you", "What we deliver", "Materials and links", "Updated"], []),
    "Working Group": ("#", ["#", "Role", "Name", "Title", "Phone", "E-mail", "Responsible for", "Notes"], []),
    "Requirements": ("ID", ["ID", "Requirement", "Phase", "Area", "Source", "Legacy test plan IDs", "Owner", "Status", "Notes"], ["Requirements (R1)"]),
    "Sample Dialogs": ("Line ID", ["Line ID", "Start, s", "End, s", "Speaker", "Line", "Platform only", "Tools, fields", "Gates"], ["Sample Dialogs (R2)", "Sample dialogs"]),
    "Test Cases": ("ID", ["ID", "Before you call", "Caller / User Dialog", "Expected behaviour", "Failure criteria", "Requirement IDs"], ["Test cases"]),
    "Test Users": ("User ID", ["User ID", "Name", "Gender", "Age", "Phone", "E-mail", "Identifiers", "Situation", "Data", "Used in"], []),
    "Agents": ("IDN", ["IDN", "Name in the Newo platform", "Agent", "Role", "Version", "Phone", "Status", "Created by", "Notes"], []),
    "Defects": ("ID", ["ID", "Case", "Run", "What happened", "In sample dialog", "Derived into", "Transferred to instruction", "In model context", "Root cause", "Layer"], []),
    "Contract Design": ("Section", ["Section", "Count", "Notes"], ["Contract", "Contract design"]),
    "Scenario Blocks": ("Layout", ["Layout", "Scenario", "Block", "Kind", "Text the model reads", "Source in the contract", "Chars"], ["Scenario Blocks (R3)"]),
    "Implementation Log": ("Time (UTC)", ["Time (UTC)", "User e-mail", "Actor", "Message"], []),
}
SECTIONS = {"1 · Scenarios": "SC-", "2 · Tools": "TL-", "3 · Fields": "FD-", "4 · Gates": "GT-", "5 · Attributes": "AT-", "8 · Self-check": "CK-"}
PLACE = ["spreadsheetId", "sheets.properties.title", "sheets.properties.sheetId", "sheets.data.startRow", "sheets.data.startColumn"]
TEXT = PLACE + ["sheets.data.rowData.values.formattedValue", "sheets.data.rowData.values.userEnteredValue.formulaValue", "sheets.data.rowData.values.textFormatRuns",
                "sheets.data.rowData.values.hyperlink"]
LOOK = PLACE + ["sheets.data.rowData.values.effectiveFormat." + f for f in
                ("textFormat.fontFamily", "textFormat.fontSize", "textFormat.bold", "backgroundColorStyle")]
EXAMPLE = re.compile(r"<[^<>\n]{2,400}>")  # a whole cell; tags inside a real text are not examples
# In a caller's line: something that stands for a value. The caller has to say the value itself.
MASK = re.compile(r"\[[^\[\]\n]+\]|<[^<>\n]{2,}>|\{[^{}\n]+\}|[*•]{3,}|#{3,}|_{3,}|(?<![A-Za-z])[xX]{3,}(?![A-Za-z])"
                  r"|(?<=\d{3}[ .-])[xX]{2}(?![A-Za-z])|(?<![A-Za-z])[xX]{2}(?=[ .-]\d{3})")
# Not a value, but what the caller does, or the line between two calls (nfb-sample-dialogs/references/caller-lines.md). Another language: the translation behind it says so.
STAGE = re.compile(r"\[\s*(silen|paus|says (?:nothing|goodbye|no\b)|no answer|nois|background|interrupt|hangs? up|(?:is|stays?|keeps?|remains?)\b|waits?|stops?\b|press|types?|spells?|speaks|calls? |in "
                   r"|does(?: not|n't)\b|while\b|each\b|after\b|(?:laughs?|coughs?|sneezes|sighs|cries|shouts|whispers|mumbles|talks|starts|begins|breathes)\b|\d+(?:[.,]\d+)? ?s(?:ec\w*)?\b)", re.I)
# A remark, in either bracket, that names a value and does not say it: (gives the card number), [spells the last name].
HIDES = re.compile(r"(?:[\[(]\s*(?:gives|says|types|enters|dictates|spells|speaks|reads|repeats)|\[\s*(?:calls out|in))\b(?!\s+(?:no|nothing|not)\b)"
                   r"[^\[\]()\n]*\b(?:number|digits|name|date|birth|address|e-?mail|code|ssn|card)\b[^\[\]()\n]*[\])]", re.I)
COUNT = re.compile(r"\b\d+(?= digits)|\b(?:last|first) \d+|\bending in \d+", re.I)  # digits that are not the value
IDN = re.compile(r"\bC_[A-Z]{2}_\w{6,}")
ENGLISH = "2026-12-30"  # from this day on the rows of the log are in English (version 3.26)
LOGGED = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d")  # the time of a log row, UTC
MOMENTS = "before the first test|with the first calls|after a change|before the launch|full"  # of a health check
HEALTH = re.compile(r"(?<!no )\bhealth check, (%s):\s*(\d+) RED" % MOMENTS, re.I)
# What the formulas in A1 of Sample Dialogs and Test Cases count: the title rows of the dialogs, the rows with a case ID.
NUMBERED = {"Sample Dialogs": re.compile(r"([A-Z]+-\d+[a-z]?)(?: ?(\([Tt]\))| ?\(out\))? ?·"),
            "Test Cases": re.compile(r"([A-Z]+-\d+[a-z]?)(?: ?(\([Tt]\)))?")}
CASE = re.compile(r"[A-Z]+-\d+[a-z]?(?: ?\((?:p|w|t|T|out)\))*")  # the whole ID, with the channel and the direction: SDA-12(p), SDU-21(out), SDU-04 (T)
BROKEN = re.compile(r"#(?:ERROR!|REF!|NAME\?|VALUE!|DIV/0!|NUM!)$")  # not #N/A: the template shows it for a step that is not needed
PAUSE = re.compile(r"(?:…|\.\.\.)(?=.*\w)")
BY_DIGIT = re.compile(r"\d\s*(?:…|\.\.\.)(?=.*\w)|(?:…|\.\.\.)\s*\d")  # "5412… 8891"
LENGTH = re.compile(r"\[[^\[\]]*\d[^\[\]]*\]")
# The labels whose neighbour on the right is a formula in the template. The stage rows of the plan have one in Status and Progress.
FORMULAS = {"Implementation Plan": ("Overall progress", "Current step"),
            "Executive Summary": ("Current stage and step", "Overall progress", "Open decisions (OPEN requirements)", "Harness version")}
NEEDS = (("4.2", "4.1"), ("4.3", "4.2"), ("5.2", "4.2"), ("5.3", "5.1"), ("5.3", "5.2"), ("5.4", "5.3"), ("6.3", "6.2"), ("6.4", "6.2"), ("6.5", "6.2"))
READ_BACK = re.compile(r"Read back on \d{4}-\d\d-\d\d from the contract installed on the agent at (\d{4}-\d\d-\d\d \d\d:\d\d) UTC")  # contract_tab.py writes it
UNFILLED = re.compile(r"not filled|to be filled|headers only|has not been read back|coming soon", re.I)


PAYMENT = "5.1a"  # a letter, so that the steps behind it keep their numbers
PAY_LINKS = (("the agent's account", re.compile(r"https://portal\S*/customer/C_\w+")), ("Knowledge Studio", re.compile(r"https://\S*knowledge\S*/o/C_\w+")))
# The dialogs every agent needs whose callers name a day or a time (nfb-sample-dialogs/references/situations.md, part 4).
ROUGH = {"G-13": "a weekend evening", "G-19": "a time when the business is closed", "G-20": "\"late\""}
BEFORE = ("Line", "Wait", "You are", "Goal")  # what "Before you call" says in every case; "First" only when it is needed


def case_columns(cells):
    """(Before you call, dialog, first run) of the Test Cases tab, columns from 1. Older books have no "Before you call": 0."""
    header = {c: (t[0] if isinstance(t, tuple) else t) for (r, c), t in cells.items() if r == 8}
    place = {t: c for c, t in header.items()}
    before = place.get("Before you call", 0)
    return before, place.get("Caller / User Dialog", 3 if before else 2), first_run(header) or (7 if before else 6)


def unprepared(cells):
    """Cases whose "Before you call" lacks a line that a live tester needs: ['B9 (Wait, Goal)', ...]"""
    before, found = case_columns(cells)[0], []
    for r in sorted(r for (r, c), (t, _) in cells.items() if before and c == 1 and r > 8 and NUMBERED["Test Cases"].match(t)):
        said = {line.partition(":")[0].strip() for line in cells.get((r, before), ("",))[0].split("\n") if line.partition(":")[2].strip()}
        lacks = [label for label in BEFORE if label not in said]
        if lacks:
            found.append("%s%d (%s)" % (chr(64 + before), r, ", ".join(lacks)))
    return found


def unwarmed(cells):
    """Cases with a real text message whose "Before you call" does not say whether the agent's line must be warm or cold: ['B9', ...]"""
    before = case_columns(cells)[0]
    said = {r: t for (r, c), (t, _) in cells.items() if before and c == before and r > 8}
    return ["%s%d" % (chr(64 + before), r) for r, t in sorted(said.items())
            if re.search(r"receive texts", t) and "no text will come" not in t and not re.search(r"\d hours?\b", t)]


def unasked(dialogs, log):
    """Rough days and times without a sample dialog, although a caller names a day: ['G-19 (...)', ...]"""
    callers = [t for (r, c), (t, _) in dialogs.items() if c == 5 and re.match(r"(caller|user|customer)\b", dialogs.get((r, 4), ("",))[0], re.I)]
    if not any(map(DAY.search, callers)):
        return []
    named = {i for t, _ in dialogs.values() for i in re.findall(r"\bG-\d\d\b", t)}
    excused = {i for t, _ in log.values() for i in re.findall(r"\bNo rough day (G-\d\d):\s*[^\s<]", t, re.I)}
    return ["%s (%s)" % (i, what) for i, what in ROUGH.items() if i not in named | excused]


def black(sheets, dialog):
    """Test cases with a user line that is not bold blue, or an agent line that is: ['C9', 'C12', ...]"""
    found = []
    for sheet in sheets:
        for block in sheet.get("data") or [] if sheet["properties"]["title"] == "Test Cases" else []:
            for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0) + 1):
                for c, value in enumerate(row.get("values") or [], block.get("startColumn", 0) + 1):
                    said = str((value or {}).get("formattedValue", ""))
                    if r > 8 and c == dialog and any(map(USER.match, said.split("\n"))) and wrong_lines(said, runs_of(value)):
                        found.append(cell_name(r - 1, c - 1))
    return found


def misdialled(sheets, dialog):
    """Cases whose link in line 1 is wrong: ['C9 (the link is for case SDU-02)', ...]. A book without links: none."""
    values = {(r, c): value for sheet in sheets if sheet["properties"]["title"] == "Test Cases" for block in sheet.get("data") or []
              for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0) + 1)
              for c, value in enumerate(row.get("values") or [], block.get("startColumn", 0) + 1) if value and value.get("formattedValue")}
    agents = {idn for (r, _), v in values.items() if r == 2 for idn in re.findall(r"\bC_[A-Z]{2}_[A-Z0-9]{6,}", str(v["formattedValue"]))}
    found, bare, linked, passes = [], [], False, {}
    for (r, c), value in sorted(values.items()):
        said, runs = str(value["formattedValue"]), runs_of(value)
        if r < 9 or c != dialog or not any(map(USER.match, said.split("\n"))):
            continue
        cell = cell_name(r - 1, c - 1)
        case = CASE.match(str(values.get((r, 1), {}).get("formattedValue", "")))
        has_call = bool(split_call(said)[0])
        if case and chat_only(case[0]):
            if has_call:
                found.append("%s (website chat case has a call link)" % cell)
            continue
        if not has_call:
            if not (case and "(out)" in case[0]):  # the agent calls: there is nothing to click
                bare.append(cell)
            continue
        linked = True
        names = [case_id(case[0]), case[0].partition("(")[0].strip()] if case else []  # with or without what is in brackets
        linked_to = link_parts(link_of(runs)).get("case")
        why = call_problems(said, runs, linked_to if linked_to in names else "".join(names[:1]))
        called = link_parts(link_of(runs)).get("agent", "")
        passes.setdefault(link_parts(link_of(runs)).get("pass", ""), []).append(cell)
        if called and agents and called not in agents and not PLACEHOLDER.search(called):
            why.append("the link calls an agent that row 2 does not name")
        if why:
            found.append("%s (%s)" % (cell, "; ".join(why)))
    if len(passes) > 1:  # name the smaller groups, never the pass itself
        most = max(passes, key=lambda key: (len(passes[key]), bool(key)))
        found += ["%s (%s)" % (cell, "no pass, other cases have one" if not key else "another pass than the other cases" if most else "a pass, the other cases have none")
                  for key, cells in passes.items() if key != most for cell in cells]
    return found + ["%s (no \"%s\", other cases have it)" % (cell, CALL) for cell in bare if linked]


def coloured(cells, runs_from):
    """Cells of the cases with a fill of their own: ['C9', ...]. Only the result columns have colours, by their rules."""
    found = []
    for (r, c), (_, look) in sorted(cells.items()):
        rgb = (look.get("backgroundColorStyle") or {}).get("rgbColor") if look else None
        if r > 8 and c < runs_from and rgb is not None and min(rgb.get(k, 0) for k in ("red", "green", "blue")) < 0.97:
            found.append(cell_name(r - 1, c - 1))
    return found


def outdated(summary, cases, runs_from):
    """What the Executive Summary says about the last test run, compared with the newest graded column of Test Cases."""
    grades = {}
    for (r, c), (text, _) in cases.items():
        grade = text.partition("\n")[0].strip()
        if r > 8 and c >= runs_from and grade in ("Fail", "Success A", "Success B"):
            grades.setdefault(c, []).append(grade)
    if not grades:
        return ""
    column = max(grades)
    newest = cases.get((8, column), ("",))[0].partition("\n")[0].strip()
    rows = {r: t.lower() for (r, c), (t, _) in summary.items() if c == 1 and t.lower().startswith("last test run")}
    failed = grades[column].count("Fail")
    total = len(grades[column])
    number = re.match(r"(?:Run|R) ?(\d+)\b", newest, re.I)
    for label, count in (("success", total - failed), ("fail", failed)):
        row = next((r for r, title in rows.items() if label in title), None)
        value, source = (summary.get((row, c), ("",))[0] for c in (2, 3))
        rate = re.search(r"(\d+(?:[.,]\d+)?)\s*%", value)
        if not rate:
            return "the last test run has no rates for '%s': write the Success and Fail rates" % newest
        if number and not re.search(r"\b(?:Run|R) ?%s\b" % number[1], source, re.I):
            return "the last test run is not the newest one of Test Cases ('%s'): name it in column C of both rate rows" % newest
        displayed = rate[1].replace(",", ".")
        precision = len(displayed.partition(".")[2])
        scale = 10 ** precision
        rounded = (200 * scale * count + total) // (2 * total)
        if int(displayed.replace(".", "")) != rounded:
            return "the last test run %s rate for '%s' should be %s%% (%d of %d)" % (label, newest, ("%.*f" % (precision, rounded / scale)), count, total)
    return ""


def install_minute(report):
    raw = report.get("ran") if isinstance(report, dict) else None
    if not isinstance(raw, str) or not re.match(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d", raw):
        return ""
    try:
        ran = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return ""
    return (ran.astimezone(datetime.timezone.utc) if ran.tzinfo else ran).strftime("%Y-%m-%d %H:%M")


def foreign(body):
    """Rows of the log since version 3.26 that are not in English, as far as the letters show it: ['A15', ...]. Quoted words do not count."""
    found = []
    for (r, c), t in sorted(body.items()):
        if c == 1 and LOGGED.match(t) and t[:10] >= ENGLISH:
            said = re.sub(r'"[^"]*"|«[^»]*»|“[^”]*”', "", body.get((r, 4), ""))
            letters = [x for x in said if x.isalpha()]
            if sum(x > "\u024f" for x in letters) > 0.3 * len(letters):
                found.append("A%d" % r)
    return found


def undialled(cells, dialog):
    """How many call cases there are when none have a link; else 0. No reason in the log replaces the links: one command writes them."""
    said = [t for (r, c), (t, _) in cells.items() if r > 8 and c == dialog and not chat_only(cells.get((r, 1), ("",))[0])
            and "(out)" not in cells.get((r, 1), ("",))[0] and any(map(USER.match, t.split("\n")))]
    return 0 if any(split_call(t)[0] for t in said) else len(said)


def unchecked(log, last, steps):
    """What the health checks (nfb-health-check, "An agent that this project builds") lack in the Implementation Log. The last line of a moment counts."""
    lines = []
    for _, (text, _) in sorted(log.items()):
        for m in HEALTH.finditer(text):
            lines.append((m.group(1).lower(), int(m.group(2))))
    fine, lacks = {moment for moment, still_open in dict(lines).items() if not still_open}, []
    if any(last.values()) and not fine:
        lacks.append("no line 'Health check, before the first test: 0 RED' (tested long ago: 'after a change')")
    if any(steps.get(s, "").lower() in ("in progress", "done") for s in ("6.3", "6.4", "6.5")):
        if not fine & {"before the launch", "full"}:
            lacks.append("no line 'Health check, before the launch: 0 RED' (real callers for some time already: the full check, 'Health check, full: 0 RED')")
        elif lines[-1][1]:
            lacks.append("%d RED open in the last health check ('%s')" % (lines[-1][1], lines[-1][0]))
    return lacks


def uncopied(log):
    """Updates of production without the row of their copy before them (nfb-launch, move-to-production.md): nobody would know who can bring the old agent back."""
    copies, lacks = set(), []
    for (r, _), (text, _) in sorted(log.items()):
        copies.update(re.findall(r"Production copy: (PROD_\w+\.zip)", text))
        for m in re.finditer(r"Production updated:(.*)", text, re.S):
            named = re.search(r"Way back: (PROD_\w+\.zip)", m.group(1))
            if not named or named.group(1) not in copies:
                lacks.append("row %d: %s" % (r, "no row 'Production copy: %s' before it" % named.group(1) if named else "it does not name its copy ('Way back: PROD_....zip')"))
    return lacks


def unpaid(plan, header):
    """What the row 5.1a lacks once the agent exists. A link is written as an address, so that it can be read here."""
    row = next((r for (r, c), t in plan.items() if c == 1 and r > header and t[0] == PAYMENT), 0)
    if not row:
        return "no row %s 'Attach your payment method' below 5.1" % PAYMENT
    told = plan.get((row, 9), ("",))[0]
    lacks = [name for name, link in PAY_LINKS if not link.search(told)]
    return "row %s has no link to %s in 'Materials and links'" % (PAYMENT, " and ".join(lacks)) if lacks and plan.get((row, 3), ("",))[0] != "Not needed" else ""


def content(path):
    return content_of(json.loads(pathlib.Path(path).read_text(encoding="utf-8")))


def content_of(data):
    """The sheets of a get_spreadsheet answer, in every form a client saves it."""
    while isinstance(data, (str, list)) or (isinstance(data, dict) and "sheets" not in data):
        if isinstance(data, str):
            data = json.loads(data)
        elif isinstance(data, list):
            data = data[0]
        else:
            data = data.get("content", data.get("text"))
    return data["sheets"]


def grid(sheet, cells):
    """Add the sheet to {(row, column): (text, format)}, rows and columns from 1."""
    for block in sheet.get("data") or []:
        for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0) + 1):
            for c, value in enumerate(row.get("values") or [], block.get("startColumn", 0) + 1):
                if value:
                    text, look = cells.get((r, c), ("", {}))
                    cells[r, c] = (str(value.get("formattedValue", "")).strip() or text, value.get("effectiveFormat") or look)
    return cells


def dark(fmt):
    rgb = (fmt.get("backgroundColorStyle") or {}).get("rgbColor")
    return rgb is not None and bool(fmt) and rgb.get("red", 0) < 0.5 and rgb.get("green", 0) < 0.3 and rgb.get("blue", 0) < 0.3


def hides(remark):
    """True when the remark names a value, and neither digits nor anything behind a colon say which one."""
    if not HIDES.fullmatch(remark):
        return False
    behind = remark.partition(":")[2].strip(" ])")
    return not re.search(r"\d", COUNT.sub("", remark)) and (not behind or bool(HIDES.fullmatch("(says %s)" % behind)))


def masked(tab, body, text):
    """Cells where a caller's line has a placeholder instead of the test user's value: ['E12 ([name])', ...]"""
    found, dialog = [], 0
    if tab == "Test Cases":
        dialog = case_columns({(8, c): text(tab, 8, c) for c in range(1, 27)})[1]
    for (r, c), cell in sorted(body.items()):
        if tab == "Sample Dialogs" and c == 5 and re.match(r"(caller|user|customer)\b", text(tab, r, 4), re.I):
            said = [cell]
        elif tab == "Test Cases" and c == dialog and r > 8:
            said = [line for _, line, user in lines_of(cell) if user]
        else:
            continue
        hits = [m.group(0) for line in said for m in MASK.finditer(line)
                if not STAGE.match(m.group(0)) and not STAGE.match(re.sub(r"^\s*\(", "", line[m.end():]))]
        hits += [m.group(0) for line in said for m in HIDES.finditer(line) if hides(m.group(0))]
        if hits:
            found.append("%s%d (%s)" % (chr(64 + c), r, hits[0][:40]))
    return found


def unplayable(tab, body, text):
    """What a tester could only guess, as [(cell, what), ...]. Older cases may have it: they are not rewritten."""
    found = []
    if tab == "Test Cases":
        dialog = case_columns({(8, c): text(tab, 8, c) for c in range(1, 27)})[1]
        cells = [("%s%d" % (chr(64 + dialog), r), t.split("\n")) for (r, c), t in sorted(body.items()) if c == dialog and r > 8]
    else:
        cells = [("E%d" % r, [("A: " if re.match("agent", text(tab, r, 4), re.I) else "U: ") + t]) for (r, c), t in sorted(body.items())
                 if c == 5 and re.match(r"(agent|caller|user|customer)\b", text(tab, r, 4), re.I)]
    for cell, lines in cells:
        greeting, between = None, False
        for line in lines:
            line = line.strip()
            if re.search(r"\[[^\[\]]*\bS[A-Z]{1,2}-\d+", line):
                found.append((cell, "refers to another case: write its lines out"))
            if line.startswith("["):
                between = True
            elif line.startswith("A:"):
                if greeting is None:
                    greeting = line
                elif line == greeting and not between:
                    found.append((cell, "the agent greets again: is it a second call, and how long after the first?"))
                between = False
                if re.search(r"(?:…|\.\.\.)$", line):
                    found.append((cell, "an agent line ends with a bare '…'"))
            elif line.startswith("U:"):
                between = False
                spoken = re.sub(r"\[[^\[\]]*\]|\([^()]*\)", "", line)
                # one "…" between words is a hesitation; a dictation has a digit next to it, or three and more of them
                if (BY_DIGIT.search(spoken) or len(PAUSE.findall(spoken)) >= 3) and not LENGTH.search(line):
                    found.append((cell, "a pause without its length"))
    return found


def unlisted(users, cases, dialog):
    """Cases whose caller says a number (12 digits or more) of a test user whose row does not name the case."""
    owner, listed = {}, {}
    for (r, c), t in users.items():
        listed.setdefault(r, {})[c] = t
    for r, row in listed.items():
        for c in (7, 9):  # Identifiers, Data
            for number in re.findall(r"\d(?:[ -]?\d){11,18}(?!\d)", row.get(c, "")):
                owner.setdefault(re.sub(r"\D", "", number), set()).add(r)
    found = []
    for (r, c), t in sorted(cases.items()):
        name = NUMBERED["Test Cases"].match(cases.get((r, 1), ""))
        if c != dialog or not name:
            continue
        said = {re.sub(r"\D", "", n) for _, line, user in lines_of(t) if user for n in re.findall(r"\d(?:[ -]?\d){11,18}(?!\d)", line)}
        for number in sorted(said):
            rows = owner.get(number, set())
            if len(rows) == 1:  # a number of two users belongs to neither for certain
                row = listed[next(iter(rows))]
                used = row.get(10, "")
                if name.group(1) not in used and not re.search(r"\ball\b|\d\s*(?:to|-|–|\.\.+|…)\s*(?:S[A-Z]+-)?\d", used, re.I):
                    found.append("%s (%s)" % (row.get(1, ""), name.group(1)))
    return sorted(set(found))


def numbered(tab, cells, header):
    """The IDs in column A, keeping the chat suffix for comparisons between tabs."""
    hits = (NUMBERED[tab].match(t) for (r, c), (t, _) in sorted(cells.items()) if c == 1 and r > header)
    return [case_id(m[1] + (m[2] or "")) for m in hits if m]


def written_dialogs(cells):
    """{ID: the spoken lines and the title} of the Sample Dialogs."""
    out, now = {}, None
    for (r, c), (t, _) in sorted(cells.items()):
        title = NUMBERED["Sample Dialogs"].match(t) if c == 1 and r > 3 else None
        if title:
            now = case_id(title[1] + (title[2] or ""))
            out[now] = t
        elif now and c == 5:
            out[now] += "\n" + t
    return out


def chat_dialogs(channels, dialogs):
    """(FIX reasons, LOOK remarks): has a web chat of the Requirements its own (T) dialogs?"""
    wanted, (gaps, typed) = chat_check.wants_chat(channels), chat_check.dialog_gaps(dialogs)
    if wanted is None:
        return [], ["\"Channels\" of the Executive Summary is empty: phone, web chat, SMS? Only with it is it known whether (T) dialogs are due"]
    if not wanted:
        return [], ["there are (T) dialogs (%s), and \"Channels\" of the Executive Summary names no web chat: which one is right?" % some(typed)] if typed else []
    if not typed:
        return ["\"Channels\" names a web chat, and no dialog is marked (T): write them (nfb-sample-dialogs/references/templates-chat.md), get them approved, then the chat sides of the contract"], []
    needed, others = ([name for need, name in gaps if need is kind] for kind in (True, False))
    return (["no (T) dialog in which %s, and by phone there is one: a chat does it in another way (nfb-sample-dialogs/references/templates-chat.md)" % "; or ".join(needed)] if needed else [],
            ["no (T) dialog in which %s. Is it the same in the chat?" % "; or ".join(others)] if others else [])


def formula_cells(sheets):
    """{(tab, row, column)} of every cell that holds a formula."""
    found = set()
    for sheet in sheets:
        for block in sheet.get("data") or []:
            for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0) + 1):
                for c, value in enumerate(row.get("values") or [], block.get("startColumn", 0) + 1):
                    if ((value or {}).get("userEnteredValue") or {}).get("formulaValue"):
                        found.add((sheet["properties"]["title"], r, c))
    return found


def typed_over(tab, cells, header, formulas):
    """Cells that hold a formula in the template and a typed value here: ['C27', 'D27', ...]"""
    must = [(r, c + 1) for (r, c), (t, _) in cells.items() if t in FORMULAS[tab] and (c == 1 or r < header)]
    if tab == "Implementation Plan":
        must += [(r, c) for (r, first), (t, _) in cells.items() if first == 1 and t.startswith("Stage ") for c in (3, 4)]
    return ["%s%d" % (chr(64 + c), r) for r, c in sorted(must) if (tab, r, c) not in formulas]


def last_grades(cells):
    """{case ID: its latest grade, 'Fail', 'Success A', ...; None when it has results without a grade; '' when nobody ran it}
    Each row counts: SDA-12(p) and SDA-12(w) are two cases, and an ID written twice gets its row."""
    found, first = {}, case_columns(cells)[2]
    for (r, c), (t, _) in sorted(cells.items()):
        name = CASE.match(t) if c == 1 and r > 8 else None
        if name:
            runs = [cells[r, run][0] for run in range(max(at[1] for at in cells), first - 1, -1) if cells.get((r, run), ("",))[0]]
            # the newest run column first, in a cell the newest result first; RETEST and NOT RUN are no grades
            graded = (re.match(r"Fail|Success(?: [AB])?", one[0].strip()) for run in runs for one in results(run))
            case = re.sub(r" |\(out\)", "", name.group(0))
            found[case if case not in found else "%s in row %d" % (case, r)] = next((g.group(0) for g in graded if g), None if runs else "")
    return found


def contradictions(steps, agent, last):
    """What the plan says against itself or against the other tabs. A step that is missing or Not needed is no contradiction."""
    waits = lambda step: steps.get(step, "").lower() == "not started"
    found = ["%s is Done while %s is Not started" % (step, before) for step, before in NEEDS if steps.get(step) == "Done" and waits(before)]
    if agent and waits("5.1"):
        found.append("the agent exists (its IDN is in row 2) while 5.1 is Not started")
    if agent and waits(PAYMENT):
        found.append("the agent exists while %s is Not started: ask for the payment methods" % PAYMENT)
    never = [case for case, grade in last.items() if grade == ""]
    if steps.get("5.3") == "Done" and never:
        found.append("5.3 is Done while nobody ran %s" % some(never))
    fails, graded = [case for case, grade in last.items() if grade == "Fail"], [grade for grade in last.values() if grade]
    if steps.get("5.4") == "Done" and len(fails) * 20 > len(graded):  # 5.4 is Done at 95%
        found.append("5.4 is Done while the last grade is Fail in %d of %d cases (%s), more than 5%%" % (len(fails), len(graded), some(fails)))
    open_cases = [case for case, grade in last.items() if not grade]
    if steps.get("5.4") == "Done" and open_cases:  # run.md, §8.3: every case has run, the keypad cases by a live tester
        found.append("5.4 is Done while %d of %d cases %s no grade (%s)" % (len(open_cases), len(last), "has" if len(open_cases) == 1 else "have", some(open_cases)))
    return found


def some(items):
    return ", ".join(items[:8]) + (" and %d more" % (len(items) - 8) if len(items) > 8 else "")


def current_version():
    text = (pathlib.Path(__file__).resolve().parent.parent / "skills/nfb-harness/SKILL.md").read_text(encoding="utf-8")
    return re.search(r"Newo Flight Book Harness \*\*([\d.]+)\*\*", text).group(1)


def keep(sheets, grids, bad, report):
    """Write down what this check has proven, for the gate before the next test run, and print what the next message needs."""
    plan = grids.get("Implementation Plan", {})
    beside = {t: next((plan[r, k][0] for k in range(c + 1, c + 4) if plan.get((r, k), ("",))[0]), "") for (r, c), (t, _) in plan.items() if r < 7}
    agent = IDN.search(beside.get("Agent IDN", ""))
    if agent and not PLACEHOLDER.search(agent[0]):
        ids = {tab: s["properties"]["sheetId"] for s in sheets for tab in [s["properties"]["title"]] if "sheetId" in s["properties"]}
        state = book_state.save(agent[0], book=next((s["book"] for s in sheets if s.get("book")), ""), tabs=ids or None, step=beside.get("Current step"),
                                progress=beside.get("Overall progress"), check={"at": int(time.time()), "fix": bad, "harness": book_state.harness()},
                                contract=int(time.time()) if report and "Contract Design" not in bad else None)
        if book_state.memo(state):
            print("\nFor your next message:\n" + book_state.memo(state))


def check(sheets, report):
    grids = {}
    for sheet in sheets:
        grid(sheet, grids.setdefault(sheet["properties"]["title"], {}))
    titles, formulas = list(grids), formula_cells(sheets)
    text = lambda tab, r, c: grids.get(tab, {}).get((r, c), ("", {}))[0]
    plan = grids.get("Implementation Plan", {})
    steps = {t[0]: text("Implementation Plan", r, 3) for (r, c), t in plan.items() if c == 1 and re.match(r"\d\.\d[a-z]?$", t[0])}
    # In progress is not enough: a requirement or a dialog may just have been started.
    done = lambda step: steps.get(step) == "Done"
    named = bool(IDN.search(" ".join(text("Implementation Plan", 2, c) for c in range(6, 9))))
    built = [t[0] for (r, c), t in grids.get("Agents", {}).items() if c == 1 and IDN.match(t[0]) and re.match(r"(STAGE|RC)$|tested agent", text("Agents", r, 4).strip(), re.I)]
    agent = named or bool(built)  # a plan that does not name the agent must not hide an empty Contract Design
    _, dialog, runs_from = case_columns(grids.get("Test Cases", {}))
    grades = [t[0] for (r, c), t in grids.get("Test Cases", {}).items() if r > 8 and c >= runs_from and re.match(r"(Fail|Success)", t[0])]
    last = last_grades(grids.get("Test Cases", {}))
    due = {"Executive Summary": True, "Implementation Plan": True, "Implementation Log": True, "Working Group": True,
           "Requirements": done("4.1"), "Sample Dialogs": done("4.2"), "Test Cases": done("5.2") or bool(grades), "Test Users": done("3.3"),
           "Agents": agent, "Contract Design": agent, "Scenario Blocks": bool(grades), "Defects": any("Fail" in g for g in grades)}
    kind = next((text("Executive Summary", r, 2) for (r, c), v in grids.get("Executive Summary", {}).items() if c == 1 and v[0] == "Agent type"), "")
    demo = re.match(r"demo\b", kind, re.I) is not None
    unused = ("Working Group", "Test Users", "Contract Design", "Scenario Blocks", "Defects") if demo else ()
    if demo:
        due.update({tab: False for tab in unused}, **{tab: agent for tab in ("Requirements", "Sample Dialogs", "Test Cases")})
    failed, order, looks, bad_tabs = 0, [], [], []
    for tab, (first, columns, old) in TABS.items():
        cells, wrong = grids.get(tab), []
        if cells is None:
            was = [o for o in old if o in titles]
            print("FIX      %s: %s" % (tab, "still has its old name '%s'" % was[0] if was else "the tab is missing"))
            failed += 1
            bad_tabs.append(tab)
            continue
        order.append(titles.index(tab))
        title, look = cells.get((1, 1), ("", {}))
        if not title:
            wrong.append("no title in A1")
        elif look and ((look.get("textFormat") or {}).get("fontSize") != 20 or not (look.get("textFormat") or {}).get("bold")):
            wrong.append("A1 is not 20 pt bold")
        header = next((r for r in range(1, 21) if text(tab, r, 1) == first), 0)
        if not header:
            wrong.append("no header row (column A: '%s')" % first)
        else:
            missing = [name for c, name in enumerate(columns, 1) if name and not text(tab, header, c).startswith(name)]
            if missing:
                wrong.append("columns missing or moved: " + ", ".join(missing))
            if cells[header, 1][1] and not dark(cells[header, 1][1]):
                wrong.append("the header row has not the standard colour")
            fonts = {(f.get("textFormat") or {}).get("fontFamily") for (r, c), (t, f) in cells.items() if t and f} - {None, "Manrope"}
            if fonts:
                wrong.append("other fonts than Manrope: " + ", ".join(sorted(fonts)))
            striped = sorted(r for (r, c), (t, f) in cells.items() if c == 1 and r > header and t and dark(f) and tab not in ("Contract Design", "Scenario Blocks", "Working Group"))
            if striped:
                wrong.append("rows that look like a header: " + ", ".join(map(str, striped[:8])))
        body = {k: t for k, (t, f) in cells.items() if t and k[0] > (header or 2)}
        examples = sorted("%s%d" % (chr(64 + c), r) for (r, c), t in body.items() if EXAMPLE.fullmatch(t) and not (tab == "Scenario Blocks" and c == 5))
        head = " ".join(text(tab, r, 1) for r in (1, 2))
        if due[tab]:
            if not any(c == 1 for _, c in body):  # a sentence such as "filled later" in another column is no row
                wrong.append("EMPTY")
            if examples:
                wrong.append("template text not replaced: %s%s" % (", ".join(examples[:8]), " and %d more" % (len(examples) - 8) if len(examples) > 8 else ""))
            if UNFILLED.search(head) or "<" in head:
                wrong.append("line 2 says it is not filled")
            hidden = masked(tab, body, text)
            if hidden:
                wrong.append("a placeholder in the caller's words, write the test user's exact value (an action starts with what the caller does: [says nothing for 8 s]): %s%s" % (", ".join(hidden[:4]), " and %d more" % (len(hidden) - 4) if len(hidden) > 4 else ""))
        broken = ["%s%d" % (chr(64 + c), r) for (r, c), (t, f) in sorted(cells.items()) if c <= 26 and BROKEN.match(t)]
        if broken:
            wrong.append("a formula error, often a value that starts with + or =: write it with an apostrophe before it: %s" % ", ".join(broken[:8]))
        if tab in NUMBERED and due[tab]:
            look = ["%s (%s)" % found for found in unplayable(tab, body, text)]
            if look:
                looks.append("%s: %s%s" % (tab, "; ".join(look[:8]), "; and %d more" % (len(look) - 8) if len(look) > 8 else ""))
        if tab == "Sample Dialogs" and due[tab] and not demo:
            rough = unasked(cells, grids.get("Implementation Log", {}))
            if rough:
                wrong.append("callers name a day, and no dialog names the template of a rough one: %s; add the dialog and its test case, or log 'No rough day G-NN: <reason>' (nfb-sample-dialogs/references/situations.md, part 4)" % ", ".join(rough))
            told = [text("Executive Summary", r, 2) for (r, c), v in grids.get("Executive Summary", {}).items() if c == 1 and re.match(r"channels?\b", v[0], re.I)]
            if "Executive Summary" in grids:
                fix, remarks = chat_dialogs(" ".join(told), written_dialogs(cells))
                wrong += fix
                looks += ["Sample Dialogs: " + remark for remark in remarks]
        if tab == "Test Users" and due[tab]:
            missing = unlisted(body, grids.get("Test Cases", {}) and {k: t for k, (t, f) in grids["Test Cases"].items() if k[0] > 8}, dialog)
            if missing:
                looks.append("Test Users: 'Used in' does not name a case that says this user's number: %s" % ", ".join(missing[:8]))
        if tab == "Test Cases":
            lacks = unprepared(cells) if due[tab] and not demo else []
            if lacks:
                wrong.append("\"Before you call\" is not complete: %s (nfb-sheet/references/before-you-call.md)" % some(lacks))
            cold = unwarmed(cells) if due[tab] and not demo else []
            if cold:
                looks.append("Test Cases: warm or cold line is not said: %s (nfb-sheet/references/before-you-call.md)" % some(cold))
            filled = coloured(cells, runs_from)
            if filled:
                wrong.append("cells of the cases with a fill of their own: %s; white, as in the template (nfb-sheet/references/look.md)" % some(filled))
            colourless = black(sheets, dialog)
            if colourless:
                wrong.append("user lines that are not bold blue: %s; tools/dialog_cells.py fix" % some(colourless))
            calls = misdialled(sheets, dialog)
            if calls:
                wrong.append("\"%s\" is not right: %s; tools/sheet_sync.py links" % (CALL, some(calls)))
            alone = undialled(cells, dialog) if due[tab] and agent and not demo else 0
            if alone:
                wrong.append("no case has the line \"%s\" (%d cases): tools/sheet_sync.py links writes them all (nfb-sheet/references/call-link.md)" % (CALL, alone))
            ran = [c for (r, c), t in body.items() if r > 8 and c >= runs_from and re.match(r"Fail|Success", t)]
            bad = {"%s%d" % (chr(64 + c), r): problems(t, text(tab, 2, c)) for (r, c), t in sorted(body.items()) if r > 8 and ran and c == max(ran)}
            bad = ["%s (%s)" % (cell, why[0]) for cell, why in bad.items() if why]
            if bad:
                wrong.append("result cells without the standard form: %s%s; tools/result_cells.py" % (", ".join(bad[:4]), " and %d more" % (len(bad) - 4) if len(bad) > 4 else ""))
        if tab in NUMBERED and title and header:
            ids = numbered(tab, cells, header)
            if "(%d)" % len(ids) not in title.partition("·")[0]:
                wrong.append("A1 does not show the number of %s, now %d: '%s (%d) · <Business name>', with the formula of the template" % ("dialogs" if tab == "Sample Dialogs" else "cases", len(ids), tab, len(ids)))
            if tab == "Test Cases" and due[tab]:  # the other way round is allowed: a short question needs no dialog
                lost = [i for i in numbered("Sample Dialogs", grids.get("Sample Dialogs", {}), 3) if i not in ids]
                alone = [i for i in dict.fromkeys(ids) if i not in numbered("Sample Dialogs", grids.get("Sample Dialogs", {}), 3)]
                if not demo and len(alone) * 3 > len(ids):
                    looks.append("Test Cases: %d of %d cases have no sample dialog: %s. Only a short question needs none; write the others and get them approved" % (len(alone), len(ids), some(alone)))
                if lost:
                    wrong.append("sample dialogs without a test case: %s%s" % (", ".join(lost[:8]), " and %d more" % (len(lost) - 8) if len(lost) > 8 else ""))
        if tab in FORMULAS:
            typed = typed_over(tab, cells, header, formulas)
            if typed:
                wrong.append("a value typed over a formula: %s; copy the formula from the same cell of the template%s" % (
                    some(typed), "" if formulas else " (no formula in the whole book: was it read with the fields that 'ranges' prints?)"))
        if tab == "Contract Design" and agent and header and not demo:
            ids = [t for (r, c), t in body.items() if c == 1]
            empty = [name for name, prefix in SECTIONS.items() if not any(i.startswith(prefix) for i in ids)]
            if empty:
                wrong.append("sections without a row: " + ", ".join(empty))
            ran = install_minute(report)
            if not ran:
                wrong.append("not compared with the installed contract: run the check again with --report holding a valid install time")
            read_back = READ_BACK.match(text(tab, 2, 1))
            if not read_back:
                wrong.append("not read from the installed contract (line 2 has no install time): write the tab with tools/contract_tab.py")
            elif ran and read_back[1] != ran:
                wrong.append("older than the installed contract (installed %s UTC, line 2 says something else)" % ran)
        if tab == "Executive Summary" and agent and not demo:
            old = outdated(cells, grids.get("Test Cases", {}), runs_from)
            if old:
                wrong.append(old)
            old = [t for (r, c), t in sorted(body.items()) if c == 1 and re.match(r"assessor\b", t, re.I)]
            if old:
                wrong.append("rows of the separate caller agent, which is not used any more: %s; delete them (nfb-sheet/references/summary-and-contract-tabs.md)" % some(old))
        if tab == "Implementation Log" and foreign(body):
            looks.append("Implementation Log: not in English: %s. Write the next rows in English, whatever language you speak with the user" % some(foreign(body)))
        if tab == "Implementation Log" and report and not demo:
            ran = str(report.get("ran", ""))[:16].replace("T", " ")
            rows = max((m.group(0) for (r, c), t in body.items() if c == 1 for m in [LOGGED.match(t)] if m), default="")
            if LOGGED.match(ran) and rows < ran:
                wrong.append("no row since the last install (installed %s UTC, last row %s): find out who installed it and what changed, and write the row" % (ran, rows or "without a time"))
        if tab == "Implementation Log" and agent and not demo:
            lacks = unchecked(cells, last, steps)
            if lacks:
                wrong.append("%s: do the check now (nfb-health-check)" % "; ".join(lacks))
        if tab == "Implementation Log" and uncopied(cells):
            wrong.append("production was updated without its copy: %s (nfb-launch/references/move-to-production.md)" % "; ".join(uncopied(cells)))
        if tab == "Implementation Log":
            rows = [(r, *(text(tab, r, c) for c in range(1, 5))) for r in sorted({r for r, _ in cells})]
            if tasks.waiting(rows):
                wrong.append("tasks without an answer: %s; tools/tasks.py list, then do or answer each (nfb-sheet/references/tasks.md)" % ", ".join(tasks.waiting(rows)))
            if tasks.loose(rows):
                looks.append("Implementation Log: rows %s ask the next agent for something without being a task (nfb-sheet/references/tasks.md)" % some([str(r) for r in tasks.loose(rows)]))
        if tab == "Agents" and due[tab]:
            for r in sorted({r for (r, c), t in body.items() if c == 1 and IDN.match(t)}):
                role, name = text(tab, r, 4).strip(), text(tab, r, 2).strip()
                if roles.wrong_role(role):
                    wrong.append("row %d: %s (nfb-harness/references/roles.md)" % (r, roles.wrong_role(role)))
                elif name and roles.wrong_name(name, role):
                    looks.append("Agents, row %d: %s. Recommend it strongly; an agent with real callers only after a yes (nfb-harness/references/roles.md)" % (r, roles.wrong_name(name, role)))
        if tab == "Implementation Plan":
            if built and not named:
                wrong.append("row 2 does not name the agent %s of the Agents tab" % built[0])
            against = contradictions(steps, agent, last)
            if against:
                wrong.append("the plan contradicts itself: %s; set the true status" % ", ".join(against))
            card = unpaid(cells, header) if agent and not demo and header else ""
            if card:
                wrong.append(card + " (nfb-build/references/payment-methods.md)")
            version = text(tab, 2, 10)
            if version != current_version():
                wrong.append("Harness version is '%s', now %s: write it last, when every other tab is OK" % (version or "empty", current_version()))
        failed += bool(wrong)
        bad_tabs += [tab] if wrong else []
        print("%-8s %s%s" % ("FIX" if wrong else "OK" if due[tab] else "NOT YET", tab, ": " + "; ".join(wrong) if wrong else "" if due[tab] else ": not needed for a demo" if tab in unused else ": its step is not reached"))
    for look in looks:
        print("LOOK     " + look)
    if looks:
        print("         LOOK does not count. Dialogs: put it right in cases written since version 3.18, leave older ones (nfb-sample-dialogs/references/caller-lines.md).")
    fails = [case for case, grade in last.items() if grade == "Fail"]
    if fails:
        print("LOOK     Test Cases: the last grade is Fail in %s%s" % (some(fails), "" if done("5.4") else ": below 80% do not ask the user to test by phone yet; from 80% on, name these cases before the user calls"))
    if order != sorted(order):
        print("FIX      The tabs are not in the standard order: " + ", ".join(TABS))
        failed += 1
    keep(sheets, grids, bad_tabs, report)
    print("\n%s" % ("Every tab is up to date." if not failed else "%d to fix. The sheet is NOT up to date." % failed))
    return 1 if failed else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "ranges":
        titles = [s["properties"]["title"] for s in content(args[1])]
        have = [tab for tab in TABS if tab in titles]
        rows = ["%s!A1:%s%s" % (tab, "Z" if tab == "Test Cases" else "J", "" if tab in ("Implementation Log", "Sample Dialogs") else 400) for tab in have]  # a column for each run; the log and the dialogs grow without a limit
        look = ["%s!A1:C25" % tab for tab in have] + ["%s!A26:A300" % tab for tab in have if tab == "Implementation Log"] + ["%s!A26:C150" % tab for tab in have if tab == "Test Cases"]
        print(json.dumps({"text": {"ranges": rows, "fields": TEXT}, "look": {"ranges": look, "fields": LOOK}}, indent=1))
        return 0
    if len(args) >= 2 and args[0] == "check":
        report, files = None, args[1:]
        if "--report" in args:
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
            from contract_tab import load
            at = files.index("--report")
            report = load(files[at + 1])
            files = files[:at] + files[at + 2:]
        book = next(filter(None, (book_state.book_id(pathlib.Path(name).read_text(encoding="utf-8")) for name in files)), "")
        return check([dict(sheet, book=book) for name in files for sheet in content(name)], report)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())

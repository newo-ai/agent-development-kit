#!/usr/bin/env python3
"""Write into a tab of the Flight Book: only what changed, all in one batch, and never over somebody else's change.

The sheet is the only truth. Read the tab right before the write, always the whole tab, and save the answer to a file:
   get_spreadsheet, ranges ["Test Cases"], fields ["spreadsheetId", "sheets.properties", "sheets.developerMetadata", "sheets.data.startRow",
   "sheets.data.startColumn", "sheets.data.rowData.values.formattedValue", "sheets.data.rowData.values.userEnteredValue",
   "sheets.data.rowData.values.textFormatRuns", "sheets.data.rowData.values.hyperlink"]

0. links   every link CLICK HERE TO CALL of the book, in one go. Nobody types anything: the case, the caller, the goal come from the tabs
     python3 sheet_sync.py links read.json [--agent C_NE_...] [--org "Olive Bistro, a restaurant"]
   read.json: the same read with the ranges ["Implementation Plan!A1:K6", "Test Users", "Sample Dialogs", "Test Cases"].
   It writes only the cells whose link is missing, old or for another agent. "0 cells to write" is the proof that all links are right.
1. plan    single cells of a filled tab
     python3 sheet_sync.py plan read.json wanted.json [--seen earlier_read.json]
   wanted.json names a cell by the ID in column A and the column header, never by its row number:
     {"tab": "Test Cases", "rows": {
        "SDU-04": {"Expected behaviour": {"text": "the new text", "seen": "what stood there when you read it"}},
        "SDU-23": {"new": true, "Before you call": "...", "Caller / User Dialog": {"text": "A: ...\\nU: ...", "dialog": true}}}}
   "seen" missing: you expect an empty cell. --seen takes it from the read you worked from, so that you do not type it again.
   Instead of "text": "number": 0.5, "date": "2026-12-29", "formula": "=...". "runs": textFormatRuns of the cell.
   "dialog": true colours the user lines; a dialog with the link CLICK HERE TO CALL has the case there, and "agent", "org"
   stand next to "tab", as in dialog_cells.py. "people": true: you may write into a column that belongs to people.
   Nothing is written, and it is said, for: a CONFLICT (the cell holds neither "seen" nor the wanted text), an ID that is gone or
   stands twice, a new ID that is taken, a cell with a formula. Join both texts by their meaning, or ask; then plan again.
2. whole   the first filling of a tab, or a generated tab, in one go
     python3 sheet_sync.py whole read.json wanted.json [--replace]
   wanted.json: {"tab": "Requirements", "rows": [{"ID": "R-01", "Requirement": "...", ...}, ...]}, or the output of
   contract_tab.py as it is (Contract Design). It clears the old rows below, keeps what people wrote in their columns, and marks
   the tab as filled. --replace: also over rows that hold something else; it names them first.
Both print the requests when the change is small. Otherwise they write a carrier file and print the steps: it goes to Drive by its
file reference (only a file in the session's folder can be sent), its tab is copied into the book, and
     ... the same command again with --carrier-sheet-id N     prints the requests for one update_spreadsheet call.
No file references in your program: --no-carrier prints the same change as requests to type, one line for each call.
3. check   python3 sheet_sync.py check read_after.json wanted.json     every wanted cell holds its text
4. marks   python3 sheet_sync.py marks tabs.json     fields ["sheets.properties", "sheets.developerMetadata"]
   When each tab was filled completely, and by which version. The mark does not move when somebody changes the tab afterwards:
   what a cell holds is only known by reading it.

Exit code 1 when something was not written or differs. Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import hashlib
import io
import json
import pathlib
import re
import sys
import time
import zipfile
from xml.sax.saxutils import escape

from book_check import EXAMPLE, TABS, content_of
from contract_tab import LIMIT, OWN_NOTES, PART
import book_state
from call_links import cases, label_value
from dialog_cells import call_problems, link_of, link_parts, name, runs_for, runs_of, split_call, u16, write_requests, wrong_lines

SHORT, TYPED, LINKS = 300, 3000, 5000  # characters: a short cell; all cells of a plan that needs no carrier; the same with their call links
KEY = "nfb_tab"
GENERATED = ("Contract Design", "Scenario Blocks")
PEOPLE = re.compile(r"\b(?:comments?|feedback|remarks?|answers?|repl(?:y|ies))\b", re.I)  # columns that people fill
VALUE = re.compile(r"(?:[^\W\d_]+[.,]?\s*){1,3}-?\d[\d\s,.:/-]*(?:[AaPp]\.?[Mm]\.?)?")  # "May 5, 2026", "Mon 10:30 AM": Sheets may read a date
CONTROL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff\ufffe\uffff]")
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class Want:
    """What a cell shall hold. kind: text, number, formula, or link (a text with links)."""

    def __init__(self, kind="text", text="", runs=None, value=None):
        self.kind, self.text, self.runs, self.value = kind, text, runs or [], value

    @property
    def call(self):
        """The address, when the cell is a dialog with its call link: a file carries that as the link of the whole cell."""
        return link_of(self.runs) if self.kind == "link" and split_call(self.text)[0] else ""

    @property
    def typed(self):
        """No file can carry it."""
        return self.kind == "formula" or self.kind == "link" and not self.call

    def cell(self):
        if self.kind == "text":
            value = {"userEnteredValue": {"stringValue": self.text}} if self.text else {}
            return {**value, "textFormatRuns": self.runs} if self.runs else value
        return self.value if self.kind == "link" else {"userEnteredValue": {self.kind + "Value": self.value}}


def clean(text):
    """No control characters, and no apostrophe in front of a phone number: a text of the carrier stays a text."""
    text = CONTROL.sub("", str(text).replace("\r\n", "\n").replace("\r", "\n"))
    return re.sub(r"^'(?=[=+\-@\d])", "", text)


def want_of(spec, dialog=None):
    """The Want of one cell of the wanted file. dialog(spec, text) builds a dialog that has the link."""
    spec = spec if isinstance(spec, dict) else {"number" if isinstance(spec, (int, float)) else "text": spec}
    if "formula" in spec:
        return Want("formula", spec["formula"], value=spec["formula"])
    if "number" in spec:
        return Want("number", str(spec["number"]), value=spec["number"])
    if "date" in spec:
        return Want("number", spec["date"], value=(datetime.date.fromisoformat(spec["date"]) - datetime.date(1899, 12, 30)).days)
    text = clean(spec.get("text") or "")
    if spec.get("dialog"):
        return dialog(spec, text) or Want(text=text, runs=runs_for(text))
    if spec.get("runs") and text != spec["text"]:
        sys.exit("A text with runs has characters that a cell cannot hold: %r" % spec["text"][:60])
    if any("link" in run.get("format", {}) for run in spec.get("runs") or []):
        return Want("link", text, spec["runs"], {"userEnteredValue": {"stringValue": text}, "textFormatRuns": spec["runs"]})
    return Want(text=text, runs=spec.get("runs"))


class Tab:
    """One tab of a saved read. Rows and columns count from 0."""

    def __init__(self, path, title):
        self.title = title
        try:
            sheets = content_of(load(path))
        except (ValueError, TypeError, LookupError, AttributeError) as error:
            sys.exit("%s is not a saved answer of get_spreadsheet (%s)." % (path, type(error).__name__))
        sheet = next((s for s in sheets if s.get("properties", {}).get("title") == title), None)
        if sheet is None or "sheetId" not in sheet["properties"]:
            sys.exit("No tab '%s' with its sheet ID in %s. The first lines of this tool show the read." % (title, path))
        self.raw = {"sheets": sheets}
        self.id, self.marks = sheet["properties"]["sheetId"], sheet.get("developerMetadata") or []
        self.cells = {(r, c): cell for block in sheet.get("data") or []
                      for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0))
                      for c, cell in enumerate(row.get("values") or [], block.get("startColumn", 0)) if cell}
        if any(cell.get("formattedValue") for cell in self.cells.values()) and not any("userEnteredValue" in cell for cell in self.cells.values()):
            sys.exit("%s has no userEnteredValue, so a formula cannot be told from a text. The first lines of this tool show the read." % path)
        self.coloured = any("textFormatRuns" in cell for cell in self.cells.values())
        self.rows = sheet["properties"].get("gridProperties", {}).get("rowCount") or max([r + 1 for r, _ in self.cells], default=0)
        self.filled = max([r for (r, c) in self.cells if self.text(r, c)], default=-1)
        self.places, self.labels = {}, {}
        for (r, c) in sorted(self.cells):
            for label in {self.text(r, c), self.text(r, c).partition("\n")[0].strip()} - {""}:
                self.labels.setdefault(r, {}).setdefault(label, []).append(c)
        for r in range(self.filled + 1):
            if self.text(r, 0):
                self.places.setdefault(self.text(r, 0), []).append(r)
        self.heads = {"ID", "Section"} if title == "Contract Design" else {TABS[title][0]} if title in TABS else None

    def entered(self, r, c):
        return self.cells.get((r, c), {}).get("userEnteredValue") or {}

    def text(self, r, c):
        """What a person reads there; line breaks and the end of the text as this tool writes them."""
        text = self.entered(r, c).get("stringValue")
        text = self.cells.get((r, c), {}).get("formattedValue", "") if text is None else text
        return str(text).replace("\r\n", "\n").rstrip()

    def formula(self, r, c):
        return self.entered(r, c).get("formulaValue", "")

    def header(self, row, column):
        """(row, column) of this header in the table that the row belongs to, or None."""
        for r in range(row - 1, -1, -1):
            if self.heads and self.text(r, 0) not in self.heads:
                continue
            hits = self.labels.get(r, {}).get(column, [])
            if len(hits) > 1:
                sys.exit("'%s' is the header of %d columns of %s. Name them apart first." % (column, len(hits), self.title))
            if hits or self.heads:
                return (r, hits[0]) if hits else None
        return None

    def holds(self, r, c, want):
        """Does the cell hold it already? A dialog also needs its colours, when the read shows them."""
        cell, formula = self.cells.get((r, c), {}), self.formula(r, c)
        if want.kind == "formula":
            return "".join(formula.split()) == "".join(want.text.split())
        if formula:
            return False
        if want.kind == "number":
            return abs(self.entered(r, c).get("numberValue", float("inf")) - want.value) < 1e-9
        if self.text(r, c) != want.text.rstrip():
            return False
        runs = runs_of(cell)
        if want.kind == "link" and link_parts(link_of(runs)) != link_parts(link_of(want.runs)):
            return False
        return not (want.runs and want.runs == runs_for(want.text) and self.coloured and wrong_lines(want.text, runs))

    def problems(self, r, c, want):
        """After the write: '' or what differs."""
        if self.holds(r, c, want):
            runs = runs_of(self.cells.get((r, c), {}))
            return "; ".join(call_problems(want.text, runs)) if want.kind == "link" else ""
        there = self.formula(r, c) or self.text(r, c)
        if there.strip() == want.text.strip():
            return "the text is right, its colours, its link or its kind (a text, a number) are not"
        at = next((i for i, (a, b) in enumerate(zip(there, want.text)) if a != b), min(len(there), len(want.text)))
        return "%d of %d characters, differs from character %d on: %r, wanted %r" % (len(there), len(want.text), at + 1, there[at:at + 40], want.text[at:at + 40])


def load(path, once=False):
    """A JSON file. once: a name that stands twice in one object is refused, because only the last one would count."""
    def pairs(items):
        twice = {k for k, _ in items if sum(k == other for other, _ in items) > 1} if once else ()
        if twice:
            sys.exit("%s names %s twice." % (path, ", ".join(sorted(twice))))
        return dict(items)
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs)
    except (OSError, ValueError) as error:
        sys.exit("%s: %s" % (path, error))


def dialogs(tab, wanted, r, c, old=True):
    """Builds a dialog that has, or gets, its link; None for a dialog without one. old: the cell keeps its case and pass."""
    def build(spec, text):
        parts = link_parts(link_of(runs_of(tab.cells.get((r, c), {})))) if old else {}
        if not isinstance(spec["dialog"], dict) and not (parts and split_call(tab.text(r, c))[0]):
            return None
        case = dict(spec["dialog"]) if isinstance(spec["dialog"], dict) else {}
        if text:
            case["text"] = text
        where = name(r, c) if old else name(10 ** 6, c)  # a new place: nothing of the case that stands there today
        new = {"sheetId": tab.id, "agent": wanted.get("agent") or parts.get("agent", ""), "cells": {where: case},
               **{k: wanted[k] for k in ("org", "zone", "pass") if k in wanted}}
        value = write_requests(new, tab.raw)[0]["updateCells"]["rows"][0]["values"][0]
        return Want("link", value["userEnteredValue"]["stringValue"], value["textFormatRuns"], value)
    return build


def of_people(tab, column):
    if tab == "Contract Design":
        return column == "Notes"  # its column "Answer" is the self-check of the agent's builder
    return bool(PEOPLE.search(column))


def next_free(taken, ident):
    found = re.fullmatch(r"(.*?)(\d+)(\D*)", ident, re.S)
    if not found:
        return ""
    numbers = [int(m[1]) for i in taken for m in [re.match(re.escape(found[1]) + r"(\d+)(?!\d)", i)] if m]
    return "%s%0*d%s" % (found[1], len(found[2]), max(numbers + [int(found[2])]) + 1, found[3])


def compare(tab, wanted, earlier=None):
    """(changed {(row, column): Want}, new rows [index], lines that say what is held back, how many cells are equal)"""
    changed, fresh, held, same = {}, [], [], 0
    rows = wanted.get("rows")
    if not isinstance(rows, dict):
        sys.exit('"rows" is an object: {"<ID>": {"<column>": ...}}. A list of rows is for "whole".')
    for ident, columns in rows.items():
        columns = dict(columns)
        new, at = columns.pop("new", False), tab.places.get(ident.strip(), [])
        if len(at) > 1:
            held.append("TWICE     %s stands in rows %s: give them different IDs, or write this one cell by hand right after reading it" % (ident, ", ".join(str(r + 1) for r in at)))
            continue
        if not at and not new:
            held.append("NO ROW    %s is not in %s any more: somebody deleted or renamed it. Ask, or give \"new\": true" % (ident, tab.title))
            continue
        row = at[0] if at else max(tab.filled, 0) + 1 + len(fresh)
        cells = []
        for column, spec in columns.items():
            place = tab.header(row, column)
            if place is None:
                held.append("NO COLUMN %s, '%s' is not in the header of its table" % (ident, column))
                continue
            cells.append((column, place[1], spec if isinstance(spec, dict) else {"text": spec} if isinstance(spec, str) else {"number": spec}))
        built = [(column, c, spec, want_of(spec, dialogs(tab, wanted, row, c, bool(at)))) for column, c, spec in cells]
        if new and at:
            if all(tab.holds(row, c, want) for _, c, _, want in built):
                same += len(built)
            else:
                free = next_free([*tab.places, *rows], ident)
                held.append("TAKEN     %s exists by now (row %d)%s" % (ident, row + 1, ": take " + free if free else ""))
            continue
        go = {}
        for column, c, spec, want in built:
            place, there = "%s %s, '%s'" % (name(row, c), ident, column), tab.text(row, c)
            if of_people(tab.title, column) and not spec.get("people"):
                held.append('PEOPLE    %s: this column belongs to people. Asked to write there: "people": true' % place)
            elif tab.title == "Test Cases" and re.match(r"Run\b", column):
                held.append("RESULT    %s: a result has a link and a note: tools/result_cells.py add" % place)
            elif u16(want.text) > LIMIT:
                held.append("TOO LONG  %s: %d characters, a cell takes %d. Split it" % (place, u16(want.text), LIMIT))
            elif tab.holds(row, c, want) and at:
                same += 1
            elif at and tab.formula(row, c) and want.kind != "formula" and not spec.get("over"):
                held.append("FORMULA   %s: the cell holds %s" % (place, tab.formula(row, c)[:120]))
            elif at and "numberValue" in tab.entered(row, c) and want.kind == "text" and want.text:
                held.append('NUMBER    %s: the cell holds the number or date %s. Give "number" or "date", a text breaks the formulas' % (place, there))
            else:
                seen = spec.get("seen")
                if seen is None and earlier:
                    was = earlier.places.get(ident.strip(), [])
                    old = earlier.header(was[0], column) if len(was) == 1 else None
                    seen = earlier.formula(was[0], old[1]) or earlier.text(was[0], old[1]) if old else ""
                formula = tab.formula(row, c)
                number = tab.entered(row, c).get("numberValue")
                shown = {formula, there} - {""} if formula else {there} if number is None else {there, "%.15g" % number}
                if at and clean("" if seen is None else seen).rstrip() not in shown and not (seen is None and EXAMPLE.fullmatch(there)):
                    held.append("CONFLICT  %s: somebody changed it.\n--- in the sheet now\n%s\n--- you saw\n%s\n--- you want\n%s\n---"
                                % (place, formula or there or "(empty)", seen or "(empty)", want.text))
                else:
                    go[row, c] = want
        if not at:
            if len(go) < len(built) or len(built) < len(columns):
                held.append("NOT ADDED %s: a new row is written complete or not at all" % ident)
                continue
            fresh.append(row)
            go[row, 0] = Want(text=clean(ident))
            above = [name(0, c)[:-1] for c in range(1, 60) if tab.formula(tab.filled, c) and (row, c) not in go]
            if above:
                print("NOTE      %s: the row above has formulas in %s; give them in the new row too" % (ident, ", ".join(above)), file=sys.stderr)
        changed.update(go)
    return changed, fresh, held, same


def joined(cells):
    """{(row, column): kind} as few rectangles of one kind: [(kind, first row, last row, first column, last column)]"""
    open_, done = {}, []
    for r in sorted({r for r, _ in cells}):
        spans = []
        for c in sorted(c for at, c in cells if at == r):
            if spans and spans[-1][2] == c - 1 and spans[-1][0] == cells[r, c]:
                spans[-1][2] = c
            else:
                spans.append([cells[r, c], c, c])
        now = {}
        for span in map(tuple, spans):
            first = open_[span][0] if span in open_ and open_[span][1] == r - 1 else r
            now[span] = (first, r)
        done += [(k, *rows, a, b) for (k, a, b), rows in open_.items() if now.get((k, a, b), (None,))[0] != rows[0]]
        open_ = now
    return sorted(done + [(k, *rows, a, b) for (k, a, b), rows in open_.items()], key=lambda x: x[1:])


def box(sheet, r1, r2, c1, c2):
    return {"sheetId": sheet, "startRowIndex": r1, "endRowIndex": r2 + 1, "startColumnIndex": c1, "endColumnIndex": c2 + 1}


def pastes(sheet, changed, carrier):
    """A cell with a look of its own brings it along; every other one keeps the look of the tab. The link of a carrier belongs to the
    whole cell, and Sheets underlines all of its text: the last requests take that away, line 1 keeps its own underline."""
    kinds = {place: "PASTE_NORMAL" if want.runs and not want.typed else "PASTE_VALUES" for place, want in changed.items()}
    return [{"copyPaste": {"source": box(carrier, *where), "destination": box(sheet, *where), "pasteType": kind}} for kind, *where in joined(kinds)] + [
        {"repeatCell": {"range": box(sheet, *where), "cell": {"userEnteredFormat": {"textFormat": {"underline": False}}},
                        "fields": "userEnteredFormat.textFormat.underline"}}
        for _, *where in joined({place: "link" for place, want in changed.items() if want.call})]


def typed(sheet, changed):
    """updateCells requests; cells below each other in one request, as long as it stays short."""
    out, last, size = [], None, 0
    for (r, c), want in sorted(changed.items(), key=lambda item: (item[0][1], item[0][0])):
        cell = want.cell()
        fields = "userEnteredValue,textFormatRuns" if "textFormatRuns" in cell else "userEnteredValue"
        if last != (r - 1, c, fields) or size + len(want.text) > PART:
            out.append({"updateCells": {"start": {"sheetId": sheet, "rowIndex": r, "columnIndex": c}, "rows": [], "fields": fields}})
            size = 0
        out[-1]["updateCells"]["rows"].append({"values": [cell]})
        last, size = (r, c, fields), size + len(want.text)
    return out


def guarded(tab, r, c, want):
    """The request that writes only while the cell still holds the old text, or None. The replacement is read as if a person typed
    it, so a text that Sheets could take for a number, a date or a formula does not go this way."""
    raw = tab.entered(r, c).get("stringValue", "")
    fits = all(re.match(r"[^\W\d_]", t) and t.upper() not in ("TRUE", "FALSE") and (len(t) > 40 or not VALUE.fullmatch(t)) for t in (raw, want.text))
    if not fits or want.kind != "text" or want.runs or (r, c) not in tab.cells or tab.cells[r, c].get("textFormatRuns"):
        return None
    return {"findReplace": {"find": raw, "replacement": want.text, "matchCase": True, "matchEntireCell": True, "range": box(tab.id, r, r, c, c)}}


def write_xlsx(path, cells):
    """The carrier: one tab, every cell at the place it has in the book. The same cells give the same bytes."""
    def text(words):
        return '<t xml:space="preserve">%s</t>' % escape(words)

    def run(words, look):
        colour = look.get("foregroundColorStyle", {}).get("rgbColor", look.get("foregroundColor"))
        rgb = "1C0809" if colour is None else "%02X%02X%02X" % tuple(round(255 * colour.get(k, 0)) for k in ("red", "green", "blue"))
        marks = "".join(tag for key, tag in (("bold", "<b/>"), ("italic", "<i/>"), ("strikethrough", "<strike/>")) if look.get(key))
        return '<r><rPr>%s<color rgb="FF%s"/><sz val="%s"/>%s<rFont val="Manrope"/></rPr>%s</r>' % (
            marks, rgb, look.get("fontSize", 9), "<u/>" if look.get("underline") else "", text(words))

    rows, links = {}, {}
    for (r, c), want in sorted(cells.items()):
        ref = name(r, c)
        if want.call:
            links[ref] = want.call
        if want.typed or want.kind == "text" and not want.text:
            cell = '<c r="%s" s="1"/>' % ref
        elif want.kind == "number":
            cell = '<c r="%s" s="1"><v>%s</v></c>' % (ref, want.value)
        elif want.runs:
            units, starts = want.text.encode("utf-16-le"), [(x.get("startIndex", 0), x.get("format", {})) for x in want.runs]
            starts = ([(0, {})] if starts[0][0] else []) + starts + [(len(units) // 2, {})]
            cell = '<c r="%s" s="1" t="inlineStr"><is>%s</is></c>' % (ref, "".join(
                run(units[2 * a:2 * b].decode("utf-16-le"), look) for (a, look), (b, _) in zip(starts, starts[1:]) if b > a))
        else:
            cell = '<c r="%s" s="1" t="inlineStr"><is>%s</is></c>' % (ref, text(want.text))
        rows.setdefault(r, []).append(cell)
    end = max(rows) + 1  # one cell behind the last one, so that the tab is never smaller than what is copied from it
    rows[end] = ['<c r="%s" t="inlineStr"><is><t>.</t></is></c>' % name(end, max(c for _, c in cells) + 1)]
    head, main = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    office, package = "http://schemas.openxmlformats.org/officeDocument/2006/relationships", "http://schemas.openxmlformats.org/package/2006"
    kind = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    files = {
        "[Content_Types].xml": '<Types xmlns="%s/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="%ssheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="%sworksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="%sstyles+xml"/></Types>' % (package, kind, kind, kind),
        "_rels/.rels": '<Relationships xmlns="%s/relationships"><Relationship Id="rId1" Type="%s/officeDocument" Target="xl/workbook.xml"/></Relationships>' % (package, office),
        "xl/workbook.xml": '<workbook xmlns="%s" xmlns:r="%s"><sheets><sheet name="nfb-carrier" sheetId="1" r:id="rId1"/></sheets></workbook>' % (main, office),
        "xl/_rels/workbook.xml.rels": '<Relationships xmlns="%s/relationships"><Relationship Id="rId1" Type="%s/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="%s/styles" Target="styles.xml"/></Relationships>' % (package, office, office),
        "xl/styles.xml": '<styleSheet xmlns="%s"><fonts count="1"><font><sz val="9"/><color rgb="FF1C0809"/><name val="Manrope"/></font></fonts>'
            '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders>'
            '<cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf/><xf fontId="0" applyFont="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>' % main,
        "xl/worksheets/sheet1.xml": '<worksheet xmlns="%s" xmlns:r="%s"><sheetData>%s</sheetData>%s</worksheet>' % (
            main, office, "".join('<row r="%d">%s</row>' % (r + 1, "".join(cells_)) for r, cells_ in sorted(rows.items())),
            "<hyperlinks>%s</hyperlinks>" % "".join('<hyperlink ref="%s" r:id="link%d"/>' % (ref, i) for i, ref in enumerate(links)) if links else "")}
    if links:
        files["xl/worksheets/_rels/sheet1.xml.rels"] = '<Relationships xmlns="%s/relationships">%s</Relationships>' % (package, "".join(
            '<Relationship Id="link%d" Type="%s/hyperlink" Target="%s" TargetMode="External"/>' % (i, office, escape(link, {'"': "&quot;"}))
            for i, link in enumerate(links.values())))
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as book:
        for file, xml in files.items():
            info = zipfile.ZipInfo(file, (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.create_system = zipfile.ZIP_DEFLATED, 3
            book.writestr(info, head + xml)
    if path:
        pathlib.Path(path).write_bytes(data.getvalue())
    return data.getvalue()


def in_lines(before, cells, after):
    """The same change without a carrier: one JSON line for each update_spreadsheet call, none of them very long."""
    lines, size = [list(before)], 0
    for request in cells:
        length = len(json.dumps(request, ensure_ascii=False))
        if size and size + length > PART:
            lines.append([])
            size = 0
        lines[-1].append(request)
        size += length
    lines[-1] += after
    return [line for line in lines if line]


def send(args, sheet, changed, before, after, small=None):
    """Prints the requests, or writes the carrier and prints the steps."""
    def show(requests):
        print(json.dumps(requests, ensure_ascii=False, separators=(",", ":")))

    if small is not None and args.carrier_sheet_id is None:
        show(before + small + after)
        if any("findReplace" in request for request in small):
            print("Send it as one update_spreadsheet call. A findReplace whose answer has no occurrencesChanged wrote nothing: "
                  "somebody was faster. Read again and plan again.", file=sys.stderr)
        return
    if args.no_carrier:
        for line in in_lines(before, typed(sheet, changed), after):
            show(line)
        print("Each line is one update_spreadsheet call, in this order.", file=sys.stderr)
        return
    path = pathlib.Path(args.out or pathlib.Path(args.wanted).with_suffix(".carrier.xlsx")).resolve()
    if args.carrier_sheet_id is None:
        digest = hashlib.sha256(write_xlsx(path, changed)).hexdigest()
        print("Carrier: %s (%d cells, %d characters). It is temporary and stays private: share it with nobody." % (
            path, len(changed), sum(len(want.text) for want in changed.values() if not want.typed)))
        print('1. Google Drive, create_file: title "nfb-carrier", contentMimeType "%s", base64Content "sha256:%s:%s"' % (XLSX, digest, path.as_posix()))
        print("2. get_spreadsheet of the new file, fields [\"sheets.properties\"]: its sheetId. Then copy_sheet_to_another_spreadsheet into the book; the answer has the new sheetId N")
        print("3. The same command with --carrier-sheet-id N: it prints the requests. Send all of them in one update_spreadsheet call. An error: nothing was written; delete the tab \"Copy of nfb-carrier\"")
        print("4. Google Drive, trash_file: the carrier file. Read again, then: sheet_sync.py %s" % (
            'links <read>: "0 cells to write"' if args.command == "links" else "check <read> %s" % args.wanted))
        return
    if not path.is_file() or path.read_bytes() != write_xlsx(None, changed):
        sys.exit("The read or the wanted cells are not the ones that %s was made from. Run the command without --carrier-sheet-id and start again; delete the old carrier tab." % path)
    show(before + pastes(sheet, changed, args.carrier_sheet_id) + typed(sheet, {k: v for k, v in changed.items() if v.typed})
         + after + [{"deleteSheet": {"sheetId": args.carrier_sheet_id}}])


def links(args):
    """plan for the links: the wanted cells come from the tabs of the read, not from a file that somebody wrote."""
    tab = Tab(args.read, "Test Cases")
    wanted, notes = cases(tab, *(Tab(args.read, title) for title in ("Test Users", "Sample Dialogs", "Implementation Plan")), args.agent, args.org)
    for line in notes:
        print(line, file=sys.stderr)
    args.wanted, args.seen = args.read, None
    changed, _, held, same = compare(tab, wanted)
    code = plan(args, tab, wanted)
    if args.carrier_sheet_id is None:  # the proof comes from the tabs as they were read, never from the write
        raw, top = pathlib.Path(args.read).read_text(encoding="utf-8"), Tab(args.read, "Implementation Plan")
        old = book_state.load(wanted["agent"])
        book_state.save(wanted["agent"], book=book_state.book_id(raw) or args.book, tabs={**(old.get("tabs") or {}), **book_state.tabs_of(tab.raw["sheets"])},
                        links={"at": int(time.time()), "cases": len(wanted["rows"]), "open": len(changed) + len(held)},
                        step=label_value(top, "Current step"), progress=label_value(top, "Overall progress"))
    return code


def plan(args, tab=None, wanted=None):
    wanted = wanted or load(args.wanted, once=True)
    tab = tab or Tab(args.read, wanted.get("tab"))
    changed, fresh, held, same = compare(tab, wanted, Tab(args.seen, tab.title) if args.seen else None)
    print("%s: %d cells to write, %d equal already, %d held back" % (tab.title, len(changed), same, len(held)), file=sys.stderr)
    for line in held:
        print(line, file=sys.stderr)
    if not changed:
        return 1 if held else 0
    before, after = [], []
    if fresh:  # rows are inserted, so nothing is overwritten that somebody added below in the meantime
        rows = {"sheetId": tab.id, "dimension": "ROWS", "startIndex": fresh[0], "endIndex": fresh[-1] + 1}
        columns = next(columns for ident, columns in wanted["rows"].items() if columns.get("new") and ident.strip() not in tab.places)
        body = all(tab.header(fresh[0], column)[0] != tab.filled for column in columns if column != "new")  # a row takes the look of the one above
        before = [{"appendDimension": {"sheetId": tab.id, "dimension": "ROWS", "length": len(fresh)}} if fresh[0] >= tab.rows
                  else {"insertDimension": {"range": rows, "inheritFromBefore": body}}]
        after = [{"autoResizeDimensions": {"dimensions": rows}}]
    small = None
    requests = {place: guarded(tab, *place, want) for place, want in changed.items()}
    length = sum(len(want.text) + (len(tab.text(*place)) if requests[place] else 0) for place, want in changed.items())
    if length <= TYPED and all(want.typed or len(want.text) <= SHORT and len(tab.text(*place)) <= SHORT and not want.runs for place, want in changed.items()):
        small = [r for r in requests.values() if r] + typed(tab.id, {place: want for place, want in changed.items() if not requests[place]})
    elif all(want.typed or want.call for want in changed.values()) and sum(len(want.text) + len(want.call) for want in changed.values() if want.call) <= LINKS:
        small = typed(tab.id, changed)
    send(args, tab.id, changed, before, after, small)
    return 1 if held else 0


def block(tab, wanted):
    """(cells {(row, column): Want}, first row, the columns, requests of the tool that made the tab)"""
    if "parts" in wanted:  # contract_tab.py: written like update_values, where "'" keeps a text a text and "=" starts a formula
        cells = {}
        for part in wanted["parts"]:
            start = int(re.search(r"!A(\d+)", part["range"])[1]) - 1
            for r, row in enumerate(part["values"], start):
                for c, value in enumerate(row):
                    cells[r, c] = (Want("formula", value, value=value) if value.startswith("=") else
                                   Want("number", value, value=int(value)) if re.fullmatch(r"0|[1-9]\d{0,6}", value) else Want(text=clean(value)))
        return cells, 0, sorted({c for _, c in cells}), wanted.get("requests") or []
    rows = wanted.get("rows")
    if not isinstance(rows, list) or not rows:
        sys.exit('"rows" is a list of rows: [{"<column>": ...}, ...]. Single cells of a filled tab: "plan".')
    names = list(dict.fromkeys(column for row in rows for column in row))
    for r in range(tab.filled + 1):
        header = {}
        for c in sorted(c for at, c in tab.cells if at == r):
            header.setdefault(tab.text(r, c).partition("\n")[0].strip(), c)
        if all(column in header for column in names) and (not tab.heads or tab.text(r, 0) in tab.heads):
            break
    else:
        sys.exit("No row of %s has all these headers: %s" % (tab.title, ", ".join(names)))
    cells = {}
    for at, row in enumerate(rows, r + 1):
        for column in names:
            c = header[column]
            cells[at, c] = want_of(row[column], dialogs(tab, wanted, at, c, False)) if row.get(column) is not None else Want()
    return cells, r + 1, sorted({c for _, c in cells}), None


def people_columns(tab, text, last):
    """{row: (key of the item, [columns of people])} of a tab that is read, or of the one that will be written."""
    out, header = {}, {}
    for r in range(last + 1):
        first = text(r, 0)
        row = {c: text(r, c) for c in range(60)}
        if (first in tab.heads) if tab.heads else not header and any(of_people(tab.title, t) for t in row.values()):
            header = {} if first == "Section" else {c: t for c, t in row.items() if of_people(tab.title, t)}
        elif first and header:
            key = (re.match(r"\D*", first)[0], text(r, 1)) if tab.title == "Contract Design" else first  # the numbers of the items move
            out[r] = (key, list(header))
    return out


def keep_people(tab, cells, first):
    """Puts what people wrote back into the row of the same item. Returns the texts whose item is gone."""
    def new(r, c):
        return cells[r, c].text if (r, c) in cells else tab.text(r, c) if r < first else ""
    homes, lost = {}, []
    for r, (key, columns) in people_columns(tab, new, max(r for r, _ in cells)).items():
        homes.setdefault(key, (r, columns))
    for r, (key, columns) in people_columns(tab, tab.text, tab.filled).items():
        for c in columns if r >= first else ():
            text = tab.text(r, c)
            if tab.title == "Contract Design":  # what the tool itself wrote there last time is not a person's text
                text = "\n".join(line for line in text.split("\n") if not OWN_NOTES.fullmatch(line.strip()))
            if not text.strip() or tab.formula(r, c) or EXAMPLE.fullmatch(text):
                continue
            at = homes.get(key, (None,))[0]
            if at is None or (at, c) not in cells:
                lost.append("%s (%s): %s" % (tab.text(r, 0), tab.text(r, 1)[:60], text))
            elif text not in cells[at, c].text:
                made = cells[at, c].text.strip()
                cells[at, c] = Want(text=text if made in ("", "-") else made + "\n" + text)
    return lost


def whole(args):
    wanted = load(args.wanted, once=True)
    title = wanted["parts"][0]["range"].partition("!")[0].strip("'") if wanted.get("parts") else wanted.get("tab")
    tab = Tab(args.read, title)
    cells, first, columns, made = block(tab, wanted)
    last = max(r for r, _ in cells)
    long = [name(r, c) for (r, c), want in cells.items() if u16(want.text) > LIMIT]
    if long:
        sys.exit("More than %d characters in %s: split the text over two rows." % (LIMIT, ", ".join(long)))
    ids = [want.text for (r, c), want in cells.items() if c == 0 and want.text]
    twice = sorted({i for i in ids if ids.count(i) > 1}) if any("ID" in head for head in tab.heads or ["ID"]) and title not in GENERATED else []
    if twice:
        sys.exit("The same ID twice in the wanted rows: %s" % ", ".join(twice))
    body = max(first, 2) if made is not None else first
    aside = sorted({(r, c) for (r, c) in tab.cells if r >= body and c not in columns and tab.text(r, c) and not tab.formula(r, c)
                    and not EXAMPLE.fullmatch(tab.text(r, c))
                    and tab.text(r, 0) != (cells[r, 0].text if (r, 0) in cells else "")})
    if aside:
        sys.exit("Text of others would stand beside another row afterwards: %s. Move it into the Notes of its row, or write single cells with \"plan\". Example rows of the template: name these columns too, empty." % ", ".join(name(*p) for p in aside[:8]))
    if title not in GENERATED:
        typed_over = [name(r, c) for (r, c) in sorted(tab.cells) if r >= first and c in columns and tab.formula(r, c) and (r, c) in cells and cells[r, c].kind != "formula"]
        if typed_over:
            sys.exit("Formulas stand in %s: leave this column out, or give the formulas." % ", ".join(typed_over[:8]))
    lost = keep_people(tab, cells, first)
    others = [] if title in GENERATED or args.replace else sorted({r for (r, c) in tab.cells if r >= first and c in columns and tab.text(r, c)
                                                                 and not EXAMPLE.fullmatch(tab.text(r, c)) and not ((r, c) in cells and tab.holds(r, c, cells[r, c]))})
    if others:
        sys.exit("%s is not empty. These rows hold something else and would go: %s. Example rows of the template, or yours: add --replace. Otherwise \"plan\"." % (
            title, "; ".join("%d (%s)" % (r + 1, " | ".join(filter(None, (tab.text(r, c)[:30] for c in columns[:3])))) for r in others[:6]) + (" and %d more" % (len(others) - 6) if len(others) > 6 else "")))
    print("%s: rows %d to %d, %d columns, %d cells with content" % (title, first + 1, last + 1, len(columns), sum(bool(want.text) for want in cells.values())), file=sys.stderr)
    for text in lost:
        print("NOTE WITHOUT A ROW: a person wrote it, its item is gone. Put it where it belongs, or into the Implementation Log:\n%s" % text, file=sys.stderr)
    rows = max(tab.rows, last + 1)
    before = [{"appendDimension": {"sheetId": tab.id, "dimension": "ROWS", "length": rows - tab.rows}}] if rows > tab.rows else []
    after = []
    if tab.filled > last:
        spans = joined({(0, c): "" for c in columns})
        after += [{"updateCells": {"range": box(tab.id, last + 1, tab.filled, a, b), "fields": "userEnteredValue"}} for _, _, _, a, b in spans]
    for request in made or []:
        if "appendDimension" not in request:  # the number of rows comes from the read
            area = next(iter(request.values())).get("range", {})
            if area.get("endRowIndex", 0) > rows:
                area["endRowIndex"] = rows
            after.append(request)
    if made is None:
        after.append({"autoResizeDimensions": {"dimensions": {"sheetId": tab.id, "dimension": "ROWS", "startIndex": first, "endIndex": last + 1}}})
    if title == "Contract Design" and (1, 0) in cells:  # the line with the install time goes as text of its own: the log hook looks for it
        line = cells[1, 0]
        after.insert(0, typed(tab.id, {(1, 0): line})[0])
    version = json.loads((pathlib.Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    mark = json.dumps({"filled": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "harness": version})
    old = next((m for m in tab.marks if m.get("metadataKey") == KEY and "metadataId" in m), None)
    after.append({"updateDeveloperMetadata": {"dataFilters": [{"developerMetadataLookup": {"metadataId": old["metadataId"]}}],
                                              "developerMetadata": {"metadataValue": mark}, "fields": "metadataValue"}} if old else
                 {"createDeveloperMetadata": {"developerMetadata": {"metadataKey": KEY, "metadataValue": mark, "location": {"sheetId": tab.id}, "visibility": "DOCUMENT"}}})
    send(args, tab.id, cells, before, after)
    return 1 if lost else 0


def check(args):
    wanted = load(args.wanted, once=True)
    title = wanted["parts"][0]["range"].partition("!")[0].strip("'") if wanted.get("parts") else wanted.get("tab")
    tab, wrong, count = Tab(args.read, title), [], 0
    if isinstance(wanted.get("rows"), dict):
        for ident, columns in wanted["rows"].items():
            at = tab.places.get(ident.strip(), [])
            if len(at) != 1:
                wrong.append("%s %s" % (ident, "is not there" if not at else "stands twice, in rows %s: somebody took the same ID. Give yours the next free one, %s"
                                        % (", ".join(str(r + 1) for r in at), next_free(tab.places, ident))))
            for column, spec in columns.items():
                place = tab.header(at[0], column) if len(at) == 1 and column != "new" else None
                if place:
                    c = place[1]
                    count += 1
                    why = tab.problems(at[0], c, want_of(spec, dialogs(tab, wanted, at[0], c)))
                    wrong += ["%s %s, '%s': %s" % (name(at[0], c), ident, column, why)] if why else []
                elif len(at) == 1 and column != "new":
                    wrong.append("%s: no column '%s'" % (ident, column))
    else:
        cells, first, columns, _ = block(tab, wanted)
        people = people_columns(tab, lambda r, c: cells[r, c].text if (r, c) in cells else tab.text(r, c) if r < first else "", max(r for r, _ in cells))
        for (r, c), want in sorted(cells.items()):
            count += 1
            mine = want.text if want.text != "-" else ""
            why = "" if c in people.get(r, ((), ()))[1] and mine in tab.text(r, c) else tab.problems(r, c, want)
            wrong += ["%s: %s" % (name(r, c), why)] if why else []
        below = sorted({r + 1 for r, c in tab.cells if r > max(r for r, _ in cells) and c in columns and tab.text(r, c)})
        wrong += ["rows below the last one still hold text: %s" % ", ".join(map(str, below[:8]))] if below else []
    for line in wrong:
        print(line)
    print("%s: %d cells compared, %s" % (title, count, "%d differences" % len(wrong) if wrong else "all as wanted"))
    return 1 if wrong else 0


def marks(args):
    without = []
    for sheet in content_of(load(args.read)):
        title, found = sheet.get("properties", {}).get("title", "?"), []
        for mark in sheet.get("developerMetadata") or []:
            value = mark.get("metadataValue", "")
            if mark.get("metadataKey") == KEY:
                try:
                    found.append("filled %(filled)s, harness %(harness)s" % json.loads(value))
                except (ValueError, KeyError, TypeError):
                    found.append("a mark that cannot be read: %s" % value[:80])
            elif mark.get("metadataKey") == "nfb_rev":
                print("%s: nfb_rev %s" % (title, value))
        if found:
            print("%s: %s" % (title, max(found)))
        else:
            without.append(title)
    if without:
        print("No mark: %s. The first filling with \"whole\" was not finished, or the tab was filled in another way: read it." % ", ".join(without))
    print("A mark says only that the tab was filled completely then, not that nobody changed it since.")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for word, run in (("links", links), ("plan", plan), ("whole", whole), ("check", check), ("marks", marks)):
        one = commands.add_parser(word)
        one.add_argument("read", help="the saved answer of get_spreadsheet")
        one.set_defaults(run=run)
        if word not in ("marks", "links"):
            one.add_argument("wanted")
        if word == "links":
            one.add_argument("--agent", default="", help="the IDN; without it: the one in the Implementation Plan")
            one.add_argument("--org", default="", help="whom the person calls, in words; without it: the business in the Implementation Plan")
            one.add_argument("--book", default="", help="the ID of the sheet, when the read was saved without spreadsheetId")
        if word in ("links", "plan", "whole"):
            one.add_argument("--carrier-sheet-id", type=int, help="sheetId of the carrier tab in the book")
            one.add_argument("--no-carrier", action="store_true", help="requests to type, without a file")
            one.add_argument("--out", help="the carrier file; without it: beside the wanted file")
        if word == "plan":
            one.add_argument("--seen", help="the earlier read that you worked from")
        if word == "whole":
            one.add_argument("--replace", action="store_true", help="write over rows that hold something else")
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

"""python3 -m unittest test_sheet_sync   (in the folder tools)"""
import contextlib
import copy
import io
import json
import pathlib
import re
import tempfile
import time
import unittest
import zipfile
from unittest import mock
from xml.etree import ElementTree

import book_check
import contract_tab
import sheet_sync as ss
from dialog_cells import CALL, link_of, link_parts, runs_for
from test_contract_tab import CONTRACT

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
HEAD = ["ID", "Before you call", "Caller / User Dialog", "Expected behaviour", "Failure criteria", "Requirement IDs", "Tester comment"]
DIALOG = "A: Hello 🙂, how can I help?\nU: A table for two.\nA: For which day?"


class Book:
    """A small stand-in for the sheet: it does what the requests say, all or nothing."""

    def __init__(self, rows, title="Test Cases", count=60):
        self.title, self.count, self.marks = title, count, []
        self.cells = {(r, c): self.cell(v) for r, row in enumerate(rows) for c, v in enumerate(row) if v != ""}

    @staticmethod
    def cell(value):
        if isinstance(value, dict):
            return value
        if isinstance(value, float):
            return {"formattedValue": "%d%%" % (100 * value), "userEnteredValue": {"numberValue": value}}
        return {"formattedValue": value, "userEnteredValue": {"formulaValue" if value.startswith("=") else "stringValue": value}}

    def read(self):
        rows = [{"values": [self.cells.get((r, c), {}) for c in range(max([c for at, c in self.cells if at == r], default=-1) + 1)]}
                for r in range(max([r for r, _ in self.cells], default=-1) + 1)]
        return copy.deepcopy({"sheets": [{"properties": {"title": self.title, "sheetId": 7, "gridProperties": {"rowCount": self.count}},
                                          "developerMetadata": self.marks, "data": [{"rowData": rows}]}]})

    def text(self, place):
        r, c = int(re.search(r"\d+", place)[0]) - 1, ord(place[0]) - 65
        return self.cells.get((r, c), {}).get("formattedValue", "")

    def apply(self, requests, carrier=None):
        answers = []
        for request in requests:
            (kind, body), = request.items()
            answers.append({})
            if kind == "copyPaste":
                a, b = body["source"], body["destination"]
                assert a["sheetId"] == 99 and b["sheetId"] == 7
                for r in range(a["startRowIndex"], a["endRowIndex"]):
                    for c in range(a["startColumnIndex"], a["endColumnIndex"]):
                        new = copy.deepcopy(carrier.get((r, c), {}))
                        if body["pasteType"] == "PASTE_VALUES":
                            new.pop("textFormatRuns", None)
                        self.put(b["startRowIndex"] + r - a["startRowIndex"], b["startColumnIndex"] + c - a["startColumnIndex"], new)
            elif kind == "repeatCell" and body["fields"] == "userEnteredFormat.textFormat.underline":
                area = body["range"]
                for r in range(area["startRowIndex"], area["endRowIndex"]):
                    self.cells[r, area["startColumnIndex"]]["plain"] = True
            elif kind == "updateCells":
                if "range" in body:
                    for r, c in list(self.cells):
                        area = body["range"]
                        if area["startRowIndex"] <= r < area["endRowIndex"] and area["startColumnIndex"] <= c < area["endColumnIndex"]:
                            del self.cells[r, c]
                for r, row in enumerate(body.get("rows", []), body.get("start", {}).get("rowIndex", 0)):
                    value = row["values"][0].get("userEnteredValue", {})
                    shown = next(iter(value.values()), "")
                    self.put(r, body["start"]["columnIndex"], {**row["values"][0], "formattedValue": str(shown)} if value else {})
            elif kind == "findReplace":
                r, c = body["range"]["startRowIndex"], body["range"]["startColumnIndex"]
                if self.cells.get((r, c), {}).get("formattedValue") == body["find"]:
                    self.put(r, c, self.cell(body["replacement"]))
                    answers[-1] = {"findReplace": {"occurrencesChanged": 1}}
            elif kind == "insertDimension":
                a, b = body["range"]["startIndex"], body["range"]["endIndex"]
                self.cells = {(r + b - a if r >= a else r, c): v for (r, c), v in self.cells.items()}
                self.count += b - a
            elif kind == "appendDimension":
                self.count += body["length"]
            elif kind == "createDeveloperMetadata":
                self.marks.append({"metadataId": 5, **body["developerMetadata"]})
            elif kind == "updateDeveloperMetadata":
                self.marks[0]["metadataValue"] = body["developerMetadata"]["metadataValue"]
        return answers

    def put(self, r, c, cell):
        assert r < self.count
        self.cells.pop((r, c), None)
        if cell:
            self.cells[r, c] = cell


def carrier_of(path):
    """What Google Sheets reads from the xlsx."""
    cells = {}
    with zipfile.ZipFile(path) as book:
        for file in book.namelist():
            ElementTree.fromstring(book.read(file))
        for cell in ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(NS + "c"):
            letters, row = re.fullmatch(r"([A-Z]+)(\d+)", cell.get("r")).groups()
            column = 0
            for letter in letters:
                column = column * 26 + ord(letter) - 64
            text, runs = "", []
            if cell.find(NS + "v") is not None:
                value = float(cell.find(NS + "v").text)
                cells[int(row) - 1, column - 1] = {"formattedValue": str(value), "userEnteredValue": {"numberValue": value}}
                continue
            for run in cell.iter(NS + "r"):
                look = run.find(NS + "rPr")
                rgb = look.find(NS + "color").get("rgb")
                runs.append({"startIndex": ss.u16(text), "format": {"bold": look.find(NS + "b") is not None, "foregroundColorStyle": {
                    "rgbColor": {k: int(rgb[i:i + 2], 16) / 255 for k, i in (("red", 2), ("green", 4), ("blue", 6))}}}})
                text += run.find(NS + "t").text
            text = text or "".join(t.text or "" for t in cell.iter(NS + "t"))
            if text:
                cells[int(row) - 1, column - 1] = {"formattedValue": text, "userEnteredValue": {"stringValue": text}, **({"textFormatRuns": runs} if runs else {})}
    return cells


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)

    def file(self, name, data):
        (self.folder / name).write_text(json.dumps(data), encoding="utf-8")
        return str(self.folder / name)

    def call(self, *arguments):
        """(exit code, what goes to stdout, what goes to stderr)"""
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["sheet_sync.py", *arguments]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = ss.main()
            except SystemExit as stop:
                code = 1
                err.write(str(stop))
        return code, out.getvalue(), err.getvalue()

    def write(self, command, book, wanted, *more):
        """The whole way with a carrier; the requests, and the text of the first call."""
        read, new = self.file("read.json", book.read()), self.file("wanted.json", wanted)
        code, out, err = self.call(command, read, new, *more)
        self.assertIn("Carrier:", out, err)
        file = re.search(r'"sha256:([0-9a-f]{64}):([^"]+)"', out)
        self.assertEqual(ss.hashlib.sha256(pathlib.Path(file[2]).read_bytes()).hexdigest(), file[1])
        requests = json.loads(self.call(command, read, new, *more, "--carrier-sheet-id", "99")[1])
        self.assertEqual(requests[-1], {"deleteSheet": {"sheetId": 99}})
        book.apply(requests[:-1], carrier_of(file[2]))
        return requests, code, err

    def right(self, book, wanted):
        code, out, _ = self.call("check", self.file("after.json", book.read()), self.file("wanted.json", wanted))
        self.assertEqual(code, 0, out)


def cases(count=3):
    return [["Test Cases · Example"], HEAD] + [["SDU-%02d" % i, "Line: any", "", "books %d" % i, "no booking", "R-%02d" % i, ""] for i in range(1, count + 1)]


def want(rows, **more):
    return {"tab": "Test Cases", "rows": rows, **more}


class Plan(Base):
    def test_a_row_that_moved_is_found_by_its_id(self):
        book = Book(cases())
        book.apply([{"insertDimension": {"range": {"startIndex": 2, "endIndex": 4}}}])
        wanted = want({"SDU-02": {"Expected behaviour": {"text": "x" * 400, "seen": "books 2"}}})
        requests, code, _ = self.write("plan", book, wanted)
        self.assertEqual((code, book.text("D6"), book.text("D5")), (0, "x" * 400, "books 1"))
        self.assertEqual(requests[0]["copyPaste"]["pasteType"], "PASTE_VALUES")
        self.right(book, wanted)

    def test_an_equal_cell_is_skipped(self):
        code, out, err = self.call("plan", self.file("r", Book(cases()).read()), self.file("w", want({"SDU-01": {"Expected behaviour": "books 1"}})))
        self.assertEqual((code, out), (0, ""))
        self.assertIn("0 cells to write, 1 equal", err)

    def test_a_conflict_is_not_written_and_shows_both_texts(self):
        book = Book(cases())
        wanted = want({"SDU-01": {"Expected behaviour": {"text": "mine", "seen": "older"}, "Failure criteria": {"text": "wrong day", "seen": "no booking"}},
                       "SDU-02": {"Expected behaviour": "I expect an empty cell"}})
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", wanted))
        self.assertEqual(code, 1)
        self.assertEqual(len(json.loads(out)), 1)
        self.assertEqual(err.count("CONFLICT"), 2)
        self.assertRegex(err, r"(?s)in the sheet now\nbooks 1\n.*you saw\nolder\n.*you want\nmine")

    def test_the_earlier_read_says_what_was_seen(self):
        earlier = self.file("earlier", Book(cases()).read())
        book = Book(cases())
        book.cells[2, 3] = book.cell("somebody was here")
        wanted = self.file("w", want({"SDU-01": {"Expected behaviour": "mine"}, "SDU-02": {"Expected behaviour": "mine too"}}))
        code, out, err = self.call("plan", self.file("r", book.read()), wanted, "--seen", earlier)
        self.assertIn("CONFLICT  D3 SDU-01", err)
        self.assertEqual([r["updateCells"]["start"]["rowIndex"] for r in json.loads(out)], [3])

    def test_a_deleted_row_a_double_id_and_an_unknown_column(self):
        book = Book(cases())
        book.cells[4, 0] = book.cell("SDU-01")
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", want(
            {"SDU-03": {"Expected behaviour": "a"}, "SDU-01": {"Expected behaviour": "b"}, "SDU-02": {"Expected": "c"}})))
        self.assertEqual((code, out), (1, ""))
        for line in ("NO ROW    SDU-03", "TWICE     SDU-01 stands in rows 3, 5", "NO COLUMN SDU-02, 'Expected'"):
            self.assertIn(line, err)

    def test_new_rows_go_below_the_last_one_and_take_no_used_id(self):
        book = Book(cases())
        wanted = want({"SDU-04": {"new": True, "Expected behaviour": "y" * 400}, "SDU-05": {"new": True, "Expected behaviour": "z" * 400}})
        requests, code, _ = self.write("plan", book, wanted)
        self.assertEqual(requests[0]["insertDimension"], {"range": {"sheetId": 7, "dimension": "ROWS", "startIndex": 5, "endIndex": 7}, "inheritFromBefore": True})
        self.assertEqual((book.text("A6"), book.text("A7"), book.text("D7")), ("SDU-04", "SDU-05", "z" * 400))
        self.right(book, wanted)
        read = self.file("r", book.read())
        self.assertIn("2 equal", self.call("plan", read, self.file("w", wanted))[2])  # sent twice: nothing happens
        code, out, err = self.call("plan", read, self.file("w", want({"SDU-04": {"new": True, "Expected behaviour": "another case"}})))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("take SDU-06", err)

    def test_the_first_row_does_not_take_the_look_of_the_header(self):
        for count, step in ((60, "insertDimension"), (2, "appendDimension")):
            book = Book(cases(0), count=count)
            code, out, _ = self.call("plan", self.file("r", book.read()), self.file("w", want({"SDU-01": {"new": True, "Expected behaviour": "ok"}})))
            first = json.loads(out)[0]
            self.assertIn(step, first)
            self.assertFalse(first[step].get("inheritFromBefore", False))
            book.apply(json.loads(out))
            self.assertEqual(book.text("A3"), "SDU-01")

    def test_the_next_free_id(self):
        self.assertEqual(ss.next_free(["SDU-09", "SDU-22", "SDA-40"], "SDU-22"), "SDU-23")
        self.assertEqual(ss.next_free(["D-09"], "D-09"), "D-10")

    def test_formulas_and_numbers(self):
        rows = [["Step", "Progress", "Total"], ["1.1", 0.5, "=SUM(B2:B9)"]]
        wanted = {"tab": "Plan", "rows": {"1.1": {"Progress": {"text": "100%", "seen": "50%"}, "Total": {"text": "7", "seen": "=SUM(B2:B9)"}}}}
        code, out, err = self.call("plan", self.file("r", Book(rows, "Plan").read()), self.file("w", wanted))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("NUMBER    B2", err)
        self.assertIn("FORMULA   C2 1.1, 'Total': the cell holds =SUM(B2:B9)", err)
        wanted["rows"]["1.1"] = {"Progress": {"number": 1, "seen": "50%"}, "Total": {"formula": "=SUM(B2:B5)", "seen": "=SUM(B2:B9)"}}
        book = Book(rows, "Plan")
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", wanted))
        self.assertEqual(code, 0, err)
        self.assertIn('{"formulaValue":"=SUM(B2:B5)"}', out)
        self.assertIn('{"numberValue":1}', out)

    def test_a_formula_that_shows_nothing_is_not_an_empty_cell(self):
        book = Book([["ID", "Rate"], ["R-1", {"userEnteredValue": {"formulaValue": '=IF(1,"")'}}]], "Rates")
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", {"tab": "Rates", "rows": {"R-1": {"Rate": {"formula": "=1"}}}}))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("CONFLICT", err)

    def test_the_colours_of_a_dialog(self):
        book = Book(cases())
        wanted = want({"SDU-01": {"Caller / User Dialog": {"text": DIALOG, "dialog": True}, "Expected behaviour": {"text": "e" * 400, "seen": "books 1"}}})
        requests, _, _ = self.write("plan", book, wanted)
        self.assertEqual([r["copyPaste"]["pasteType"] for r in requests[:-1]], ["PASTE_NORMAL", "PASTE_VALUES"])
        self.assertFalse(ss.wrong_lines(DIALOG, book.cells[2, 2]["textFormatRuns"]))
        self.assertEqual([r["startIndex"] for r in book.cells[2, 2]["textFormatRuns"]], [r["startIndex"] for r in runs_for(DIALOG)])
        self.right(book, wanted)
        book.cells[2, 2]["textFormatRuns"] = []  # somebody typed into the cell: black
        self.assertIn("colours", self.call("check", self.file("after", book.read()), self.file("w", wanted))[1])

    def test_a_dialog_with_the_link_keeps_its_case(self):
        case = {"case": "SDU-01", "title": "Book", "phone": "16505550101", "name": "Maya Carter", "situation": "You are a guest.", "goal": "Book a table."}
        wanted = want({"SDU-01": {"Caller / User Dialog": {"text": DIALOG, "dialog": case}}}, agent="C_NE_EXAMPLE", org="Olive Bistro")
        book = Book(cases())
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", wanted))
        book.apply(json.loads(out))
        self.assertTrue(book.text("C3").startswith(CALL))
        new = want({"SDU-01": {"Caller / User Dialog": {"text": DIALOG + "\nU: Today.", "dialog": True, "seen": book.text("C3")}}})
        code, out, err = self.call("plan", self.file("r", book.read()), self.file("w", new))
        self.assertEqual(code, 0, err)
        book.apply(json.loads(out))
        parts = link_parts(link_of(book.cells[2, 2]["textFormatRuns"]))
        self.assertEqual((parts["case"], parts["agent"]), ("SDU-01", "C_NE_EXAMPLE"))
        self.assertIn("U: Today.", parts["lines"])
        self.right(book, new)

    def test_a_carried_link_does_not_underline_the_dialog(self):
        def linked(address):
            return ss.Want("link", CALL + "\n\nU: Hi", [{"format": {"link": {"uri": address}}}])
        requests = ss.pastes(7, {(2, 2): linked("https://a"), (3, 2): linked("https://b"), (4, 2): ss.Want(text="x"), (6, 2): linked("https://c")}, 99)
        plain = [r["repeatCell"] for r in requests if "repeatCell" in r]
        self.assertEqual([r["range"] for r in plain], [ss.box(7, 2, 3, 2, 2), ss.box(7, 6, 6, 2, 2)])
        self.assertIs(plain[0]["cell"]["userEnteredFormat"]["textFormat"]["underline"], False)
        self.assertIn("copyPaste", requests[0])  # first the paste, which brings the underline, then the request that takes it away

    def test_neighbours_become_rectangles(self):
        cells = {(r, c): "V" for r in (2, 3, 4) for c in (1, 2)}
        cells.update({(3, 4): "V", (4, 4): "N", (6, 1): "V"})
        self.assertEqual(ss.joined(cells), [("V", 2, 4, 1, 2), ("V", 3, 3, 4, 4), ("N", 4, 4, 4, 4), ("V", 6, 6, 1, 1)])

    def test_short_changes_need_no_carrier_and_lose_to_a_faster_person(self):
        book = Book(cases())
        wanted = want({"SDU-01": {"Expected behaviour": {"text": "asks for the day", "seen": "books 1"}, "Failure criteria": {"text": "wrong day", "seen": "no booking"}}})
        read = self.file("r", book.read())
        code, out, _ = self.call("plan", read, self.file("w", wanted))
        self.assertNotIn("copyPaste", out)
        book.cells[2, 4] = book.cell("changed a second ago")
        answers = book.apply(json.loads(out))
        self.assertIn({}, answers)
        self.assertEqual(book.text("E3"), "changed a second ago")

    def test_a_text_that_sheets_would_read_as_a_value_is_not_replaced(self):
        for text in ("+1 650 555 0100", "12", "May 5", "TRUE", "=x", "2026-12-29"):
            tab = ss.Tab(self.file("r", Book([["ID", "A"], ["1", "Open"]], "T").read()), "T")
            self.assertIsNone(ss.guarded(tab, 1, 1, ss.Want(text=text)), text)
            self.assertIsNotNone(ss.guarded(tab, 1, 1, ss.Want(text="In progress")))

    def test_columns_of_people_and_results(self):
        rows = {"SDU-01": {"Tester comment": "mine", "Run 1": "Fail"}}
        table = cases()
        table[1] = HEAD + ["Run 1"]
        read = self.file("r", Book(table).read())
        code, out, err = self.call("plan", read, self.file("w", want(rows)))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("PEOPLE    G3", err)
        self.assertIn("result_cells.py", err)
        rows["SDU-01"] = {"Tester comment": {"text": "mine", "people": True}}
        self.assertEqual(self.call("plan", read, self.file("w", want(rows)))[0], 0)

    def test_long_and_special_texts(self):
        self.assertIn("TOO LONG", self.call("plan", self.file("r", Book(cases()).read()), self.file("w", want({"SDU-01": {"Before you call": {"text": "x" * 49001, "seen": "Line: any"}}})))[2])
        texts = {"SDU-01": "'+1 650 555 0100", "SDU-02": "=1+1 is a text\x07 <b> & \"q\"", "SDU-03": "  two  spaces\r\nПривет 🙂\n" + "w" * 48000}
        book = Book(cases())
        for r in (2, 3, 4):
            book.cells.pop((r, 1))
        wanted = want({i: {"Before you call": t} for i, t in texts.items()})
        self.write("plan", book, wanted)
        self.assertEqual((book.text("B3"), book.text("B4")), ("+1 650 555 0100", "=1+1 is a text <b> & \"q\""))
        self.assertTrue(book.text("B5").startswith("  two  spaces\nПривет 🙂\nw"))
        self.right(book, wanted)

    def test_an_old_carrier_is_refused(self):
        book, wanted = Book(cases()), want({"SDU-01": {"Expected behaviour": {"text": "x" * 400, "seen": "books 1"}}})
        read = self.file("r", book.read())
        self.call("plan", read, self.file("w", wanted))
        wanted["rows"]["SDU-01"]["Expected behaviour"]["text"] = "y" * 400
        code, out, err = self.call("plan", read, self.file("w", wanted), "--carrier-sheet-id", "99")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("start again", err)

    def test_without_file_references(self):
        book, texts = Book(cases(9)), {"SDU-%02d" % i: "t" * 9000 for i in range(1, 10)}
        wanted = want({i: {"Expected behaviour": {"text": t, "seen": "books %d" % int(i[-2:])}} for i, t in texts.items()})
        code, out, _ = self.call("plan", self.file("r", book.read()), self.file("w", wanted), "--no-carrier")
        self.assertGreater(len(out.splitlines()), 3)
        for line in out.splitlines():
            self.assertLess(len(line), 25000)
            book.apply(json.loads(line))
        self.right(book, wanted)

    def test_the_same_id_twice_in_the_file_is_refused(self):
        (self.folder / "w").write_text('{"tab": "Test Cases", "rows": {"SDU-01": {}, "SDU-01": {}}}')
        self.assertIn("SDU-01 twice", self.call("plan", self.file("r", Book(cases()).read()), str(self.folder / "w"))[2])

    def test_a_read_without_the_entered_values_is_refused(self):
        read = Book(cases()).read()
        for row in read["sheets"][0]["data"][0]["rowData"]:
            for cell in row["values"]:
                cell.pop("userEnteredValue", None)
        self.assertIn("userEnteredValue", self.call("plan", self.file("r", read), self.file("w", want({})))[2])

    def test_a_large_tab_takes_less_than_a_second(self):
        columns = ["Col %02d" % i for i in range(24)]
        book = Book([["ID"] + columns] + [["R-%02d" % r] + ["old"] * 24 for r in range(40)], "Large")
        wanted = {"tab": "Large", "rows": {"R-%02d" % r: {c: {"text": "new text " * 9, "seen": "old"} for c in columns} for r in range(40)}}
        read, new = self.file("r", book.read()), self.file("w", wanted)
        start = time.perf_counter()
        self.call("plan", read, new)
        out = self.call("plan", read, new, "--carrier-sheet-id", "99")[1]
        self.assertLess(time.perf_counter() - start, 2)  # two runs
        self.assertEqual(len(json.loads(out)), 2)


class Whole(Base):
    def test_the_first_filling(self):
        book = Book(cases(0) + [["<SDU-01>", "<which phone>"]])
        wanted = {"tab": "Test Cases", "rows": [{"ID": "SDU-%02d" % i, "Caller / User Dialog": {"text": DIALOG, "dialog": True}, "Expected behaviour": "+%d" % i,
                                                 "Requirement IDs": 5 if i == 2 else ""} for i in range(1, 70)]}
        requests, code, _ = self.write("whole", book, wanted)
        self.assertEqual(code, 0)
        self.assertEqual(requests[0]["appendDimension"]["length"], 11)
        self.assertEqual((book.text("A71"), book.text("D3"), book.cells[3, 5]["userEnteredValue"]), ("SDU-69", "+1", {"numberValue": 5.0}))
        self.assertEqual(json.loads(book.marks[0]["metadataValue"])["harness"], book_check.current_version())
        self.assertNotRegex(json.dumps(requests), r'"\d{4}-\d\d-\d\d \d\d:\d\d')  # the log hook would take it for a log row
        self.right(book, wanted)
        out = self.call("marks", self.file("m", book.read()))[1]
        self.assertRegex(out, r"Test Cases: filled \d{4}.*harness " + re.escape(book_check.current_version()))

    def test_rows_of_somebody_are_named_first(self):
        book, wanted = Book(cases()), {"tab": "Test Cases", "rows": [{"ID": "SDU-07", "Expected behaviour": "e"}]}
        read, new = self.file("r", book.read()), self.file("w", wanted)
        code, out, err = self.call("whole", read, new)
        self.assertEqual((code, out), (1, ""))
        self.assertIn("would stand beside another row", err)
        for r in (2, 3, 4):
            for c in (1, 4, 5):
                book.cells.pop((r, c))
        self.assertIn("--replace", self.call("whole", self.file("r", book.read()), new)[2])
        self.write("whole", book, wanted, "--replace")
        self.assertEqual((book.text("A3"), book.text("A4"), book.text("D5")), ("SDU-07", "", ""))
        self.right(book, wanted)

    def test_a_tab_without_a_mark_is_named(self):
        self.assertIn("No mark: Test Cases", self.call("marks", self.file("m", Book(cases()).read()))[1])

    def contract(self, contract, business="Example"):
        source, out = self.file("contract.json", contract), io.StringIO()
        with mock.patch("sys.argv", ["contract_tab.py", source, "--business", business, "--sheet-id", "7", "--date", "2026-12-29"]), contextlib.redirect_stdout(out):
            contract_tab.main()
        return json.loads(out.getvalue())

    def test_contract_design_from_the_output_of_contract_tab(self):
        book, made = Book([["<title>"]], "Contract Design", count=30), self.contract(CONTRACT)
        requests, _, _ = self.write("whole", book, made)
        self.right(book, made)
        rows = {book.text("A%d" % r): r for r in range(1, 90)}
        self.assertEqual(book.text("C%d" % rows["FD-01"]), "=who books")
        self.assertIn('=COUNTIF(A:A,"SC-*")', json.dumps(requests).replace('\\"', '"'))
        self.assertTrue(any("repeatCell" in r for r in requests))
        self.assertTrue(all(r["repeatCell"]["range"]["endRowIndex"] <= book.count for r in requests if "repeatCell" in r))
        line = [r["updateCells"] for r in requests if r.get("updateCells", {}).get("start") == {"sheetId": 7, "rowIndex": 1, "columnIndex": 0}]
        self.assertTrue(line[0]["rows"][0]["values"][0]["userEnteredValue"]["stringValue"].startswith("Read back on"))  # hooks/flight_log.py

        # A person wrote notes; then a gate went away, so the numbers of the items moved and the tab is shorter.
        at = {book.text("B%d" % r): r for r in range(1, 90)}
        for item, text in (("booked", "Ask the owner"), ("has_name", book.text("H%d" % at["has_name"]) + "\nKeep it"), ("ready", "Gone item")):
            book.cells[at[item] - 1, 7] = book.cell(text)
        less = json.loads(json.dumps(CONTRACT))
        del less["gates"]["ready"], less["fields"]["party_size"]
        made = self.contract(less)
        requests, code, err = self.write("whole", book, made)
        self.assertEqual(code, 1)
        self.assertRegex(err, r"NOTE WITHOUT A ROW[^\n]*\n[^\n]*ready[^\n]*Gone item")
        at = {book.text("B%d" % r): r for r in range(1, 90)}
        self.assertEqual((book.text("H%d" % at["booked"]), book.text("H%d" % at["has_name"])), ("Ask the owner", "Keep it"))
        self.assertIn("updateDeveloperMetadata", json.dumps(requests))
        self.right(book, made)


if __name__ == "__main__":
    unittest.main()

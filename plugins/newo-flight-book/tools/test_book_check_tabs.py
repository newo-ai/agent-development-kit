"""python3 -m unittest test_book_check_tabs   (in the folder tools)

One complete Flight Book that passes, then the same book with one thing wrong at a time."""
import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import book_check

IDN = "C_NE_EXAMPLE"
TAPE = "https://portal.newo.ai/customer/%s/recording/11111111-0000-4000-8000-00000000000f" % IDN
DARK = {"textFormat": {"fontFamily": "Manrope", "fontSize": 9}, "backgroundColorStyle": {"rgbColor": {"red": 0.1, "green": 0.1, "blue": 0.1}}}
PLAIN = {"textFormat": {"fontFamily": "Manrope", "fontSize": 9}, "backgroundColorStyle": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}
TITLE = {"textFormat": {"fontFamily": "Manrope", "fontSize": 20, "bold": True}}


class Book:
    def __init__(self):
        self.tabs = {}
        for tab, (first, columns, _) in book_check.TABS.items():
            self.tabs[tab] = {(1, 1): tab + " · Olive Bistro", (2, 1): "Updated 24.12.2026"}
            for c, column in enumerate(columns, 1):
                self.tabs[tab][4, c] = column
                self.tabs[tab][5, c] = "x"
        self.tabs["Sample Dialogs"].update({(1, 1): "Sample Dialogs (2) · Olive Bistro", (5, 1): "SDU-01 · HAPPY PATH · books a table", (6, 1): "SDU-01.01",
                                            (7, 1): "SDA-02(out) · REMINDER · confirms the table"})
        self.look = {(tab, 1, 1): TITLE for tab in self.tabs}
        self.look.update({(tab, 4, 1): DARK for tab in self.tabs})
        self.look.update({(tab, 5, 1): PLAIN for tab in self.tabs})
        plan = self.tabs["Implementation Plan"]
        plan.update({(2, 7): "Agent: " + IDN, (2, 10): book_check.current_version()})
        for r, step in enumerate(("3.3", "4.1", "4.2", "5.2"), 6):
            plan.update({(r, 1): step, (r, 3): "Done"})
        self.tabs["Executive Summary"].update({(6, 1): "Assessor status", (6, 2): "ready"})
        cases = self.tabs["Test Cases"]
        for c, column in enumerate(book_check.TABS["Test Cases"][1], 1):  # its header stands in row 8
            del cases[4, c], cases[5, c]
            cases.update({(8, c): column, (9, c): "x"})
        cases.update({(1, 1): "Test Cases (3) · Olive Bistro", (9, 1): "SDU-01", (10, 1): "SDA-02 (out)", (11, 1): "SDU-03"})  # SDU-03: a short question
        cases.update({(2, 6): IDN, (9, 6): "Success A\n" + TAPE})
        self.look["Test Cases", 8, 1] = DARK
        contract = self.tabs["Contract Design"]
        contract[2, 1] = "Read back on 2026-12-24 from the contract installed on the agent at 2026-12-23 10:15 UTC"
        for r, prefix in enumerate(book_check.SECTIONS.values(), 6):
            contract[r, 1] = prefix + "01"

    def sheets(self):
        out = []
        for tab, cells in self.tabs.items():
            block = [{"startRow": r - 1, "startColumn": c - 1, "rowData": [{"values": [{"formattedValue": t}]}]} for (r, c), t in cells.items()]
            block += [{"startRow": r - 1, "startColumn": c - 1, "rowData": [{"values": [{"effectiveFormat": f}]}]}
                      for (name, r, c), f in self.look.items() if name == tab]
            out.append({"properties": {"title": tab}, "data": block})
        return out

    def check(self, report=None):
        """(exit code, {tab: its line})"""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = book_check.check(self.sheets(), report)
        lines = out.getvalue().split("\n")
        return code, {tab: next((l for l in lines if l[9:].split(":")[0] == tab), "") for tab in book_check.TABS}, out.getvalue()


class Values(unittest.TestCase):
    def test_a_formula_error_is_found_and_the_na_of_the_plan_is_not(self):
        book = Book()
        book.tabs["Implementation Plan"][9, 6] = "#N/A"
        self.assertEqual(book.check()[0], 0)
        book.tabs["Test Users"][6, 5] = "#ERROR!"
        code, lines, _ = book.check()
        self.assertEqual(code, 1)
        self.assertIn("a formula error", lines["Test Users"])
        self.assertIn("E6", lines["Test Users"])

    def test_a_case_that_the_test_user_does_not_list_is_a_look(self):
        book = Book()
        book.tabs["Test Users"].update({(6, 1): "TU-12", (6, 9): "card 4321 0123 5678 1234", (6, 10): "SDA-23, SDA-43"})
        book.tabs["Test Cases"][10, 2] = "A: Your card?\nU: 4321 0123 5678 1234."
        code, _, out = book.check()
        self.assertEqual(code, 0)
        self.assertIn("LOOK     Test Users: 'Used in' does not name a case that says this user's number: TU-12 (SDA-02)", out)
        for used in ("SDA-02, SDA-23", "SDA-01 to SDA-23", "all"):
            book.tabs["Test Users"][6, 10] = used
            self.assertNotIn("LOOK", book.check()[2], used)
        book.tabs["Test Users"].update({(6, 10): "SDA-23", (7, 1): "TU-13", (7, 9): "4321012356781234", (7, 10): "SDA-02"})
        self.assertNotIn("LOOK", book.check()[2])  # the same number stands at two users


class Tabs(unittest.TestCase):
    def setUp(self):
        self.book = Book()

    def assertFix(self, tab, reason, report=None):
        code, lines, _ = self.book.check(report)
        self.assertEqual(code, 1)
        self.assertTrue(lines[tab].startswith("FIX"), lines[tab])
        self.assertIn(reason, lines[tab])
        self.assertEqual([t for t, line in lines.items() if line.startswith("FIX")], [tab])

    def assertPasses(self, report=None):
        code, _, out = self.book.check(report)
        self.assertEqual(code, 0, out)

    def test_a_complete_book_passes(self):
        self.assertPasses()
        self.assertPasses({"ran": "2026-12-23T10:15:42Z"})

    def test_a_missing_tab_and_a_tab_with_its_old_name(self):
        requirements = self.book.tabs.pop("Requirements")
        self.assertFix("Requirements", "the tab is missing")
        self.book.tabs["Requirements (R1)"] = requirements
        self.assertFix("Requirements", "still has its old name 'Requirements (R1)'")

    def test_the_order_of_the_tabs(self):
        self.book.tabs = dict(reversed(list(self.book.tabs.items())))
        code, _, out = self.book.check()
        self.assertEqual(code, 1)
        self.assertIn("not in the standard order", out)

    def test_title_header_and_columns(self):
        tab = self.book.tabs["Test Users"]
        for cell, value, reason in (((1, 1), "", "no title in A1"), ((4, 1), "User", "no header row"), ((4, 5), "Mobile", "missing or moved: Phone")):
            with self.subTest(reason=reason), mock.patch.dict(tab, {cell: value}):
                self.assertFix("Test Users", reason)

    def test_the_number_of_dialogs_and_cases_in_the_title(self):
        for tab, title, reason in (("Sample Dialogs", "Sample Dialogs · Olive Bistro", "number of dialogs, now 2"),
                                   ("Test Cases", "Test Cases (2) · Olive Bistro", "number of cases, now 3"),
                                   ("Test Cases", "Test Cases · Olive Bistro (3)", "number of cases, now 3")):
            with self.subTest(title=title), mock.patch.dict(self.book.tabs[tab], {(1, 1): title}):
                self.assertFix(tab, reason)

    def test_every_dialog_has_a_case_but_not_every_case_a_dialog(self):
        cases = self.book.tabs["Test Cases"]
        del cases[10, 1]
        cases[1, 1] = "Test Cases (2) · Olive Bistro"
        self.assertFix("Test Cases", "sample dialogs without a test case: SDA-02")
        cases.update({(9, 6): "", (2, 6): ""})
        self.book.tabs["Implementation Plan"][9, 3] = "In progress"
        self.assertPasses()

    def test_the_look(self):
        other = {"textFormat": {"fontFamily": "Arial"}}
        for cell, look, reason in ((1, PLAIN, "not 20 pt bold"), (4, PLAIN, "not the standard colour"), (5, other, "other fonts than Manrope: Arial"),
                                   (5, DARK, "rows that look like a header: 5")):
            with self.subTest(reason=reason), mock.patch.dict(self.book.look, {("Agents", cell, 1): look}):
                self.assertFix("Agents", reason)

    def test_template_text_and_an_empty_tab(self):
        self.book.tabs["Agents"][6, 2] = "<name of the agent>"
        self.assertFix("Agents", "template text not replaced: B6")
        self.book.tabs["Agents"] = {k: v for k, v in self.book.tabs["Agents"].items() if k[0] < 5}
        self.assertFix("Agents", "EMPTY")

    def test_an_example_is_allowed_only_until_its_step_is_reached(self):
        self.book.tabs["Test Users"][6, 2] = "<name>"
        self.assertFix("Test Users", "template text")
        self.book.tabs["Implementation Plan"][6, 3] = "In progress"
        self.assertPasses()
        self.assertTrue(self.book.check()[1]["Test Users"].startswith("NOT YET"))

    def test_the_contract_tab(self):
        self.assertFix("Contract Design", "older than the installed contract", {"ran": "2026-12-24T08:00:00Z"})
        del self.book.tabs["Contract Design"][9, 1]
        self.assertFix("Contract Design", "sections without a row: 4 · Gates")

    def test_the_test_caller(self):
        self.book.tabs["Executive Summary"][6, 2] = "missing"
        self.assertFix("Executive Summary", "no automatic test caller")
        self.book.tabs["Implementation Log"][6, 4] = "No test caller: <reason>"  # the template, not an answer
        self.assertFix("Executive Summary", "no automatic test caller")
        self.book.tabs["Implementation Log"][6, 4] = "No test caller: the user tests alone"
        self.assertPasses()

    def test_the_version_is_the_one_of_the_harness(self):
        self.book.tabs["Implementation Plan"][2, 10] = "2.1"
        self.assertFix("Implementation Plan", "Harness version is '2.1', now " + book_check.current_version())

    def test_defects_are_due_after_the_first_fail(self):
        for r in range(4, 6):
            for c in range(1, 11):
                self.book.tabs["Defects"][r, c] = self.book.tabs["Defects"][r, c] if r == 4 else ""
        self.assertPasses()
        self.book.tabs["Test Cases"][9, 6] = "Fail\n%s\nNo greeting" % TAPE
        self.assertFix("Defects", "EMPTY")

    def test_a_demo_needs_only_its_own_tabs(self):
        self.book.tabs["Executive Summary"].update({(7, 1): "Agent type", (7, 2): "Demo agent", (6, 2): ""})
        for tab in ("Working Group", "Test Users", "Contract Design", "Scenario Blocks", "Defects"):
            self.book.tabs[tab] = {k: v for k, v in self.book.tabs[tab].items() if k[0] < 5}
        self.assertPasses()
        self.assertIn("not needed for a demo", self.book.check()[1]["Test Users"])
        self.book.tabs["Requirements"][5, 2] = "<requirement>"
        self.assertFix("Requirements", "template text")


class Files(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with mock.patch("sys.argv", ["book_check.py", *args]), contextlib.redirect_stdout(out):
            return book_check.main(), out.getvalue()

    def test_the_two_reads_and_the_check_from_files(self):
        book = Book()
        with tempfile.TemporaryDirectory() as folder:
            def save(name, data):
                pathlib.Path(folder, name).write_text(json.dumps(data), encoding="utf-8")
                return str(pathlib.Path(folder, name))
            answer = {"sheets": book.sheets()}
            code, out = self.run_main("ranges", save("titles.json", answer))
            reads = json.loads(out)
            self.assertEqual((code, set(reads)), (0, {"text", "look"}))
            self.assertIn("Implementation Log!A1:J", reads["text"]["ranges"])  # the log has no last row
            self.assertEqual(len(reads["text"]["ranges"]), len(book_check.TABS))
            half = [{**s, "data": [b for b in s["data"] if ("effectiveFormat" in b["rowData"][0]["values"][0]) == look]}
                    for look in (False, True) for s in answer["sheets"]]
            n = len(book_check.TABS)
            text, look = save("text.json", [{"type": "text", "text": json.dumps({"sheets": half[:n]})}]), save("look.json", {"content": {"sheets": half[n:]}})
            self.assertEqual(self.run_main("check", text, look)[0], 0)
            old = save("report.json", {"idn": "x", "value": json.dumps({"ran": "2026-12-24T08:00:00Z"})})
            code, out = self.run_main("check", text, look, "--report", old)
            self.assertEqual(code, 1)
            self.assertIn("older than the installed contract", out)

    def test_without_arguments_it_explains_itself(self):
        self.assertEqual(self.run_main()[0], 2)


if __name__ == "__main__":
    unittest.main()

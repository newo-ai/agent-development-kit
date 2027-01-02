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
from dialog_cells import call_link, runs_for

IDN = "C_NE_EXAMPLE"
BEFORE = "Line: any phone\nWait: 2 min after your last call\nYou are: Sam Lee (TU-01)\nGoal: move a booking"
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
        plan.update({(10, 1): "5.1a", (10, 2): "Attach your payment method", (10, 3): "In progress",
                     (10, 9): "Agent: https://portal.newo.ai/customer/%s/dashboard\nKnowledge Studio: https://app.knowledge.newo.ai/o/%s/settings/billing" % (IDN, IDN)})
        plan.update({(3, 1): "Overall progress", (3, 2): "60%", (3, 6): "Current step", (3, 7): "5.3  Test runs", (12, 1): "Stage 5", (12, 3): "In progress", (12, 4): "40%"})
        self.tabs["Executive Summary"].update({(8, 1): "Channels", (8, 2): "Phone", (9, 1): "Current stage and step", (9, 2): "5.3  Test runs", (10, 1): "Overall progress", (10, 2): "60%",
                                               (11, 1): "Open decisions (OPEN requirements)", (11, 2): "0", (12, 1): "Harness version", (12, 2): book_check.current_version()})
        self.runs = {}  # (tab, row, column): textFormatRuns
        self.formulas = {("Implementation Plan", 3, 2), ("Implementation Plan", 3, 7), ("Implementation Plan", 12, 3), ("Implementation Plan", 12, 4)}
        self.formulas |= {("Executive Summary", r, 2) for r in range(9, 13)}
        cases = self.tabs["Test Cases"]
        for c, column in enumerate(book_check.TABS["Test Cases"][1], 1):  # its header stands in row 8
            del cases[4, c], cases[5, c]
            cases.update({(8, c): column, (9, c): "x"})
        cases.update({(1, 1): "Test Cases (3) · Olive Bistro", (9, 1): "SDU-01", (10, 1): "SDA-02 (out)", (11, 1): "SDU-03"})  # SDU-03: a short question
        cases.update({(2, 7): IDN, (8, 7): "Run 1", (9, 7): "Success A\n" + TAPE})
        self.tabs["Executive Summary"].update({(14, 1): "Last test run: Success rate (A + B)", (14, 2): "100%", (14, 3): "Run 1",
                                               (15, 1): "Last test run: Fail rate", (15, 2): "0%", (15, 3): "Run 1"})
        cases.update({(r, 2): BEFORE for r in (9, 10, 11)})
        self.look["Test Cases", 8, 1] = DARK
        self.tabs["Implementation Log"][5, 1] = "2026-12-24 09:00"
        self.tabs["Implementation Log"][5, 4] = "Health check, before the first test: 0 RED; repaired: H9"
        contract = self.tabs["Contract Design"]
        contract[2, 1] = "Read back on 2026-12-24 from the contract installed on the agent at 2026-12-23 10:15 UTC"
        for r, prefix in enumerate(book_check.SECTIONS.values(), 6):
            contract[r, 1] = prefix + "01"

    def sheets(self):
        out = []
        for tab, cells in self.tabs.items():
            typed = lambda r, c, t: {"formulaValue": "=A1"} if (tab, r, c) in self.formulas else {"stringValue": t}
            block = [{"startRow": r - 1, "startColumn": c - 1, "rowData": [{"values": [{"formattedValue": t, "userEnteredValue": typed(r, c, t), "textFormatRuns": self.runs.get((tab, r, c), [])}]}]} for (r, c), t in cells.items()]
            block += [{"startRow": r - 1, "startColumn": c - 1, "rowData": [{"values": [{"effectiveFormat": f}]}]}
                      for (name, r, c), f in self.look.items() if name == tab]
            out.append({"properties": {"title": tab}, "data": block})
        return out

    def check(self, report="given"):
        """(exit code, {tab: its line})"""
        report = {"ran": "2026-12-23T10:15:42Z"} if report == "given" else report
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
        book.tabs["Test Cases"][10, 3] = said = "A: Your card?\nU: 4321 0123 5678 1234."
        book.runs["Test Cases", 10, 3] = runs_for(said)  # (out): the agent calls, so the case needs no link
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

    def assertFix(self, tab, reason, report="given"):
        code, lines, _ = self.book.check(report)
        self.assertEqual(code, 1)
        self.assertTrue(lines[tab].startswith("FIX"), lines[tab])
        self.assertIn(reason, lines[tab])
        self.assertEqual([t for t, line in lines.items() if line.startswith("FIX")], [tab])

    def assertPasses(self, report="given"):
        code, _, out = self.book.check(report)
        self.assertEqual(code, 0, out)

    def test_a_complete_book_passes(self):
        self.assertPasses()
        self.assertPasses({"ran": "2026-12-23T10:15:42Z"})

    def test_with_an_agent_the_install_report_is_needed(self):
        self.assertFix("Contract Design", "run the check again with --report", None)
        self.assertFix("Contract Design", "valid install time", {})
        self.assertFix("Contract Design", "valid install time", {"ran": "2026-12-23"})
        self.assertFix("Contract Design", "older than the installed contract", {"ran": "2026-12-24T08:00:42Z"})

    def test_a_fill_in_the_cells_of_a_case(self):
        green = dict(PLAIN, backgroundColorStyle={"rgbColor": {"red": 0.2, "green": 0.8, "blue": 0.3}})
        self.book.look["Test Cases", 9, 7] = green  # a result has its colour
        self.book.look["Test Cases", 9, 3] = PLAIN
        self.assertPasses()
        self.book.look["Test Cases", 10, 3] = green
        self.assertFix("Test Cases", "a fill of their own: C10;")

    def test_the_summary_names_the_newest_run(self):
        summary, cases = self.book.tabs["Executive Summary"], self.book.tabs["Test Cases"]
        cases.update({(8, 7): "Run 1", (8, 8): "Run 12 · text", (2, 8): IDN})
        summary.update({(14, 1): "Last test run: Success rate (A + B)", (14, 2): "N/A"})
        self.assertFix("Executive Summary", "the last test run has no rates")
        summary.update({(14, 2): "100%", (14, 3): "Run 1, 24.12.2026"})
        self.assertPasses()
        cases[9, 8] = "Success A\n" + TAPE
        self.assertFix("Executive Summary", "not the newest one of Test Cases ('Run 12 · text')")
        summary[14, 3] = "run 12, 24.12.2026, https://docs.google.com/x"
        self.assertFix("Executive Summary", "name it in column C of both rate rows")
        summary[15, 3] = "Run 12, 24.12.2026"
        summary[14, 2] = "80%"
        self.assertFix("Executive Summary", "success rate for 'Run 12 · text' should be 100%")
        summary[14, 2] = "100%"
        self.assertPasses()

    def test_most_cases_need_a_dialog(self):
        self.assertNotIn("have no sample dialog", self.book.check()[2])
        self.book.tabs["Test Cases"].update({(1, 1): "Test Cases (4) · Olive Bistro", (12, 1): "SDU-04", (12, 2): BEFORE})
        self.assertIn("LOOK     Test Cases: 2 of 4 cases have no sample dialog: SDU-03, SDU-04", self.book.check()[2])

    def test_callers_who_name_a_day_need_the_rough_ones(self):
        dialogs = self.book.tabs["Sample Dialogs"]
        dialogs.update({(6, 4): "Agent", (6, 5): "We are open tomorrow."})
        self.assertPasses()  # the agent names the day, no caller does
        dialogs.update({(8, 4): "Caller", (8, 5): "¿El viernes? (On Friday?)"})
        self.assertFix("Sample Dialogs", "G-13 (a weekend evening), G-19 (a time when the business is closed), G-20")
        dialogs[9, 1] = "Synthetic - template G-13, covers R-08"
        dialogs[10, 1] = "Inspired by transcript 4 - template G-20"
        self.assertFix("Sample Dialogs", "rough one: G-19 (")
        self.book.tabs["Implementation Log"][6, 4] = "No rough day G-19: <reason>"
        self.assertFix("Sample Dialogs", "rough one: G-19 (")
        self.book.tabs["Implementation Log"][6, 4] = "No rough day G-19: open day and night"
        self.assertPasses()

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
        cases.update({(9, 7): "", (2, 7): ""})
        self.book.tabs["Implementation Plan"][9, 3] = "In progress"
        self.assertPasses()

    def test_a_chat_dialog_needs_its_own_case(self):
        dialogs, cases = self.book.tabs["Sample Dialogs"], self.book.tabs["Test Cases"]
        dialogs.update({(1, 1): "Sample Dialogs (3) · Olive Bistro", (8, 1): "SDU-01 (T) · website chat"})
        self.assertFix("Test Cases", "sample dialogs without a test case: SDU-01(T)")
        cases[11, 1] = "SDU-01(t)"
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

    def test_an_install_without_a_log_row(self):
        installed = {"ran": "2026-12-24T09:30:00Z"}
        self.book.tabs["Contract Design"][2, 1] = "Read back on 2026-12-24 from the contract installed on the agent at 2026-12-24 09:30 UTC"
        self.assertFix("Implementation Log", "no row since the last install (installed 2026-12-24 09:30 UTC, last row 2026-12-24 09:00)", installed)
        self.book.tabs["Implementation Log"][6, 1] = "2026-12-24 09:41"
        self.assertPasses(installed)

    def test_an_agent_that_the_plan_does_not_name_does_not_hide_an_empty_contract_tab(self):
        self.book.tabs["Implementation Plan"][2, 7] = "<C_NE_...>"
        self.book.tabs["Agents"].update({(5, 1): IDN, (5, 2): "Harbor Grill", (5, 4): "SOURCE"})
        self.assertPasses()
        self.book.tabs["Agents"][5, 4] = "STAGE"
        self.assertFix("Implementation Plan", "row 2 does not name the agent " + IDN)
        self.book.tabs["Contract Design"] = {k: v for k, v in self.book.tabs["Contract Design"].items() if k[0] < 5}
        self.assertIn("FIX", self.book.check()[1]["Contract Design"])

    def test_the_agents_tab_knows_only_the_official_roles(self):
        self.book.tabs["Agents"].update({(5, 1): IDN, (5, 2): "Harbor Grill [STAGE]", (5, 4): "Tested agent"})
        self.assertFix("Agents", "row 5: 'Tested agent' is no official role")
        self.book.tabs["Agents"][5, 4] = "STAGE"
        self.assertPasses()
        self.book.tabs["Agents"][5, 2] = "Harbor Grill [test]"
        self.assertIn("rename it to 'Harbor Grill [STAGE]'", self.book.check()[2] if len(self.book.check()) > 2 else str(self.book.check()))

    def test_a_contract_tab_that_was_not_read_from_the_agent(self):
        for line in ("Derived from the sample dialogs, the read-back is still to come", "Read back from the contract installed on the agent"):
            self.book.tabs["Contract Design"][2, 1] = line
            self.assertFix("Contract Design", "not read from the installed contract", {"ran": "2026-12-23T10:15:42Z"})
            self.assertNotIn("older than", self.book.check({"ran": "2026-12-23T10:15:42Z"})[2])
        self.book.tabs["Implementation Plan"][2, 7] = "<C_NE_...>"  # no agent yet: nothing to read back
        self.assertPasses()

    def test_a_value_typed_over_a_formula(self):
        for tab, cell, name in (("Implementation Plan", (12, 3), "C12"), ("Implementation Plan", (3, 2), "B3"), ("Implementation Plan", (3, 7), "G3"),
                                ("Executive Summary", (9, 2), "B9"), ("Executive Summary", (12, 2), "B12")):
            with self.subTest(cell=name), mock.patch.object(self.book, "formulas", self.book.formulas - {(tab, *cell)}):
                self.assertFix(tab, "a value typed over a formula: %s; copy the formula from the same cell of the template" % name)
                self.assertNotIn("no formula in the whole book", self.book.check()[2])
        self.book.formulas = {f for f in self.book.formulas if f[0] == "Executive Summary"}
        self.assertFix("Implementation Plan", "a value typed over a formula: B3, G3, C12, D12;")
        self.book.formulas = set()
        self.assertIn("no formula in the whole book", self.book.check()[1]["Executive Summary"])

    def test_a_missing_label_needs_no_formula(self):
        self.book.tabs["Executive Summary"][11, 1] = "Decisions"
        self.book.formulas -= {("Executive Summary", 11, 2)}
        self.assertPasses()

    def test_the_rows_of_the_old_caller_agent_go(self):
        self.book.tabs["Executive Summary"].update({(6, 1): "Assessor status", (6, 2): "none"})
        self.assertFix("Executive Summary", "the separate caller agent, which is not used any more: Assessor status")

    def test_the_version_is_the_one_of_the_harness(self):
        self.book.tabs["Implementation Plan"][2, 10] = "2.1"
        self.assertFix("Implementation Plan", "Harness version is '2.1', now " + book_check.current_version())

    def test_defects_are_due_after_the_first_fail(self):
        for r in range(4, 6):
            for c in range(1, 11):
                self.book.tabs["Defects"][r, c] = self.book.tabs["Defects"][r, c] if r == 4 else ""
        self.assertPasses()
        self.book.tabs["Test Cases"][9, 7] = "Fail\n%s\nNo greeting" % TAPE
        self.book.tabs["Executive Summary"].update({(14, 2): "0%", (15, 2): "100%"})
        self.assertFix("Defects", "EMPTY")

    def test_a_step_that_is_done_before_the_step_it_needs(self):
        plan = self.book.tabs["Implementation Plan"]
        plan[7, 3] = "Not started"
        code, lines, _ = self.book.check()
        self.assertEqual(code, 1)
        self.assertIn("the plan contradicts itself: 4.2 is Done while 4.1 is Not started; set the true status", lines["Implementation Plan"])
        for status in ("Not needed", "In progress"):
            plan[7, 3] = status
            self.assertPasses()
        self.book.tabs["Implementation Log"][6, 4] = "Health check, before the launch: 0 RED"
        plan.update({(13, 1): "6.2", (13, 3): "Not started", (14, 1): "6.4", (14, 3): "In progress"})
        self.assertPasses()
        plan[14, 3] = "Done"
        self.assertFix("Implementation Plan", "6.4 is Done while 6.2 is Not started")

    def test_an_agent_that_exists_before_its_step(self):
        self.book.tabs["Implementation Plan"].update({(13, 1): "5.1", (13, 3): "Not started"})
        self.assertFix("Implementation Plan", "the agent exists (its IDN is in row 2) while 5.1 is Not started")
        self.book.tabs["Implementation Plan"][2, 7] = "<C_NE_...>"
        self.assertPasses()

    def test_the_row_for_the_payment_methods(self):
        plan = self.book.tabs["Implementation Plan"]
        links = plan[10, 9]
        plan[10, 9] = links.split("\n")[0]
        self.assertFix("Implementation Plan", "row 5.1a has no link to Knowledge Studio in 'Materials and links'")
        plan[10, 3] = "Not needed"  # somebody else pays for the account
        self.assertPasses()
        plan.update({(10, 3): "Not started", (10, 9): links})
        self.assertFix("Implementation Plan", "the agent exists while 5.1a is Not started")
        plan[10, 1] = "x"
        self.assertFix("Implementation Plan", "no row 5.1a 'Attach your payment method' below 5.1")
        plan[2, 7] = "<C_NE_...>"
        self.assertPasses()

    def test_user_lines_that_lost_their_colour(self):
        self.book.tabs["Test Cases"][9, 1] = "SDU-01 (T)"  # a chat case has no call link
        self.book.tabs["Sample Dialogs"][5, 1] = "SDU-01 (T) · HAPPY PATH · books a table"
        said = "A: Hello.\nU: A table for two, please."
        self.book.tabs["Test Cases"][9, 3] = said
        self.assertFix("Test Cases", "user lines that are not bold blue: C9; tools/dialog_cells.py fix")
        self.book.runs["Test Cases", 9, 3] = runs_for(said)
        self.assertPasses()
        self.book.tabs["Test Cases"][9, 3] = "A: Hello there, Olive Bistro.\nU: A table for two, please."  # changed without the colour
        self.assertFix("Test Cases", "not bold blue: C9")

    def test_a_sentence_instead_of_the_content_is_an_empty_tab(self):
        blocks = self.book.tabs["Scenario Blocks"]
        for place in [p for p in blocks if p[0] == 5]:
            del blocks[place]
        blocks[5, 5] = "Filled after the first voice call."
        self.assertFix("Scenario Blocks", "EMPTY")

    def test_the_test_runs_are_done_only_when_every_case_ran(self):
        self.book.tabs["Implementation Plan"].update({(13, 1): "5.3", (13, 3): "Done"})
        self.assertFix("Implementation Plan", "5.3 is Done while nobody ran SDA-02, SDU-03")
        self.book.tabs["Test Cases"].update({(10, 7): "NOT RUN\nThe test caller cannot press keys on the phone's tone keypad.", (11, 7): "Success A\n" + TAPE})
        self.assertPasses()

    def grades(self, *cells):
        """One case with its results for each argument: {column: text}"""
        cases = self.book.tabs["Test Cases"]
        cases[1, 1] = "Test Cases (%d) · Olive Bistro" % len(cells)
        column = max(c for runs in cells for c in runs)
        run = "Run %d" % (column - 6)
        cases[8, column] = run
        grades = [runs.get(column) for runs in cells if runs.get(column) in ("Success A", "Success B", "Fail")]
        if grades:
            fails = grades.count("Fail")
            rates = [(200 * count + len(grades)) // (2 * len(grades)) for count in (len(grades) - fails, fails)]
            self.book.tabs["Executive Summary"].update({(14, 2): "%d%%" % rates[0], (14, 3): run,
                                                       (15, 2): "%d%%" % rates[1], (15, 3): run})
        for r, runs in enumerate(cells, 9):
            cases.update({(r, 1): {9: "SDU-01", 10: "SDA-02 (out)"}.get(r, "SDU-%02d" % (r - 8)), (2, 7): IDN, (2, 8): IDN, (r, 2): BEFORE})
            for c in (7, 8):
                cases[r, c] = "%s\n%s\nwhy" % (runs[c], TAPE) if c in runs else ""

    def test_the_analysis_is_done_only_at_95_percent(self):
        self.book.tabs["Implementation Plan"].update({(13, 1): "5.4", (13, 3): "Done"})
        self.grades(*[{7: "Fail"}] + [{7: "Success B"}] * 18)
        self.assertFix("Implementation Plan", "5.4 is Done while the last grade is Fail in 1 of 19 cases (SDU-01), more than 5%")
        self.grades(*[{7: "Fail"}] + [{7: "Success B"}] * 19)
        self.assertPasses()
        self.assertIn("the last grade is Fail in SDU-01\n", self.book.check()[2])

    def test_a_case_split_by_channel_counts_for_each_channel(self):
        cases = self.book.tabs["Test Cases"]
        self.book.tabs["Implementation Plan"].update({(13, 1): "5.4", (13, 3): "Done"})
        for ids in (("SDA-02(p)", "SDA-02(w)"), ("SDA-02", "SDA-02")):  # split, and one ID written twice
            for first, second in (("Fail", "Success B"), ("Success B", "Fail")):
                self.grades({7: "Success B"}, {7: first}, {7: second})
                cases.update({(10, 1): ids[0], (11, 1): ids[1]})
                self.assertFix("Implementation Plan", "5.4 is Done while the last grade is Fail in 1 of 3 cases")

    def test_the_analysis_is_not_done_without_a_grade_in_every_case(self):
        self.book.tabs["Implementation Plan"].update({(13, 1): "5.4", (13, 3): "Done"})
        self.grades({7: "RETEST"}, {7: "RETEST"}, {7: "Success B"})
        self.assertFix("Implementation Plan", "5.4 is Done while 2 of 3 cases have no grade (SDU-01, SDA-02)")
        self.grades({7: "Success B"}, {7: "NOT RUN"}, {7: "Success B"})
        self.assertFix("Implementation Plan", "5.4 is Done while 1 of 3 cases has no grade (SDA-02)")
        self.grades({7: "Success B"}, {}, {7: "Success B"})
        self.assertFix("Implementation Plan", "5.4 is Done while 1 of 3 cases has no grade (SDA-02)")

    def test_what_to_do_before_the_call(self):
        cases = self.book.tabs["Test Cases"]
        cases[10, 2] = "Line: any phone\nWait:\nYou are: Sam Lee (TU-01)\nGoal: move a booking"
        cases[11, 2] = ""
        self.assertFix("Test Cases", '"Before you call" is not complete: B10 (Wait), B11 (Line, Wait, You are, Goal)')
        self.book.tabs["Executive Summary"].update({(7, 1): "Agent type", (7, 2): "Demo agent"})
        self.assertPasses()  # nobody else calls a demo by a script

    def test_a_case_with_a_text_says_warm_or_cold(self):
        cases = self.book.tabs["Test Cases"]
        text = "Line: mobile phone that can receive texts\nWait: 2 min after your last call\nYou are: Sam Lee (TU-01)\nGoal: get the link"
        cases[9, 2] = text
        cases[10, 2] = text + "\nFirst: the agent had a call in the last 2 hours; if not, make one short call and wait 3 min"
        cases[11, 2] = text.replace("2 min after your last call", "no call to this agent from anybody for 2 hours")
        self.assertPasses()
        self.assertIn("warm or cold line is not said: B9 (", self.book.check()[2])

    def test_the_call_link_fits_its_case_and_its_agent(self):
        cases, dialog = self.book.tabs["Test Cases"], "A: Hello.\nU: Hi."
        role = {"name": "Maya Carter", "org": "Olive Bistro", "situation": "You are a guest.", "goal": "Book a table"}
        def linked(row, case, agent=IDN):
            cases[row, 3] = "CLICK HERE TO CALL\n\n" + dialog
            self.book.runs["Test Cases", row, 3] = runs_for(cases[row, 3], call_link(agent, case, "16505550101", dialog, role))
        linked(9, "SDU-01")
        linked(10, "SDA-02")
        self.assertPasses()
        cases[11, 3] = dialog
        self.book.runs["Test Cases", 11, 3] = runs_for(dialog)
        self.assertFix("Test Cases", 'C11 (no "CLICK HERE TO CALL", other cases have it)')
        linked(11, "SDU-01", "C_NE_OTHER")
        self.assertFix("Test Cases", "C11 (the link is for case SDU-01; the link calls an agent that row 2 does not name)")

    def test_a_link_to_an_agent_that_does_not_exist_and_a_missing_pass(self):
        cases, dialog, key = self.book.tabs["Test Cases"], "A: Hello.\nU: Hi.", "tcp_" + "k" * 43
        role = {"title": "Book a table", "name": "Maya Carter", "org": "Olive Bistro", "situation": "You are a guest.", "goal": "Book a table"}
        for row, case in ((9, "SDU-01"), (10, "SDA-02"), (11, "SDU-03(p)")):
            cases[row, 1], cases[row, 3] = case, "CLICK HERE TO CALL\n\n" + dialog
            self.book.runs["Test Cases", row, 3] = runs_for(cases[row, 3], call_link(IDN, case, "16505550101", dialog, {**role, "pass": key}))
        self.assertPasses()
        good = self.book.runs["Test Cases", 11, 3]
        self.book.runs["Test Cases", 11, 3] = runs_for(cases[11, 3], call_link(IDN, "SDU-03(p)", "16505550101", dialog, role))
        self.assertFix("Test Cases", "C11 (no pass, other cases have one)")
        self.book.runs["Test Cases", 10, 3] = runs_for(cases[10, 3], call_link(IDN, "SDA-02", "16505550101", dialog, role))
        self.assertFix("Test Cases", "C9 (a pass, the other cases have none)")
        self.book.runs["Test Cases", 10, 3] = runs_for(cases[10, 3], call_link(IDN, "SDA-02", "16505550101", dialog, {**role, "pass": key}))
        self.book.runs["Test Cases", 11, 3] = runs_for(cases[11, 3], good[0]["format"]["link"]["uri"].replace(IDN, "C_NE_XXXXXXXX"))
        self.assertFix("Test Cases", "C11 (the link calls an agent that does not exist (a placeholder): write the links after the agent is created)")
        self.assertNotIn(key, self.book.check()[2])

    def test_a_book_without_one_call_link(self):
        cases, dialog = self.book.tabs["Test Cases"], "A: Hello.\nU: Hi."
        cases[9, 3] = dialog
        self.book.runs["Test Cases", 9, 3] = runs_for(dialog)
        self.assertFix("Test Cases", 'no case has the line "CLICK HERE TO CALL" (1 cases)')
        for text in ("No web calls: <reason>", "No web calls: the agent only answers chats."):  # a line in the log is no proof
            self.book.tabs["Implementation Log"][6, 3] = text
            self.assertFix("Test Cases", 'no case has the line "CLICK HERE TO CALL"')
        cases[9, 1], self.book.tabs["Sample Dialogs"][5, 1] = "SDU-01 (T)", "SDU-01 (T) · HAPPY PATH · books a table"
        self.assertPasses()

    def test_chat_dialogs_do_not_need_call_links(self):
        cases, dialog = self.book.tabs["Test Cases"], "A: Hello.\nU: Hi."
        cases.update({(9, 1): "SDU-01", (9, 3): "CLICK HERE TO CALL\n\n" + dialog,
                      (11, 1): "SDU-03 (t)", (11, 3): dialog})
        role = {"name": "Maya Carter", "org": "Olive Bistro", "situation": "You are a guest.", "goal": "Book a table"}
        self.book.runs["Test Cases", 9, 3] = runs_for(cases[9, 3], call_link(IDN, "SDU-01", "16505550101", dialog, role))
        self.book.runs["Test Cases", 11, 3] = runs_for(dialog)
        self.assertPasses()
        del cases[9, 3]
        self.assertPasses()
        cases[11, 3] = "CLICK HERE TO CALL\n\n" + dialog
        self.assertFix("Test Cases", "C11 (website chat case has a call link)")

    def test_a_new_row_of_the_log_that_is_not_in_english_is_named(self):
        log = self.book.tabs["Implementation Log"]
        log.update({(20, 1): "2026-12-29 10:00", (20, 4): "Да, запускай", (21, 1): "2026-12-31 10:00", (21, 4): "Approved: «Да, запускай» (Yes, start)"})
        self.assertPasses()
        self.assertNotIn("not in English", self.book.check()[2])
        log.update({(22, 1): "2026-12-31 10:05", (22, 4): "Да, запускай"})
        self.assertPasses()
        self.assertIn("not in English: A22", self.book.check()[2])

    def test_the_health_checks_stand_in_the_log(self):
        log, plan = self.book.tabs["Implementation Log"], self.book.tabs["Implementation Plan"]
        first, launch = "no line 'Health check, before the first test: 0 RED'", "no line 'Health check, before the launch: 0 RED'"
        for text in ("x", "Health check, <moment>: <n> RED", "No health check, before the first test: <reason>", "No health check: no Python",
                     "Health check, before the first test: 3 RED", "No health check, before the first test: Python cannot run here"):
            log[5, 4] = text
            self.assertFix("Implementation Log", first)
        for text in ("Health check, after a change: 0 RED", "Health check, full: 0 RED",
                     "Health check, before the first test: 0 RED; proven wrong: H14 (the owner wants it so)"):
            log[5, 4] = text
            self.assertPasses()
        log[5, 4] = "x"
        self.book.tabs["Test Cases"][9, 7] = ""  # nobody has tested yet
        self.assertPasses()
        plan.update({(13, 1): "6.3", (13, 3): "In progress"})
        log[5, 4] = "Health check, before the first test: 0 RED"
        for text in ("x", "Health check, before the launch: 9 RED", "Health check, after the launch: 0 RED", "Health check, after a change: 0 RED",
                     "No health check, before the launch: Python cannot run here"):
            log[6, 4] = text
            self.assertFix("Implementation Log", launch)
        for text in ("Health check, before the launch: 0 RED", "Health check, full: 0 RED; left by the user: H16"):
            log[6, 4] = text
            self.assertPasses()

    def test_the_last_health_check_of_the_log_counts(self):
        log, plan = self.book.tabs["Implementation Log"], self.book.tabs["Implementation Plan"]
        plan.update({(13, 1): "6.3", (13, 3): "In progress"})
        log[6, 4], log[7, 4] = "Health check, before the launch: 2 RED", "Health check, before the launch: 0 RED; repaired: H9, H14"
        self.assertPasses()
        log[8, 4] = "Health check, after a change: 1 RED"
        self.assertFix("Implementation Log", "1 RED open in the last health check")
        log[9, 4] = "Health check, after a change: 0 RED; repaired: H13"
        self.assertPasses()

    def test_the_call_link_takes_the_whole_case_id(self):
        cases, dialog = self.book.tabs["Test Cases"], "A: Hello.\nU: Hi."
        role = {"name": "Maya Carter", "org": "Olive Bistro", "situation": "You are a guest.", "goal": "Book a table"}
        for row, case, linked in ((9, "SDU-01", "SDU-01"), (10, "SDA-02 (out)", "SDA-02(out)"), (11, "SDU-03(p)", "SDU-03(p)")):
            cases[row, 1], cases[row, 3] = case, "CLICK HERE TO CALL\n\n" + dialog
            self.book.runs["Test Cases", row, 3] = runs_for(cases[row, 3], call_link(IDN, linked, "16505550101", dialog, role))
        self.assertPasses()
        cases[11, 1] = "SDU-03(w)"
        self.assertFix("Test Cases", "C11 (the link is for case SDU-03(p))")

    def test_a_book_without_the_column_gets_it(self):
        cases = self.book.tabs["Test Cases"]
        self.book.tabs["Test Cases"] = {(r, c - (c > 2)): t for (r, c), t in cases.items() if not (c == 2 and r > 7)}
        self.assertFix("Test Cases", "columns missing or moved: Before you call")
        self.assertNotIn("not complete", self.book.check()[2])
        self.assertNotIn("standard form", self.book.check()[2])  # Requirement IDs are no results, Run 1 is

    def test_an_open_fail_is_a_look(self):
        said = "LOOK     Test Cases: the last grade is Fail in %s: below 80%% do not ask the user to test by phone yet"
        self.assertNotIn("the last grade is Fail", self.book.check()[2])
        self.grades({7: "Success B", 8: "Fail"}, {7: "Fail"}, {7: "Fail", 8: "Success B"})  # a later run wins; without one the older grade stands
        self.assertPasses()
        self.assertIn(said % "SDU-01, SDA-02", self.book.check()[2])
        self.assertNotIn("LOOK does not count", self.book.check()[2])  # that note is about the lines of the callers
        fail, good = "Fail\n%s\nwhy" % TAPE, "Success B\n%s\nwhy" % TAPE
        cases = self.book.tabs["Test Cases"]
        cases.update({(9, 8): "RETEST: the caller spoke over the agent\n\n" + fail, (10, 8): good + "\n\n" + fail})
        self.book.tabs["Executive Summary"].update({(14, 2): "100%", (15, 2): "0%"})
        self.assertPasses()
        self.assertIn(said % "SDU-01", self.book.check()[2])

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
            self.assertIn("--report", self.run_main("check", text, look)[1])
            now = save("now.json", {"idn": "x", "value": json.dumps({"ran": "2026-12-23T10:15:42Z"})})
            self.assertEqual(self.run_main("check", text, look, "--report", now)[0], 0)
            old = save("report.json", {"idn": "x", "value": json.dumps({"ran": "2026-12-24T08:00:00Z"})})
            code, out = self.run_main("check", text, look, "--report", old)
            self.assertEqual(code, 1)
            self.assertIn("older than the installed contract", out)

    def test_without_arguments_it_explains_itself(self):
        self.assertEqual(self.run_main()[0], 2)


if __name__ == "__main__":
    unittest.main()

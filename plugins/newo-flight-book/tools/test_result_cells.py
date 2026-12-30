"""python3 -m unittest test_result_cells   (in the folder tools)"""
import contextlib
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

import book_check
import result_cells as tool

IDN = "C_NE_EXAMPLE"
CALL = ["%s-0000-4000-8000-000000000000" % (str(n) * 8) for n in range(1, 7)]  # session IDs
TAPE = ["%s-0000-4000-8000-00000000000f" % (str(n) * 8) for n in range(1, 7)]  # recording IDs
SCRIPT = pathlib.Path(tool.__file__).resolve()


def link(n, idn=IDN):
    return "https://portal.newo.ai/customer/%s/recording/%s" % (idn, TAPE[n])


class Sheet(unittest.TestCase):
    """A Test Cases tab in memory; `write` does with a request what Google Sheets does with it."""

    def setUp(self):
        self.cells = {(1, 5): {"formattedValue": IDN}, (7, 5): {"formattedValue": "Run 1"}}
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "read.json")

    def answer(self):
        rows = [{"values": [self.cells.get((r, c), {}) for c in range(5, 30)]} for r in range(20)]
        return {"sheets": [{"properties": {"title": "Test Cases", "sheetId": 7}, "data": [{"startColumn": 5, "rowData": rows}]}]}

    def run_tool(self, *args, answer=None):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.answer() if answer is None else answer, file)
        done = subprocess.run([sys.executable, str(SCRIPT), args[0], self.path, *args[1:]], capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertNotIn("Traceback", done.stderr)
        return done

    def write(self, requests):
        for request in requests:
            change = request["updateCells"]
            value, start = change["rows"][0]["values"][0], change["start"]
            self.assertEqual(start["sheetId"], 7)
            cell = self.cells.setdefault((start["rowIndex"], start["columnIndex"]), {})
            for field in change["fields"].split(","):
                if field == "userEnteredValue":
                    cell["formattedValue"] = value[field]["stringValue"]
                else:
                    cell[field] = value[field]

    def add(self, grade, n=None, *more, cell="F12"):
        call = [] if n is None else ["--session", CALL[n], "--recording", TAPE[n]]
        done = self.run_tool("add", cell, "--grade", grade, *call, *more)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.write(json.loads(done.stdout))
        return done

    def plain(self, text, note="", place=(11, 5)):
        """Written by hand, as a plain value: no live link."""
        self.cells[place] = {"formattedValue": text, "note": note}

    def text(self, place=(11, 5)):
        return self.cells[place]["formattedValue"]

    def assertRight(self):
        done = self.run_tool("check")
        self.assertEqual(done.returncode, 0, done.stdout)

    def assertWrong(self, words, *flags):
        done = self.run_tool("check", *flags)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(words, done.stdout + done.stderr)


class Add(Sheet):
    def test_a_result_has_the_layout_and_passes_its_own_check(self):
        self.add("Fail", 0, "--comment", "D-07: the agent said 🙂 no table is free; two are.")
        self.assertEqual(self.text(), "Fail\n%s\nD-07: the agent said 🙂 no table is free; two are." % link(0))
        self.assertRight()

    def test_the_newest_result_stands_on_top_and_every_link_stays_live(self):
        self.add("Fail", 0, "--comment", "D-07: 🙂 wrong price")
        self.add("Success B", 1, "--comment", "asked twice")
        self.add("Success A", 2)
        self.assertEqual([lines[0] for lines in tool.results(self.text())], ["Success A", "Success B", "Fail"])
        self.assertEqual(self.cells[11, 5]["note"].split("\n"), [
            "Success A · session " + CALL[2], "Success B · session " + CALL[1], "Fail · session " + CALL[0]])
        self.assertRight()

    def test_the_recording_is_taken_from_the_address_of_the_event(self):
        done = self.run_tool("add", "F12", "--grade", "Success A", "--session", CALL[0],
                             "--recording", "https://app.newo.ai/api/v1/recordings/newo-voice/%s" % TAPE[0])
        self.write(json.loads(done.stdout))
        self.assertEqual(self.text(), "Success A\n" + link(0))

    def test_a_chat_has_no_recording(self):
        self.write(json.loads(self.run_tool("add", "F12", "--grade", "Success A", "--session", CALL[0], "--recording", "none").stdout))
        self.assertEqual(self.text(), "Success A\nNo recording · " + CALL[0])
        self.assertRight()

    def test_wrong_input_is_refused(self):
        good = {"--grade": "Fail", "--session": CALL[0], "--recording": TAPE[0], "--comment": "why"}
        for change, words in (({"--recording": CALL[0]}, "This is the session ID"), ({"--session": "2b0c"}, "full session ID"),
                              ({"--recording": "tape"}, "recordingUrl"), ({"--comment": " "}, "no explanation"),
                              ({"--grade": "Success A"}, "Success A has text"), ({"--grade": "Good"}, "invalid choice")):
            done = self.run_tool("add", "F12", *[x for pair in {**good, **change}.items() for x in pair])
            self.assertNotEqual(done.returncode, 0, change)
            self.assertIn(words, done.stderr)
            self.assertEqual(done.stdout, "")
        for cell in ("E12", "F8", "12", "f12"):
            self.assertNotEqual(self.run_tool("add", cell, *[x for pair in good.items() for x in pair]).returncode, 0, cell)

    def test_a_column_without_the_agent_is_refused(self):
        done = self.run_tool("add", "G12", "--grade", "Success A", "--session", CALL[0], "--recording", TAPE[0])
        self.assertIn("write the run header first", done.stderr)

    def test_a_cell_that_was_not_read_is_refused(self):
        for cell in ("F900", "ZZ12"):  # what stands there would be overwritten
            done = self.run_tool("add", cell, "--grade", "Success A", "--session", CALL[0], "--recording", "none")
            self.assertIn("was not read", done.stderr, cell)

    def test_the_runs_start_behind_the_requirements(self):
        good = ("--grade", "Success A", "--session", CALL[0], "--recording", TAPE[0])
        self.cells = {(1, 6): {"formattedValue": IDN}, (7, 5): {"formattedValue": "Requirement IDs"}, (7, 6): {"formattedValue": "Run 1"},
                      (11, 5): {"formattedValue": "R-01"}}
        refused = self.run_tool("add", "F12", *good)
        self.assertIn("from column G on", refused.stderr)
        self.assertEqual(self.run_tool("add", "G12", *good).returncode, 0)
        self.assertIn("No results in this file", self.run_tool("check").stdout)  # R-01 is no result

    def test_columns_after_z(self):
        self.cells[1, 26] = {"formattedValue": IDN}
        self.add("Success A", 0, cell="AA12")
        self.assertEqual(self.text((11, 26)), "Success A\n" + link(0))

    def test_the_same_call_is_not_added_twice(self):
        self.add("Fail", 0, "--comment", "why")
        done = self.run_tool("add", "F12", "--grade", "Fail", "--session", CALL[0], "--recording", TAPE[0], "--comment", "why")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("already in this cell", done.stderr)

    def test_the_user_accepts_a_fail(self):
        self.add("Fail", 0, "--comment", "why", "--detail", "v26")
        self.add("Fail", 1, "--comment", "newer")
        self.add("Success B", 0, "--comment", "accepted by the user", "--regrade")
        self.assertEqual(self.text(), "Fail\n%s\nnewer\n\nSuccess B\n%s\nChanged from Fail: accepted by the user" % (link(1), link(0)))
        self.assertEqual(self.cells[11, 5]["note"], "Fail · session %s\nSuccess B · session %s · v26 · was Fail why" % (CALL[1], CALL[0]))
        self.assertRight()

    def test_a_changed_grade_takes_the_place_of_the_first_one(self):
        self.add("Success B", 0, "--comment", "asked twice")
        self.add("Success A", 0, "--comment", "the caller had not answered", "--regrade")
        self.assertEqual(self.text(), "Success A\n%s\nChanged from Success B: the caller had not answered" % link(0))
        self.assertRight()
        self.add("RETEST", 0, "--comment", "the caller spoke over the agent", "--regrade")
        self.assertEqual(self.text(), "RETEST: Changed from Success A: the caller spoke over the agent\n" + link(0))
        self.assertRight()

    def test_a_change_needs_its_reason_and_its_call(self):
        self.add("Fail", 0, "--comment", "why")
        change = ("add", "F12", "--grade", "Success A", "--regrade", "--session")
        self.assertIn("needs the reason", self.run_tool(*change, CALL[0], "--recording", TAPE[0]).stderr)
        self.assertIn("not in this cell", self.run_tool(*change, CALL[1], "--recording", TAPE[1], "--comment", "why").stderr)

    def test_details_go_into_the_note_and_not_into_the_cell(self):
        self.add("Success A", 0, "--detail", "v26 · phone · assessor " + CALL[5])
        self.assertEqual(self.text(), "Success A\n" + link(0))
        self.assertEqual(self.cells[11, 5]["note"], "Success A · session %s · v26 · phone · assessor %s" % (CALL[0], CALL[5]))
        self.assertRight()


class States(Sheet):
    def test_a_state_above_a_result_keeps_the_links_live(self):
        self.add("Fail", 0, "--comment", "why")
        self.add("RETEST", 1, "--comment", "the caller spoke over the agent")
        self.add("BLOCKED", None, "--comment", "needs voice")
        self.assertEqual(self.text(), "BLOCKED: needs voice\n\nRETEST: the caller spoke over the agent\n%s\n\nFail\n%s\nwhy" % (link(1), link(0)))
        self.assertEqual(self.cells[11, 5]["note"], "RETEST · session %s\nFail · session %s" % (CALL[1], CALL[0]))
        self.assertRight()

    def test_a_state_needs_a_reason_and_a_grade_needs_a_call(self):
        self.assertIn("--comment", self.run_tool("add", "F12", "--grade", "NOT RUN").stderr)
        for grade in tool.GRADES:
            self.assertIn("--session", self.run_tool("add", "F12", "--grade", grade, "--comment", "why").stderr)
        self.assertIn("--recording", self.run_tool("add", "F12", "--grade", "RETEST", "--session", CALL[0], "--comment", "noise").stderr)

    def test_not_run_stands_alone_on_line_1(self):
        self.add("NOT RUN", None, "--comment", "keypad case,\na person calls it")
        self.assertEqual(self.text(), "NOT RUN\nkeypad case, a person calls it")
        self.assertRight()


class Check(Sheet):
    def test_every_other_form_is_found(self):
        note = "Fail · session " + CALL[0]
        for text, words in (("Fail · v26\n%s\nwhy" % link(0), "not the bare grade"), ("good call", "not the bare grade"),
                            ("Fail\nwhy", "line 2 is not the link"), ("Fail\n%s" % link(0), "no explanation"),
                            ("Success A\n%s\nnice" % link(0), "Success A has text"), ("Success A\n" + link(0, "C_NE_XXXX"), "another agent"),
                            ("Fail\n%s\nwhy\n---\nFail" % link(0), "line of dashes"), ("RETEST: noise\n---\nFail · 2b0c", "line of dashes")):
            self.plain(text, note)
            self.assertWrong(words)

    def test_a_dead_link_and_a_missing_session_are_found(self):
        self.plain("Success A\n" + link(0), "Success A · session " + CALL[0])
        self.assertWrong("not clickable")
        self.add("Success A", 1)
        self.cells[11, 5]["note"] = "assessor %s, %s" % (CALL[4], CALL[5])  # IDs, but not the tested agent's sessions
        self.assertWrong("the note")

    def test_only_the_newest_column_unless_all(self):
        self.plain("Success A (w) · 2b0c")
        self.cells[1, 6] = {"formattedValue": IDN}
        self.add("Success A", 0, cell="G12")
        self.assertRight()
        self.assertWrong("F12", "--all")

    def test_nothing_checked_is_not_a_pass(self):
        self.assertWrong("nothing was checked")
        self.cells = {}
        self.assertWrong("nothing was checked")

    def test_an_answer_saved_by_the_app_is_read(self):
        self.add("Success A", 0)
        answer = self.answer()
        for saved in ({"content": answer}, {"content": json.dumps(answer)}, [{"type": "text", "text": json.dumps(answer)}],
                      {"content": [{"type": "text", "text": json.dumps(answer)}]}):
            self.assertEqual(self.run_tool("check", answer=saved).returncode, 0)

    def test_a_file_that_is_no_answer_is_named(self):
        for answer in ({}, [], "nope", {"sheets": []}, {"sheets": [{"properties": {"title": "Agents"}}]}):
            done = self.run_tool("check", answer=answer)
            self.assertNotEqual(done.returncode, 0)
            self.assertTrue(done.stderr.strip())


class OlderBooks(Sheet):
    OLD = "Success A (w) · attempt 2 · v26 · %s\n---\nFail (w) · %s\nD-07 wrong price" % (CALL[1], CALL[0])

    def test_a_result_above_the_old_form_says_so(self):
        self.plain(self.OLD)
        done = self.add("Success A", 2)
        self.assertIn("old form", done.stderr)
        self.assertTrue(self.text().endswith(self.OLD))  # nothing is lost

    def test_a_cell_written_by_hand_is_made_clickable(self):
        self.plain("Success A\n%s\n\nFail\n%s\nD-07 wrong price" % (link(1), link(0)),
                   "Success A · session %s · v26 · great tone\nFail · session %s" % (CALL[1], CALL[0]))
        self.assertWrong("not clickable")
        before = self.text()
        done = self.run_tool("fix")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.write(json.loads(done.stdout))
        self.assertEqual(self.text(), before)
        self.assertRight()
        self.assertEqual(json.loads(self.run_tool("fix").stdout), [])

    def test_a_session_nobody_knows_any_more(self):
        self.plain("Fail\nNo recording · session unknown\nD-07 wrong price", "Fail · session unknown")
        self.assertRight()


class BookCheck(unittest.TestCase):
    """The same rules in book_check.py, which reads the text only."""

    def findings(self, cells):
        rows = [["Test Cases"]] + [[""]] * 6 + [["ID", "Caller / User Dialog", "Expected behaviour", "Failure criteria", "Requirement IDs"]]
        grid = {(r, c): t for r, row in enumerate(rows) for c, t in enumerate(row)}
        grid.update(cells)
        last = max(c for _, c in grid) + 1
        data = [{"values": [{"formattedValue": grid.get((r, c), "")} for c in range(last)]} for r in range(12)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            book_check.check([{"properties": {"title": "Test Cases"}, "data": [{"rowData": data}]}], None)
        return next(line for line in out.getvalue().split("\n") if line[9:].startswith("Test Cases"))

    def test_the_newest_run_column_is_checked(self):
        old, new = {(8, 9): "Success A (w) · 2b0c"}, "Success A\n" + link(0)
        self.assertNotIn("standard form", self.findings({**old, (8, 11): new}))
        self.assertIn("L9 (result 1", self.findings({**old, (8, 11): "Fail junk"}))

    def test_all_run_columns_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "titles.json")
            path.write_text(json.dumps({"sheets": [{"properties": {"title": t}} for t in book_check.TABS]}), encoding="utf-8")
            done = subprocess.run([sys.executable, str(SCRIPT.with_name("book_check.py")), "ranges", str(path)], capture_output=True, text=True,
                                  env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        ranges = json.loads(done.stdout)["text"]["ranges"]
        self.assertIn("Test Cases!A1:Z400", ranges)  # one column for each run: more than the five up to J
        self.assertIn("Requirements!A1:J400", ranges)


if __name__ == "__main__":
    unittest.main()

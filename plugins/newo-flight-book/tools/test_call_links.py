"""python3 -m unittest test_call_links   (in the folder tools)

All links of a book by one command, from the tabs alone; and the proof that the tools keep."""
import contextlib
import io
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

import book_state
import chat_run
import sheet_sync as ss
from dialog_cells import call_link, link_of, link_parts, runs_for

IDN, BOOK = "C_NE_EXAMPLE", "exampleFlightBookOfHarborGrill"
DIALOG = "A: Harbor Grill, hello.\nU: A table for two, please."


def tab(title, number, rows):
    data = [{"values": [v if isinstance(v, dict) else {"formattedValue": v, "userEnteredValue": {"stringValue": v}} if v else {} for v in row]} for row in rows]
    return {"properties": {"title": title, "sheetId": number, "gridProperties": {"rowCount": 60}}, "data": [{"rowData": data}]}


def book(cases):
    return {"spreadsheetId": BOOK, "sheets": [
        tab("Implementation Plan", 0, [["Implementation Plan · Harbor Grill"], ["Agent IDN", IDN], ["Business", "Harbor Grill, a restaurant", "", "", "", "Current step", "5.3 Test runs"], ["Overall progress", "55%"]]),
        tab("Test Users", 5, [["Test Users"], [""], ["User ID", "Name", "Phone", "E-mail", "Used in"], ["TU-01", "Nina Alvarez", "+1 650 555 0101", "nina@example.com", "SDU-01"]]),
        tab("Sample Dialogs", 6, [["Sample Dialogs (3)"], [""], ["ID"], ["SDU-01 · HAPPY PATH · Book a table"], ["SDU-02 (T) · CHAT · Ask in the chat"], ["SDA-03 (out) · REMINDER · Confirm"]]),
        tab("Test Cases", 7, [["Test Cases (3)"], [""], ["ID", "Before you call", "Caller / User Dialog"]] + cases)]}


BEFORE = "Line: any phone\nWait: no\nYou are: Nina Alvarez (TU-01), a guest\nYou know: your e-mail is nina@example.com\nGoal: book a table for two"


class Links(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        patch = mock.patch.dict(os.environ, NEWO_FLIGHT_BOOK_STATE=str(self.folder / "state"))
        patch.start()
        self.addCleanup(patch.stop)

    def run_links(self, cases):
        path = self.folder / "read.json"
        path.write_text(json.dumps(book(cases)), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["sheet_sync.py", "links", str(path), "--no-carrier"]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            ss.main()
        return out.getvalue(), err.getvalue()

    def test_voice_cases_get_a_link_from_the_tabs_and_the_others_none(self):
        out, err = self.run_links([["SDU-01", BEFORE, DIALOG], ["SDU-02 (T)", "", DIALOG], ["SDA-03 (out)", "", DIALOG]])
        self.assertIn("1 cells to write", err)
        self.assertEqual(book_state.load(IDN)["links"]["open"], 1)
        self.assertEqual(book_state.load(IDN)["book"], BOOK)
        cell = next(c for r in json.loads(out[out.index("["):out.rindex("]") + 1]) if "updateCells" in r for row in r["updateCells"]["rows"] for c in row["values"] if c.get("textFormatRuns"))
        parts = link_parts(link_of(cell["textFormatRuns"]))
        self.assertEqual((parts["agent"], parts["case"], parts["phone"], parts["name"]), (IDN, "SDU-01", "16505550101", "Nina Alvarez"))
        cell["formattedValue"] = cell["userEnteredValue"]["stringValue"]
        _, err = self.run_links([["SDU-01", BEFORE, cell], ["SDU-02 (T)", "", DIALOG]])
        self.assertIn("0 cells to write", err)
        self.assertEqual(book_state.load(IDN)["links"]["open"], 0)
        self.assertEqual(book_state.load(IDN)["progress"], "55%")

    def test_a_text_run_waits_for_the_book_and_a_demo_does_not(self):
        path = self.folder / "cases.json"
        path.write_text(json.dumps([{"id": "SDU-01", "lines": [{"after": "", "say": "Hi"}]}]), encoding="utf-8")
        for more, said in ((["--demo"], "NO CLI"), ([], "the call links in Test Cases")):
            argv = ["chat_run.py", "run", str(path), "--customer", IDN, "-o", str(self.folder / "run.json")] + more
            with mock.patch("sys.argv", argv), mock.patch.object(chat_run, "problems", return_value=[]), mock.patch.object(chat_run, "newo", side_effect=SystemExit("NO CLI")):
                with self.assertRaises(SystemExit) as stop:
                    chat_run.main()
            self.assertIn(said, str(stop.exception))


if __name__ == "__main__":
    unittest.main()

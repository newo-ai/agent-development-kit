"""python3 -m unittest test_dialog_cells   (in the folder tools)"""
import contextlib
import io
import json
import pathlib
import tempfile
import unittest

import dialog_cells as dc

DIALOG = "A: Good morning, how can I help?\nU: I need a table.\nfor two, please.\nA: For which day?"
CYAN = {"bold": True, "foregroundColorStyle": {"rgbColor": {"green": 1, "blue": 1}}}


def answer(*cells, row=8, column=1):
    """A get_spreadsheet answer: cells (text, runs) below each other from B9."""
    rows = [{"values": [{"formattedValue": t, **({"textFormatRuns": r} if r else {})}]} for t, r in cells]
    return {"sheets": [{"properties": {"title": "Test Cases", "sheetId": 7},
                        "data": [{"startRow": row, "startColumn": column, "rowData": rows}]}]}


def run(command, data, *flags):
    """(exit code or message, stdout)"""
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder) / "read.json"
        file.write_text(json.dumps(data), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                code = dc.main([command, str(file), *flags])
            except SystemExit as stop:
                code = stop.code
    return code, out.getvalue()


class Fix(unittest.TestCase):
    def test_colours_only_the_user_lines_and_never_sends_text(self):
        code, out = run("fix", answer((DIALOG, [])))
        request, = json.loads(out)
        self.assertEqual(code, 0)
        cell = request["updateCells"]
        self.assertEqual(cell["start"], {"sheetId": 7, "rowIndex": 8, "columnIndex": 1})
        self.assertEqual(cell["fields"], "textFormatRuns")
        self.assertEqual(list(cell["rows"][0]["values"][0]), ["textFormatRuns"])
        starts = [(r["startIndex"], r["format"]["bold"]) for r in cell["rows"][0]["values"][0]["textFormatRuns"]]
        self.assertEqual(starts, [(0, False), (DIALOG.index("U:"), True), (DIALOG.index("A: For"), False)])

    def test_its_own_result_passes_the_check(self):
        for text in (DIALOG, "U: Hi\nA: Hello", "A: Hello\n\nU: Hi", "A: One moment 🙂🙂\nU: Thanks 🙂\nA: Bye"):
            with self.subTest(text=text):
                self.assertEqual(run("check", answer((text, dc.runs_for(text))))[0], 0)

    def test_an_emoji_counts_as_two_as_in_google_sheets(self):
        self.assertEqual([r["startIndex"] for r in dc.runs_for("A: 🙂\nU: Hi")], [0, 6])

    def test_leaves_right_cells_alone(self):
        code, out = run("fix", answer((DIALOG, dc.runs_for(DIALOG)), (DIALOG, [])))
        self.assertEqual([r["updateCells"]["start"]["rowIndex"] for r in json.loads(out)], [9])


class Write(unittest.TestCase):
    def test_text_and_colour_go_out_in_one_write(self):
        code, out = run("write", {"sheetId": 7, "cells": {"C9": DIALOG, "AA10": "U: Hi"}})
        first, second = (r["updateCells"] for r in json.loads(out))
        self.assertEqual((code, first["fields"]), (0, "userEnteredValue,textFormatRuns"))
        self.assertEqual(first["start"], {"sheetId": 7, "rowIndex": 8, "columnIndex": 2})
        self.assertEqual(first["rows"][0]["values"][0], {"userEnteredValue": {"stringValue": DIALOG}, "textFormatRuns": dc.runs_for(DIALOG)})
        self.assertEqual(second["start"], {"sheetId": 7, "rowIndex": 9, "columnIndex": 26})

    def test_a_text_without_a_user_line_or_a_wrong_cell_is_refused(self):
        self.assertIn("no line starts with 'U:'", run("write", {"sheetId": 7, "cells": {"C9": "A: Hi U: Hello"}})[0])
        self.assertIn("is not a cell", run("write", {"sheetId": 7, "cells": {"C": DIALOG}})[0])


class Check(unittest.TestCase):
    def test_a_black_cell_fails_and_is_named(self):
        code, out = run("check", answer((DIALOG, []), row=11))
        self.assertEqual(code, 1)
        self.assertIn("Test Cases!B12  wrong colour: U: I need a table.", out)
        self.assertIn("wrong colour: for two, please.", out)

    def test_blue_agent_line_other_colour_and_half_a_line_fail(self):
        whole = [{"startIndex": 0, "format": dc.BLUE}]
        cyan = [{**r, "format": CYAN if r["format"] == dc.BLUE else dc.BLACK} for r in dc.runs_for(DIALOG)]
        half = dc.runs_for(DIALOG) + [{"startIndex": DIALOG.index("need"), "format": dc.BLACK}, {"startIndex": DIALOG.index("for two"), "format": dc.BLUE}]
        for name, runs in (("whole", whole), ("cyan", cyan), ("half", half)):
            with self.subTest(name):
                self.assertEqual(run("check", answer((DIALOG, runs)))[0], 1)

    def test_translation_is_asked_for_only_with_the_flag(self):
        text = "A: Guten Tag (Good day)\nU: Einen Tisch\nA: 19:00"
        data = answer((text, dc.runs_for(text)))
        self.assertEqual(run("check", data)[0], 0)
        code, out = run("check", data, "--translated")
        self.assertEqual(code, 1)
        self.assertEqual(out.count("no English in brackets"), 1)  # a line of digits has nothing to translate
        self.assertIn("U: Einen Tisch", out)

    def test_a_direction_needs_no_translation(self):
        text = "A: Guten Tag (Good day)\nU: [says nothing for 20 s]\nU: [4 s pause] 19:00\nU: [waits, 2 s] Einen Tisch"
        code, out = run("check", answer((text, dc.runs_for(text))), "--translated")
        self.assertEqual((code, out.count("no English in brackets")), (1, 1))
        self.assertIn("Einen Tisch", out)

    def test_nothing_to_check_is_not_a_pass(self):
        code, _ = run("check", answer(("Only a note", [])))
        self.assertIn("No dialog cell", code)

    def test_cell_names_after_column_z(self):
        self.assertEqual([dc.name(8, 1), dc.name(0, 25), dc.name(0, 26)], ["B9", "Z1", "AA1"])


class Files(unittest.TestCase):
    def test_reads_an_answer_in_every_form_a_client_saves(self):
        plain = answer((DIALOG, dc.runs_for(DIALOG)))
        text = json.dumps(plain)
        for form in (plain, {"content": plain}, {"content": text}, text, [{"type": "text", "text": text}],
                     {"content": [{"type": "text", "text": text}]}):
            with self.subTest(form=str(form)[:30]):
                self.assertEqual(run("check", form)[0], 0)


if __name__ == "__main__":
    unittest.main()

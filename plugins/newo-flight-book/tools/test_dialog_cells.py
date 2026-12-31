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


class CallLink(unittest.TestCase):
    CASE = {"case": "SDU-01", "title": "Book a table", "phone": "+1 650 555 0101", "date": "2026-12-28", "time": "19:00", "name": "Maya Carter",
            "situation": "You are a guest. You have no booking yet.", "goal": "Book a table & a chair"}
    NEW = {"sheetId": 7, "agent": "C_NE_EXAMPLE", "org": "Olive Bistro, a restaurant", "zone": "America/New_York"}

    def written(self, dialog=DIALOG, read=None, **case):
        """(text, runs) of the cell C9 as "write" sends it"""
        new = {**self.NEW, "cells": {"C9": {**self.CASE, **({} if read else {"text": dialog}), **case}}}
        if read is None:
            code, out = run("write", new)
        else:
            with tempfile.TemporaryDirectory() as folder:
                file = pathlib.Path(folder) / "old.json"
                file.write_text(json.dumps(read), encoding="utf-8")
                code, out = run("write", new, str(file))
        self.assertEqual(code, 0)
        value = json.loads(out)[0]["updateCells"]["rows"][0]["values"][0]
        return value["userEnteredValue"]["stringValue"], value["textFormatRuns"]

    def test_the_link_stands_above_the_dialog_and_passes_the_check(self):
        for dialog in (DIALOG, "A: 🙂 Ünï & #1?\n\nU: +1 = 2%"):
            with self.subTest(dialog=dialog):
                text, runs = self.written(dialog)
                self.assertEqual(text, "CLICK HERE TO CALL\n\n" + dialog)
                self.assertEqual((runs[0]["format"]["fontSize"], runs[0]["format"]["underline"], runs[1]["startIndex"]), (12, True, 20))
                self.assertEqual(run("check", answer((text, runs)))[0], 0)
        link = self.written()[1][0]["format"]["link"]["uri"]
        self.assertTrue(link.startswith("https://app.knowledge.newo.ai/test-call?agent=C_NE_EXAMPLE&case=SDU-01&phone=16505550101"
                                        "&date=2026-12-28&time=19%3A00&zone=America%2FNew_York#title=Book%20a%20table&name=Maya%20Carter&org="), link)

    def test_the_dialog_of_the_sheet_gets_a_link_and_a_second_write_keeps_one(self):
        there = answer((DIALOG, []), column=2)
        text, runs = self.written(read=there)
        self.assertEqual(text, "CLICK HERE TO CALL\n\n" + DIALOG)
        self.assertEqual(self.written(read=answer((text, runs), column=2)), (text, runs))

    def test_fix_keeps_the_link(self):
        text, runs = self.written()
        code, out = run("fix", answer((text, runs[:1])))
        self.assertEqual(json.loads(out)[0]["updateCells"]["rows"][0]["values"][0]["textFormatRuns"], runs)

    def test_fix_leaves_a_cell_whose_link_the_read_does_not_show(self):
        text, _ = self.written()
        code, out = run("fix", answer((text, [])))
        self.assertEqual((code, json.loads(out[:out.index("]") + 1])), (1, []))

    def test_a_link_of_an_older_book_is_still_a_link_and_fix_gives_it_the_new_words(self):
        text, runs = self.written()
        green = {"bold": True, "fontSize": 12, "foregroundColorStyle": {"rgbColor": {"red": 0.094, "green": 0.502, "blue": 0.22}}, "link": runs[0]["format"]["link"]}
        for words in dc.OLD_CALLS:
            with self.subTest(words=words):
                shift = len(dc.CALL) - len(words)
                old = text.replace(dc.CALL, words), [{"startIndex": 0, "format": green}] + [{**r, "startIndex": r["startIndex"] - shift} for r in runs[1:]]
                code, out = run("check", answer(old))
                self.assertEqual((code, out.count("dialog_cells.py fix")), (1, 1))
                cells = json.loads(run("fix", answer(old))[1])[0]["updateCells"]
                self.assertEqual(cells["fields"], "userEnteredValue,textFormatRuns")
                value = cells["rows"][0]["values"][0]
                self.assertEqual((value["userEnteredValue"]["stringValue"], value["textFormatRuns"]), (text, runs))

    def test_sheets_gives_the_address_back_half_decoded(self):
        text, runs = self.written()
        uri = runs[0]["format"]["link"]["uri"].replace("%3A", ":").replace("%2C", ",").replace("%2F", "/").replace("%3F", "?")
        runs[0]["format"] = {**runs[0]["format"], "link": {"uri": uri}, "underline": True}
        self.assertEqual(run("check", answer((text, runs)))[0], 0)

    def test_a_long_greeting_is_short_in_the_link_only(self):
        text, runs = self.written("A: " + "Welcome. " * 30 + "\nU: Hi")
        self.assertIn("Welcome.", text)
        self.assertTrue(runs[0]["format"]["link"]["uri"].endswith("&lines=A%3A%20%28greeting%29%0AU%3A%20Hi"))
        self.assertEqual(run("check", answer((text, runs)))[0], 0)
        text, runs = self.written("U: [is silent]\nA: " + "Welcome. " * 30 + "\nU: Hi")
        self.assertIn("silent%5D%0AA%3A%20%28greeting%29%0A", dc.link_of(runs))

    def test_who_the_person_plays_stands_behind_the_hash_with_the_dialog(self):
        text, runs = self.written()
        before, behind = dc.link_of(runs).split("#")
        self.assertNotIn("lines", before)
        self.assertNotIn("Maya", before)
        self.assertTrue(behind.startswith("title=Book%20a%20table&name=Maya%20Carter&org=Olive%20Bistro%2C%20a%20restaurant&situation=You%20are%20a%20guest."), behind)
        self.assertEqual(dc.link_parts(dc.link_of(runs))["goal"], "Book a table & a chair")
        self.assertEqual(run("check", answer((text, runs)))[0], 0)
        code, out = run("check", answer((text.replace("two", "six"), runs)))
        self.assertIn("holds another dialog", out)

    def test_a_new_dialog_keeps_the_rest_of_the_link(self):
        text, runs = self.written()
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "old.json"
            file.write_text(json.dumps(answer((text, runs), column=2)), encoding="utf-8")
            code, out = run("write", {"sheetId": 7, "agent": "C_NE_EXAMPLE", "cells": {"C9": {"text": "A: New.\nU: Hi"}}}, str(file))
        old, new = dc.link_parts(dc.link_of(runs)), dc.link_parts(dc.link_of(json.loads(out)[0]["updateCells"]["rows"][0]["values"][0]["textFormatRuns"]))
        self.assertEqual(new, {**old, "lines": "A: New.\nU: Hi"})

    def test_a_long_dialog_fits_and_a_too_long_one_stays_in_the_cell(self):
        text, runs = self.written("A: Hi\nU: " + "да " * 2000)
        self.assertIn("&lines=", dc.link_of(runs))
        self.assertEqual(run("check", answer((text, runs)))[0], 0)
        text, runs = self.written("A: Hi\nU: " + "da " * 4100)
        self.assertNotIn("&lines=", dc.link_of(runs))
        self.assertEqual(run("check", answer((text, runs)))[0], 0)

    def test_a_link_that_does_not_say_who_the_person_plays_is_refused(self):
        for wrong, said in (({"goal": ""}, "needs goal"), ({"name": "", "goal": ""}, "needs name, goal"), ({"title": ""}, "needs title"), ({"email": "maya+1@example.com"}, "email"), ({"pass": "short"}, "pass"),
                            ({"goal": "x" * 301}, "longer than 300")):
            with self.subTest(said):
                new = {**self.NEW, "cells": {"C9": {**self.CASE, "text": DIALOG, **wrong}}}
                self.assertIn(said, run("write", new)[0])

    def test_the_words_may_be_in_the_language_of_the_client(self):
        text, runs = self.written(title="Reservar una mesa", situation="Usted es cliente del restaurante.", goal="Reservar una mesa")
        self.assertEqual(run("check", answer((text, runs)))[0], 0)
        self.assertEqual(dc.link_parts(dc.link_of(runs))["title"], "Reservar una mesa")

    def test_an_agent_that_does_not_exist_gets_no_link(self):
        for agent in ("C_NE_XXXXXXXX", "<C_NE_...>"):
            new = {**self.NEW, "agent": agent, "cells": {"C9": {**self.CASE, "text": DIALOG}}}
            self.assertIn("does not exist", run("write", new)[0])
        text, runs = self.written()
        code, out = run("check", answer((text, dc.runs_for(text, dc.link_of(runs).replace("C_NE_EXAMPLE", "C_NE_XXXXXXXX")))))
        self.assertEqual((code, "does not exist" in out), (1, True))

    def test_the_pass_stays_with_its_agent_and_is_never_printed(self):
        key = "tcp_" + "k" * 43
        def write(link_agent, read=None, **more):
            with tempfile.TemporaryDirectory() as folder:
                file = pathlib.Path(folder) / "old.json"
                file.write_text(json.dumps(read), encoding="utf-8")
                case = {**self.CASE, "email": "maya@example.com"} if read is None else {}
                code, out = run("write", {**self.NEW, **more, "agent": link_agent, "cells": {"C9": {**case, "text": DIALOG}}}, *([str(file)] if read else []))
            self.assertEqual(code, 0)
            cell = json.loads(out)[0]["updateCells"]["rows"][0]["values"][0]
            return answer((cell["userEnteredValue"]["stringValue"], cell["textFormatRuns"]), column=2), dc.link_parts(dc.link_of(cell["textFormatRuns"])), dc.link_of(cell["textFormatRuns"])
        book, said, link = write("C_NE_EXAMPLE", **{"pass": key})
        self.assertEqual((said["pass"], said["email"]), (key, "maya@example.com"))
        self.assertNotIn(key, link.split("#")[0])  # what stands before "#" reaches a server's log
        self.assertEqual(write("C_NE_EXAMPLE", book)[1], said)
        self.assertNotIn("pass", write("C_NE_OTHER", book)[1])
        broken = json.loads(json.dumps(book).replace("two", "six", 1))
        code, out = run("check", broken)
        self.assertEqual((code, key in out), (1, False))

    def rewritten(self, there, **new):
        """The parts of each written link, or the message. there: the case of each cell of the sheet, by its row."""
        runs = {}
        for row, case in there.items():
            text, look = self.written(**case)
            runs[row] = {"formattedValue": text, "textFormatRuns": look}
        read = {"sheets": [{"properties": {"title": "Test Cases", "sheetId": 7}, "data": [
            {"startRow": row - 1, "startColumn": 2, "rowData": [{"values": [cell]}]} for row, cell in runs.items()]}]}
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "read.json"
            file.write_text(json.dumps(read), encoding="utf-8")
            code, out = run("write", {**self.NEW, **new}, str(file))
        if code:
            return code
        return [dc.link_parts(dc.link_of(r["updateCells"]["rows"][0]["values"][0]["textFormatRuns"])) for r in json.loads(out)]

    def test_an_empty_pass_takes_the_old_one_out_of_the_links(self):
        key = "tcp_" + "k" * 43
        for none in ("", None):
            with self.subTest(none=none):
                part, = self.rewritten({9: {"pass": key}}, cells={"C9": {}}, **{"pass": none})
                self.assertNotIn("pass", part)
                self.assertEqual(part["title"], "Book a table")

    def test_a_new_case_takes_the_pass_of_the_other_cases(self):
        key, other = "tcp_" + "k" * 43, "tcp_" + "o" * 43
        new = {"C11": {**self.CASE, "case": "SDU-03", "text": DIALOG}}
        self.assertEqual(self.rewritten({9: {"pass": key}, 10: {"case": "SDU-02", "pass": key}}, cells=new)[0]["pass"], key)
        self.assertNotIn("pass", self.rewritten({9: {}}, cells=new)[0])
        self.assertNotIn("pass", self.rewritten({9: {"pass": key}}, cells=new, agent="C_NE_OTHER")[0])
        self.assertNotIn("pass", self.rewritten({9: {"pass": key}}, cells=new, **{"pass": ""})[0])
        said = self.rewritten({9: {"pass": key}, 10: {"case": "SDU-02", "pass": other}}, cells=new)
        self.assertIn("different passes", said)
        self.assertNotIn(key, said)
        self.assertNotIn(other, said)

    def test_a_title_without_words_is_refused(self):
        for title in ("  ", "+"):
            new = {**self.NEW, "cells": {"C9": {**self.CASE, "text": DIALOG, "title": title}}}
            self.assertIn("needs title", str(run("write", new)[0]))

    def test_a_link_of_an_older_book_is_named(self):
        text, _ = self.written()
        old = dc.PAGE + "?agent=C_NE_EXAMPLE&case=SDU-01&phone=16505550101&lines=A%3A%20Hi"
        code, out = run("check", answer((text, dc.runs_for(text, old))))
        self.assertEqual(code, 1)
        self.assertIn("the link needs name, org, situation, goal", out)

    def test_what_is_wrong_is_named(self):
        text, runs = self.written()
        plain = [{**runs[0], "format": {k: v for k, v in runs[0]["format"].items() if k != "link"}}] + runs[1:]
        small = [{**runs[0], "format": {**runs[0]["format"], "fontSize": 9}}] + runs[1:]
        for name, cell, look, said in (("old copy", text.replace("two", "six"), runs, "holds another dialog"), ("no link", text, plain, "has no link"),
                                       ("small", text, small, "bold blue, underlined, 12 pt"), ("no empty line", text.replace("\n\n", "\n"), dc.runs_for(
                                           text.replace("\n\n", "\n"), dc.link_of(runs)), "line 2 is not empty")):
            with self.subTest(name):
                code, out = run("check", answer((cell, look)))
                self.assertEqual(code, 1)
                self.assertIn(said, out)

    def test_a_case_that_cannot_be_called_is_refused(self):
        for wrong, said in (({"phone": ""}, "phone"), ({"case": ""}, "case"), ({"time": ""}, "date and time together"), ({"date": "28.12.2026"}, "YYYY-MM-DD")):
            with self.subTest(said):
                new = {**self.NEW, "cells": {"C9": {**self.CASE, "text": DIALOG, **wrong}}}
                self.assertIn(said, run("write", new)[0])
        self.assertIn("give the case as an object", run("write", {"sheetId": 7, "cells": {"C9": "CLICK HERE TO CALL\n\n" + DIALOG}})[0])
        self.assertIn("no dialog", run("write", {**self.NEW, "cells": {"C9": self.CASE}})[0])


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

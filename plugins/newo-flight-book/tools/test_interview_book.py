"""python3 -m unittest test_interview_book (in this folder)"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

import interview_book as book
import interview_kit as kit
import sheet_sync

TITLES = {"sheets": [{"properties": {"title": t, "sheetId": n, "gridProperties": {"rowCount": 300}}} for n, t in enumerate(
    ["Executive Summary", "Implementation Plan", "Working Group", "Requirements", "Sample Dialogs", "Test Cases", "Test Users", "Agents"], 1)]}


class Book(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.kit = Path(cls.tmp.name) / "kit"
        cls.school = copy.deepcopy(kit.EXAMPLE)
        kit.build(cls.school, cls.kit)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def made(self, **more):
        return book.parts(self.kit, self.school, TITLES, "Test Interviewer", **more)

    def read(self, made, extra=()):
        """The book after the parts were sent, as get_spreadsheet reads it."""
        cells = {t["properties"]["title"]: {} for t in TITLES["sheets"]}
        ids = {t["properties"]["sheetId"]: t["properties"]["title"] for t in TITLES["sheets"]}
        for tab in ("Executive Summary", "Implementation Plan", "Working Group"):
            cells[tab].update({(0, 0): tab, (2, 0): "Name", (2, 1): "Value", (3, 0): "One", (3, 1): "1"} if made else {(0, 0): tab})
        for tab, tool, a in made:
            if tool == "update_values":
                row = int("".join(c for c in a["range"].split("!")[1].split(":")[0] if c.isdigit())) - 1
                for n, line in enumerate(a["values"], row):
                    for m, value in enumerate(line):
                        if value is not None:
                            cells[tab][n, m] = value[1:] if value[:1] == "'" else value  # as the sheet does
            else:
                for r in a["requests"]:
                    if "updateCells" in r:
                        s, v = r["updateCells"]["start"], r["updateCells"]["rows"][0]["values"][0]
                        cells[ids[s["sheetId"]]][s["rowIndex"], s["columnIndex"]] = v["userEnteredValue"]["stringValue"]
        for tab, n, m, value in extra:
            cells[tab][n, m] = value
        sheets = []
        for tab, have in cells.items():
            rows = [{"values": [{"formattedValue": have.get((n, m), "")} for m in range(10)]} for n in range(1 + max([k[0] for k in have] or [0]))]
            sheets.append({"properties": {"title": tab}, "data": [{"rowData": rows}]})
        return {"sheets": sheets}

    def test_parts_fill_the_book(self):
        for agent in ("", "C_NE_EXAMPLE"):
            self.assertEqual(book.gate(self.kit, self.read(self.made(agent=agent, phone="+16505550100")), "calls"), [])

    def test_the_links_command_keeps_the_number_of_each_plan(self):
        """sheet_sync.py links finds the caller by the TU number: one name for all candidates must not give one number to all cases."""
        heads = {"Test Users": ["User ID", "Name", "", "", "Phone", "", "", "", "", "Used in"], "Test Cases": ["ID", "Before you call", "Caller / User Dialog"],
                 "Implementation Plan": ["Agent IDN", "C_NE_EXAMPLE"]}
        rows = {"Test Users": 2, "Test Cases": 7, "Implementation Plan": 1}
        read = self.read(self.made(), [(tab, rows[tab], m, text) for tab, head in heads.items() for m, text in enumerate(head) if text])
        for sheet in read["sheets"]:
            sheet["properties"].update(sheetId=1, gridProperties={"rowCount": 900})
            for row in sheet["data"][0]["rowData"]:
                for cell in row["values"]:
                    cell["userEnteredValue"] = {"stringValue": cell["formattedValue"]}
        path = Path(self.tmp.name) / "read.json"
        path.write_text(json.dumps(read), encoding="utf-8")
        wanted, _ = sheet_sync.cases(*(sheet_sync.Tab(str(path), t) for t in ("Test Cases", "Test Users", "Sample Dialogs", "Implementation Plan")))
        numbers = {i: r["Caller / User Dialog"]["dialog"]["phone"] for i, r in wanted["rows"].items()}
        self.assertEqual(numbers, {i: c["phone"].strip("+") for i, c in book.load(self.kit / "cells.json").items()})
        self.assertEqual(len(set(numbers.values())), len(numbers))

    def test_text_that_begins_like_a_formula(self):
        self.assertEqual([book.plain(x) for x in ("+1 650", "'Okay' is", "=1", "Hello", "", None)], ["'+1 650", "''Okay' is", "'=1", "Hello", "", None])

    def test_no_part_is_too_long(self):
        for tab, tool, a in self.made(agent="C_NE_EXAMPLE", phone="+16505550100"):
            rows = a.get("values") or a["requests"]
            self.assertTrue(len(rows) == 1 or len(json.dumps(rows, ensure_ascii=False)) < book.PART * 1.2, tab)

    def test_the_sheet_grows_before_the_dialogs(self):
        tools = [(tool, a) for tab, tool, a in self.made() if tab == "Sample Dialogs"]
        grow = next(n for n, (tool, a) in enumerate(tools) if tool == "update_spreadsheet")
        self.assertIn("appendDimension", tools[grow][1]["requests"][0])
        self.assertTrue(all("A1" in a["range"] and a["range"].endswith("A1") for _, a in tools[:grow]))

    def test_the_dialog_column_is_never_written_as_a_value(self):
        for tab, tool, a in self.made():
            if tab == "Test Cases" and tool == "update_values" and not a["range"].endswith("!A1"):
                self.assertTrue(all(r[2] is None or r[0] == "" for r in a["values"]))

    def test_an_empty_book_stops_the_work(self):
        red = "\n".join(book.gate(self.kit, self.read([]), "creation"))
        for tab in ("Requirements", "Sample Dialogs", "Test Cases", "Test Users"):
            self.assertIn(tab + ": empty", red)

    def test_a_title_is_not_a_filled_tab(self):
        red = "\n".join(book.gate(self.kit, self.read([]), "creation"))
        for tab in ("Executive Summary", "Implementation Plan", "Working Group"):
            self.assertIn(tab + ": only a title", red)

    def test_what_is_left_from_the_template(self):
        extra = [("Sample Dialogs", 900, 0, "SDU-99.01"), ("Test Cases", 60, 0, "SDA-01"), ("Executive Summary", 5, 1, "<business name>"),
                 ("Implementation Plan", 1, 6, "<C_NE_...>")]
        read = self.read(self.made(), extra)
        early = "\n".join(book.gate(self.kit, read, "creation"))
        self.assertIn("SDU-99.01", early)
        self.assertIn("SDA-01", early)
        self.assertIn("<business name>", early)
        self.assertNotIn("<C_NE_...>", early)
        self.assertIn("<C_NE_...>", "\n".join(book.gate(self.kit, read, "calls")))

    def test_a_dialog_that_is_not_the_one_of_the_kit(self):
        read = self.read(self.made(), [("Sample Dialogs", 5, 4, "Another line"), ("Test Cases", 8, 2, "A: Hi.\nU: Hi.")])
        red = "\n".join(book.gate(self.kit, read, "creation"))
        self.assertIn("Sample Dialogs: 1 of", red)
        self.assertIn("Test Cases: missing or not as in the kit: SDU-01", red)


if __name__ == "__main__":
    unittest.main()

"""python3 -m unittest test_windows_console   (in the folder tools)

A Windows console, and a file written with ">", does not use UTF-8 by itself. No tool may stop on, or
damage, a text in another alphabet there."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
TEXT = "A: Добрый день 🙂\nU: Столик → на двоих"


def sheet(title, text, row=8, column=1):
    return {"sheets": [{"properties": {"title": title, "sheetId": 7},
                        "data": [{"startRow": row, "startColumn": column, "rowData": [{"values": [{"formattedValue": text}]}]}]}]}


def run(tool, data, *before, after=()):
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder) / "read.json"
        file.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}
        return subprocess.run([sys.executable, str(TOOLS / tool), *before, str(file), *after], capture_output=True, env=env)


class WindowsConsole(unittest.TestCase):
    def json_of(self, done):
        self.assertEqual(done.returncode, 0, done.stderr.decode("cp1252", "replace"))
        return json.dumps(json.loads(done.stdout.decode("utf-8")), ensure_ascii=False)

    def test_contract_tab(self):
        done = run("contract_tab.py", {"scenarios": {"a": {"title": "Бронь → стол"}}}, after=("--business", "Кафе", "--sheet-id", "1"))
        self.assertIn("Бронь → стол", self.json_of(done))

    def test_dialog_cells_fix_and_check(self):
        self.json_of(run("dialog_cells.py", sheet("Диалоги", TEXT), "fix"))
        self.assertNotIn(b"Traceback", run("dialog_cells.py", sheet("Диалоги", TEXT), "check").stderr)

    def test_result_cells_add_and_check(self):
        call = "3f2b8c1e-5a47-4d29-9c1b-7e6a2d4f8b90"
        old = sheet("Test Cases", "Fail: клиент → ждал", 8, 5)
        done = run("result_cells.py", old, "add", after=("F9", "--grade", "Fail", "--session", call, "--recording", "none", "--comment", "Клиент → ждал"))
        self.assertIn("Клиент → ждал", self.json_of(done))
        self.assertNotIn(b"Traceback", run("result_cells.py", old, "check").stderr)

    def test_sheet_sync_shows_both_texts_of_a_conflict(self):
        read = sheet("Диалоги", "Клиент → ждал", 0, 0)
        read["sheets"][0]["data"] = [{"rowData": [{"values": [{"userEnteredValue": {"stringValue": t}} for t in row]} for row in (("ID", "Кто"), ("1", "Гость → 🙂"))]}]
        with tempfile.TemporaryDirectory() as folder:
            new = pathlib.Path(folder) / "new.json"
            new.write_text(json.dumps({"tab": "Диалоги", "rows": {"1": {"Кто": "Хозяин →"}}}), encoding="utf-8")
            done = run("sheet_sync.py", read, "plan", after=(str(new),))
        self.assertEqual(done.returncode, 1)
        self.assertIn("Гость → 🙂", done.stderr.decode("utf-8"))
        self.assertIn("Хозяин →", done.stderr.decode("utf-8"))

    def test_book_check(self):
        done = run("book_check.py", sheet("Implementation Plan", "Версия →", 1, 9), "check")
        self.assertNotIn(b"Traceback", done.stderr)
        self.assertIn("Harness version is 'Версия →'", done.stdout.decode("utf-8"))

    def test_check_source(self):
        done = run("check_source.py", "Клиент → заказывает столик на двоих.\n")
        self.assertNotIn(b"Traceback", done.stderr)
        self.assertIn("- Клиент →", done.stdout.decode("utf-8"))
        self.assertIn(b"1 not in the skills", done.stdout)


if __name__ == "__main__":
    unittest.main()

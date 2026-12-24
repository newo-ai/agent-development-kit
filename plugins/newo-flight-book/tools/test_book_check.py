"""python3 -m unittest test_book_check   (in the folder tools)"""
import contextlib
import io
import unittest

import book_check
import contract_forge as forge


def sheet(title, rows):
    return {"properties": {"title": title}, "data": [{"rowData": [
        {"values": [{"formattedValue": cell} for cell in row]} for row in rows]}]}


def book(line, cell, step="Done"):
    dialogs = [["Sample Dialogs · Example"], [""], ["Line ID", "Start, s", "End, s", "Speaker", "Line", "Platform only", "Tools, fields", "Gates"],
               ["SDA-01.01", "0", "2", "Caller", line], ["SDA-01.02", "2", "4", "Agent", "Thank you, [name]."],
               ["SDA-01.03", "4", "4", "Tool call", "", "", "[contract fields]"]]
    cases = [["Test Cases · Example"]] + [[""]] * 6 + [["ID", "Caller / User Dialog", "Expected behaviour", "Failure criteria", "Requirement IDs"],
                                                      ["SDA-01", cell, "x", "x", "R-01"]]
    plan = [["Implementation Plan · Example"], [""], ["Step", "Name", "Status"], ["4.2", "Dialogs", step], ["5.2", "Cases", step]]
    return [sheet("Sample Dialogs", dialogs), sheet("Test Cases", cases), sheet("Implementation Plan", plan)]


def findings(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        book_check.check(book(*args), None)
    return {tab: next(line for line in out.getvalue().split("\n") if line[9:].startswith(tab)) for tab in ("Sample Dialogs", "Test Cases")}


class Placeholders(unittest.TestCase):
    def test_a_placeholder_in_the_callers_words_is_found(self):
        for said in ("It is [16 digits, ending in 1234].", "My name is [name].", "It is **** 1234.", "It is <card number>.", "xxx-xx-6083"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertIn("a placeholder in the caller's words, write the test user's exact value: E4 (", found["Sample Dialogs"], said)
            self.assertIn("a placeholder in the caller's words, write the test user's exact value: B9 (", found["Test Cases"], said)

    def test_a_second_line_of_the_caller_counts_too(self):
        self.assertIn("B9 ([date of birth])", findings("Hello", "U: Dana Reed,\nborn [date of birth]\nA: Thank you.")["Test Cases"])

    def test_values_remarks_and_the_agents_lines_pass(self):
        for said in ("It is 4321 0123 5678 1234.", "¿Me lo repite? (Can you repeat it?)", "(says nothing for 8 seconds)", "[silence, 8 s]",
                     "[presses 1]", "[marca en el teclado: 4321 0123 #] ([types on the keypad: 4321 0123 #])", "dana.reed@example.com, 917-24-6083, +1 650 555 0142"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertNotIn("placeholder", found["Sample Dialogs"] + found["Test Cases"], said)

    def test_the_line_between_two_calls_passes(self):
        two = "U: Goodbye.\n[call 1 drops; call 2 starts about 15 seconds later from the same number, +1 650 555 0102]\nA: Hello.\nU: "
        self.assertNotIn("placeholder", findings("Hello", two + "It is me again.")["Test Cases"])
        self.assertIn("([name])", findings("Hello", two + "I am [name].")["Test Cases"])

    def test_a_tab_whose_step_is_not_reached_is_not_checked(self):
        self.assertNotIn("placeholder", " ".join(findings("[name]", "U: [name]", "Not started").values()))


class LiteralValues(unittest.TestCase):
    def test_the_contract_check_does_not_take_them_for_bad_phones(self):
        for said in ("4321 0123 5678 1234", "4321 0123 5678", "4321012356781234", "917-24-6083", "+1 650 555 0142", "born on 1988-04-17"):
            self.assertEqual(forge.bad_phones({"text": said, "hidden": ""}), [], said)


if __name__ == "__main__":
    unittest.main()

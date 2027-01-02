"""python3 -m unittest test_book_check   (in the folder tools)"""
import contextlib
import io
import pathlib
import re
import unittest

import book_check
import contract_forge as forge

TOOLS = pathlib.Path(__file__).resolve().parent


def sheet(title, rows):
    return {"properties": {"title": title}, "data": [{"rowData": [
        {"values": [{"formattedValue": cell} for cell in row]} for row in rows]}]}


def book(line, cell, step="Done"):
    dialogs = [["Sample Dialogs (1) · Example"], [""], ["Line ID", "Start, s", "End, s", "Speaker", "Line", "Platform only", "Tools, fields", "Gates"],
               ["SDA-01 · Example"], ["SDA-01.01", "0", "2", "Caller", line], ["SDA-01.02", "2", "4", "Agent", "Thank you, [name]."],
               ["SDA-01.03", "4", "4", "Tool call", "", "", "[contract fields]"]]
    cases = [["Test Cases (1) · Example"]] + [[""]] * 6 + [["ID", "Caller / User Dialog", "Expected behaviour", "Failure criteria", "Requirement IDs"],
                                                      ["SDA-01", cell, "x", "x", "R-01"]]
    plan = [["Implementation Plan · Example"], [""], ["Step", "Name", "Status"], ["4.2", "Dialogs", step], ["5.2", "Cases", step]]
    return [sheet("Sample Dialogs", dialogs), sheet("Test Cases", cases), sheet("Implementation Plan", plan)]


def everything(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        book_check.check(book(*args), None)
    return out.getvalue()


def findings(*args):
    return {tab: next(line for line in everything(*args).split("\n") if line[9:].startswith(tab)) for tab in ("Sample Dialogs", "Test Cases")}


class Placeholders(unittest.TestCase):
    def test_a_placeholder_in_the_callers_words_is_found(self):
        for said in ("It is [16 digits, ending in 1234].", "My name is [name].", "It is **** 1234.", "It is <card number>.", "xxx-xx-6083"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertIn("a placeholder in the caller's words, write the test user's exact value (an action starts with what the caller does: [says nothing for 8 s]): E5 (", found["Sample Dialogs"], said)
            self.assertIn("a placeholder in the caller's words, write the test user's exact value (an action starts with what the caller does: [says nothing for 8 s]): B9 (", found["Test Cases"], said)

    def test_a_second_line_of_the_caller_counts_too(self):
        self.assertIn("B9 ([date of birth])", findings("Hello", "U: Dana Reed,\nborn [date of birth]\nA: Thank you.")["Test Cases"])

    def test_values_remarks_and_the_agents_lines_pass(self):
        for said in ("It is 4321 0123 5678 1234.", "¿Me lo repite? (Can you repeat it?)", "(says nothing for 8 seconds)", "[silence, 8 s]",
                     "[presses 1]", "[marca en el teclado: 4321 0123 #] ([types on the keypad: 4321 0123 #])", "dana.reed@example.com, 917-24-6083, +1 650 555 0142"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertNotIn("placeholder", found["Sample Dialogs"] + found["Test Cases"], said)

    def test_other_forms_of_a_missing_value_are_found(self):
        for said in ("My card is #### #### #### 1234.", "My card is 4321 XX XX 1234.", "The number is ____.", "I am {name}.",
                     "[types the 16 digits of the card]", "[types card number]", "[spells the last name]", "[speaks the date of birth]",
                     "[in digits: card number]", "[calls out the number]", "(gives the card number)", "(types the card number on the keypad)",
                     "(says the card number ending in 1234)", "[deletrea el apellido] ([spells the last name])"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertIn("a placeholder in the caller's words", found["Sample Dialogs"], said)
            self.assertIn("a placeholder in the caller's words", found["Test Cases"], said)

    def test_a_remark_that_holds_the_value_passes(self):
        for said in ("(types 1 on the keypad)", "(types 4321 0123 5678 1234 on the keypad)", "[types the card number: 4321 0123 5678 1234]",
                     "(says the last 4 digits, 1234)", "(spells the last name: R-E-E-D)", "(says no name)", "(laughs)", "[waits]",
                     "Size XX, please. (My sister gives me her number.)", "I need 2 XX shirts", "A mi nombre. (In my name, please.)", "Is it number 12?"):
            found = findings(said, "A: Your name, [name]?\nU: " + said)
            self.assertNotIn("placeholder", found["Sample Dialogs"] + found["Test Cases"], said)

    def test_the_directions_of_caller_lines_pass(self):
        said = re.findall(r"`U: ([^`]+)`", (TOOLS.parent / "skills/nfb-sample-dialogs/references/caller-lines.md").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(said), 12)
        for line in said + ["[laughs]", "[stays silent for 5 s]"]:
            out = everything(line, "A: Your name, [name]?\nU: " + line)
            self.assertNotIn("placeholder", out, line)
            self.assertNotIn("LOOK", out, line)

    def test_a_direction_that_names_a_value_is_found(self):
        for line in ("[types the card number]", "[16 digits]", "<second number of TU-05>", "It is [the last name], [4 s pause] yes."):
            self.assertIn("a placeholder in the caller's words", findings(line, "U: " + line)["Test Cases"], line)

    def test_what_a_tester_could_only_guess_is_a_look_and_not_a_fix(self):
        for cell, what in (("A: Hi.\nU: 5412… 7534", "B9 (a pause without its length)"),
                           ("A: Hi.\nU: four… one… two… three", "B9 (a pause without its length)"),
                           ("A: Hi.\nU: Bye.\nA: Hi.\nU: Me again.", "B9 (the agent greets again"),
                           ("[Starts like SDU-01: greeting]\nU: Hello", "B9 (refers to another case"),
                           ("A: Thank you for calling…\nU: Hello", "B9 (an agent line ends with a bare")):
            out = everything("Hello", cell)
            self.assertIn(what, out)
            self.assertEqual(out.count("LOOK     "), 1, out)
            self.assertNotIn("placeholder", out)
        self.assertIn("E5 (a pause without its length)", everything("5412… 7534", "U: Hello"))

    def test_what_can_be_played_is_no_look(self):
        for cell in ("A: Hi.\nU: Bye.\n[call 1 ends; call 2 starts 60 s later from the same number]\nA: Hi.\nU: Me again.",
                     "A: Hi.\nU: Hold on…", "A: Hi. (rest as above)\nU: 5… 4… 1 [each … is 1.5 s]", "A: Hi.\nU: Sí. (Yes... of course.)",
                     "A: Hi.\nU: I want to go back to school... actually I'm driving."):
            self.assertNotIn("LOOK", everything("Hello", cell), cell)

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

    def test_the_forms_that_the_worksheet_names_pass(self):
        # nfb-contract-forge/references/worksheet.md, "not a possible number"
        for said in ("My member number is 1042 2033 81", "It is 650 555 01", "It is 650 555 0124"):
            self.assertEqual(forge.bad_phones({"text": said, "hidden": ""}), [], said)
        self.assertEqual(forge.bad_phones({"text": "My member number is 104 220 3381", "hidden": ""}), ["104 220 3381"])


class CopyBeforeUpdate(unittest.TestCase):
    ZIP = "PROD_ACC1_20270101_100000Z.zip"

    def log(self, *rows):
        return {(r, 4): (text, {}) for r, text in enumerate(rows, 3)}

    def test_an_update_names_a_copy_that_was_made_before_it(self):
        copy, update = "Production copy: %s, on the computer of Ann" % self.ZIP, "Production updated: release 7. Way back: %s" % self.ZIP
        self.assertEqual(book_check.uncopied(self.log(copy, update)), [])
        self.assertEqual(book_check.uncopied(self.log("x")), [])
        self.assertIn("no row 'Production copy: %s' before it" % self.ZIP, book_check.uncopied(self.log(update, copy))[0])
        self.assertIn("does not name its copy", book_check.uncopied(self.log(copy, "Production updated: one setting"))[0])


if __name__ == "__main__":
    unittest.main()

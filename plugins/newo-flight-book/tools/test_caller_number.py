"""python3 -m unittest test_caller_number   (in the folder tools)"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

import caller_number as number

OFFER = ("agent", "I see you are calling from the number ending in 0142. May I use it for this booking?")


def dialog(*lines, title="HAPPY PATH", ident="SDU-01"):
    return [{"id": ident, "title": title, "rows": [{"id": "%s.%d" % (ident, i), "who": w, "text": t, "hidden": ""} for i, (w, t) in enumerate(lines, 1)]}]


def reds(found):
    return [text for level, text in found if level == "RED"]


class Questions(unittest.TestCase):
    def test_every_wording_that_asks_for_the_number(self):
        for text in ("What is the best phone number to reach you?", "What's your phone number?", "Can I have your phone number, please?", "And your phone number?",
                     "What number should the team call?", "Could you give me a good callback number?", "Please tell me your cell phone number.",
                     "What phone number should we put on the reservation?", "¿Cuál es su número de teléfono?", "¿Me da su número de celular?", "¿A qué número le llamamos?",
                     "Dígame su teléfono, por favor."):
            self.assertTrue(number.asks(text), text)

    def test_other_numbers_and_other_questions(self):
        for text in (OFFER[1], "Is there another number at hand that can receive texts?", "Could it be under another phone number?", "What is your order number?",
                     "What are the last four digits of the phone number it was made with?", "How many people will it be?", "Our number is 650 555 0100.",
                     "May I use this number for the booking?", "¿Tiene otro número de teléfono?", "What is the number on your card?"):
            self.assertFalse(number.asks(text), text)


class Calls(unittest.TestCase):
    def test_a_question_for_a_number_that_is_there(self):
        self.assertEqual(number.faults([("agent", "What is your phone number?"), ("caller", "650 555 0142")]), [(0, "ask")])
        self.assertEqual(number.faults([OFFER, ("caller", "Yes, please."), ("agent", "Great. And what is your phone number?")]), [(2, "ask")])

    def test_a_question_that_is_right(self):
        for answer in ("No, take my cell.", "I'd like to use another one.", "It is a landline."):
            self.assertEqual(number.faults([OFFER, ("caller", answer), ("agent", "What is the best phone number then?")]), [], answer)
        self.assertEqual(number.faults([("agent", "What is your phone number?")], known=False), [])

    def test_all_digits_of_the_caller_are_said(self):
        for text in ("I see you are calling from 650 555 0142. Is that right?", "Your number is six five zero, five five five, zero one four two, right?",
                     "The phone number we have on file is six five zero five five five zero one four two. Is that right?"):
            self.assertEqual(number.faults([("agent", text)]), [(0, "whole")], text)
        told = [("caller", "My number is 650 555 0142."), ("agent", "Your number is six five zero, five five five, zero one four two. Is that right?")]
        self.assertEqual(number.faults(told), [])
        self.assertEqual(number.faults([("agent", "You can reach us at 650 555 0100.")]), [])

    def test_the_conversation_itself_proves_that_the_number_was_known(self):
        self.assertTrue(number.shows_number([("caller", "Two people on the eighth at seven, or one day later."), OFFER]))
        self.assertTrue(number.shows_number([OFFER]))
        self.assertFalse(number.shows_number([("caller", "650 555 0142"), OFFER]))


class Dialogs(unittest.TestCase):
    ASK = ("agent", "What is your phone number?")

    def test_a_voice_dialog_that_asks(self):
        found = number.in_dialogs(dialog(("caller", "A table for two."), self.ASK))
        self.assertIn("SDU-01.2", reds(found)[0])

    def test_a_chat_and_a_call_without_a_number(self):
        self.assertEqual(reds(number.in_dialogs(dialog(self.ASK, ident="SDU-01(T)"))), [])
        for title in ("NO NUMBER ARRIVES · a web call", "A hidden number", "Llamada web: no llega el número"):
            found = number.in_dialogs(dialog(self.ASK, title=title))
            self.assertEqual(reds(found), [], title)
            self.assertIn("country code", found[0][1])
        self.assertEqual(number.in_dialogs(dialog(("agent", "What is your phone number, with the country code?"), title="A web call")), [])

    def test_a_line_that_never_brings_a_number(self):
        self.assertEqual(reds(number.in_dialogs(dialog(self.ASK), "R-12")), [])

    def test_the_dialog_without_a_number_is_missed(self):
        self.assertEqual([level for level, text in number.in_dialogs(dialog(OFFER)) if "G-21" in text], ["LOOK"])


class Contracts(unittest.TestCase):
    TOOL = {"native_tools": {"relay": {"schema": {"parameters": {"properties": {"phone_number": {}}}}}}}

    def step(self, text, **more):
        return {**self.TOOL, "scenarios": {"s": {"phases": [{"step": text}]}}, **more}

    def test_an_order_to_ask_without_looking(self):
        found = number.in_contract(self.step("Take the name. Then ask for their phone number."), {number.SWITCH: "True"})
        self.assertIn("scenarios.s.phases[0].step", reds(found)[0])

    def test_a_step_that_knows_both_cases(self):
        text = ("Ask in these words, with the last four digits of their number: may I use it for this booking? When there is no number (a web call), ask for the whole "
                "phone number with the country code.")
        self.assertEqual(number.in_contract(self.step(text)), [])

    def test_a_number_is_collected_and_nobody_says_how(self):
        self.assertEqual(len(reds(number.in_contract(self.TOOL))), 1)
        self.assertEqual(reds(number.in_contract(self.TOOL, {number.SWITCH: "True"})), [])
        self.assertEqual(len(reds(number.in_contract({"scenarios": {"s": {"phases": [{"step": "Take what is missing, in this order: the name; the phone number."}]}}}))), 1)

    def test_the_chat_side_and_the_condition_in_the_first_question(self):
        self.assertEqual(reds(number.in_contract(self.step({"voice": "Offer the number by its last four digits.", "chat": "Ask for their phone number."}))), [])
        ask = {"user_phone": {"ask": {"voice": [{"text": "If there is no number yet, ask for their phone number."}, {"text": "Ask once more for their phone number."}]}}}
        self.assertEqual(reds(number.in_contract({"fields": ask})), [])

    def test_an_agent_that_takes_no_number(self):
        self.assertEqual(number.in_contract({"scenarios": {"s": {"phases": [{"step": "Say the opening hours and the phone number of the business."}]}}}), [])

    def test_a_line_without_numbers_asks_with_the_country_code(self):
        self.assertEqual(number.in_contract(self.step("Ask for their phone number with the country code."), None, "R-12"), [])
        self.assertEqual([level for level, _ in number.in_contract(self.step("Ask for their phone number."), None, "R-12")], ["LOOK"])


class Sessions(unittest.TestCase):
    def test_mark_writes_true_or_false_and_never_the_number(self):
        rows = [{"id": "a", "persona": {"external_id": "+16505550142"}}, {"id": "b", "persona": {"external_id": "t-83f2-web", "contact_information": ""}},
                {"id": "c", "persona": {"is_deleted": True}}]
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            (folder / "sessions.json").write_text(json.dumps({"items": rows}))
            for name in "abc":
                (folder / (name + ".json")).write_text(json.dumps({"id": name, "messages": []}))
            tool = pathlib.Path(number.__file__)
            said = subprocess.run([sys.executable, str(tool), "mark", "sessions.json", "a.json", "b.json", "c.json"], cwd=folder, capture_output=True, text=True)
            self.assertEqual(said.stdout.strip(), "1 calls with a number, 1 without one, 1 unknown")
            saved = [json.loads((folder / (name + ".json")).read_text()) for name in "abc"]
        self.assertEqual([call.get("caller_id") for call in saved], [True, False, None])
        self.assertNotIn("6505550142", json.dumps(saved))


if __name__ == "__main__":
    unittest.main()

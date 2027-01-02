"""python3 -m unittest test_chat_check   (in this folder)"""
import copy
import unittest

import book_check
import chat_check as c
import health_check as h

LAYER = {"nouns": {"phone_confirm": {"voice": "read it back", "chat": "what they type is right"}},
         "scenarios": {"s": {"phases": [{"channels": ["voice"], "step": "Read the number back digit by digit."},
                                        {"channels": ["chat"], "step": "The number they type is right as it stands."}]}}}
CONTRACT = {"scenarios": {"s": {"phases": []}}, "platform_tools": {"tool_book": {"enabled": True}, "tool_transfer_call": {"enabled": True}},
            "native_tools": {"book": {"target": "tool_book", "commit": {"phrases": {"English": "I'm booking your table right now."}}}}}
CHAT = {"platform_tools": {"tool_transfer_call": {"enabled": False}}}
TEXTS = {"s": {"body": "The number they type is right as it stands."}}
SWITCH, ALL = h.CHAT_VERSION, ["newo_chat/chat"]


class ChatContract(unittest.TestCase):
    def found(self, layer=LAYER, chat=CHAT, texts=TEXTS, contract=CONTRACT, **how):
        return c.problems(layer, c.merged(contract, chat), texts, h.read_backs, **how)

    def test_a_chat_with_its_own_words_passes(self):
        self.assertEqual([], self.found(voice_texts=TEXTS, promised=True, greeting="Hi, this is Tess of Harbor Grill. How can I help?"))

    def test_what_belongs_to_a_call_is_found(self):
        flat = {"scenarios": {"s": {"phases": [{"step": "Read the number back digit by digit."}]}}}
        vague, text = copy.deepcopy(CONTRACT), copy.deepcopy(CONTRACT)
        vague["native_tools"]["book"]["commit"]["phrases"]["English"] = "Sure, one moment."
        text["native_tools"]["book"]["commit"]["phrases"]["English"] = "I'm texting you the link right now."
        rooms = dict(CONTRACT, scenarios={"s": {}, "t": {}}, native_tools={"note_intent": {"schema": {}}})
        for words, how in (
                ("does not say anywhere", {"layer": flat}),
                ("read a value back", {"layer": flat, "texts": {"s": {"body": "Read the number back digit by digit."}}}),
                ("tool_transfer_call is open", {"chat": {}}),
                ("does not name its action", {"contract": vague, "promised": True}),
                ("promises a text message", {"contract": text}),
                ("nouns.phone_confirm", {"layer": dict(LAYER, nouns={"phone_confirm": "read it back"})}),
                ("speaks of a call", {"greeting": "Thank you for calling Harbor Grill!"}),
                ("stays in the first of 2", {"contract": rooms, "native": True}),
                ("second booking", {"voice_texts": dict(TEXTS, s_second={})})):
            with self.subTest(words=words):
                self.assertTrue([t for level, t in self.found(**how) if level == "RED" and words in t], self.found(**how))
        self.assertEqual([], self.found(contract=text, sms=True))

    def test_an_order_not_to_do_it_is_no_mistake(self):
        for line in ("Do not repeat the number and never read it back.", "There is no number they are calling from.", "Never write \"stay on the line\"."):
            self.assertEqual([], self.found(texts={"s": {"body": line}}), line)


class HealthPoints(unittest.TestCase):
    def points(self, chat, every=ALL, **settings):
        health = h.Health({h.PRIVATE + "cv2_contract": CONTRACT, h.SET + "cv2_contract_org_layer": LAYER, h.PRIVATE + "cv2_scenario_texts": TEXTS, **settings},
                          {"all": every}, [], web_chat=chat)
        health.chat_version()
        return ["%s %s" % f for f in health.out]

    def test_the_requirements_and_the_switch_agree(self):
        on = {SWITCH: "True"}
        parts = dict(zip(h.CHAT_READS.values(), (CHAT, TEXTS, {"installed": True, "channel_versions": {"on": True}})))
        self.assertEqual([], self.points(False, **{SWITCH: "False"}))
        self.assertEqual([], self.points(True, **on, **parts))
        self.assertIn("RED H52", self.points(False, **on)[0])
        self.assertIn("RED H52", self.points(True, **{SWITCH: ""})[0])
        self.assertIn("RED H52", self.points(True, every=[], **{SWITCH: ""})[0])
        self.assertIn("LOOK H52", self.points(True)[0])  # the switch was not read
        self.assertIn("LOOK H53", self.points(True, **on)[0])  # what the chat reads was not read
        self.assertIn("RED H52", self.points(True, **on, **dict.fromkeys(parts, ""))[0])  # never installed
        self.assertIn("LOOK H52", self.points(None, **{SWITCH: ""})[0])
        self.assertEqual([], self.points(None, every=["newo_voice/x"], **{SWITCH: ""}))

    def test_no_chat_for_customers_needs_no_words_for_it(self):
        health = h.Health({h.PRIVATE + "cv2_contract": CONTRACT}, {"all": ALL}, [], web_chat=False)
        health.two_channels()
        health.chat_promises()
        self.assertEqual([], health.out)


class ChatDialogs(unittest.TestCase):
    CALLS = {"SDU-01": "A table\nMy number is 650 555 0122.", "SDA-01": "An account\nMy date of birth is May 2."}

    def said(self, channels, dialogs):
        fix, look = book_check.chat_dialogs(channels, dialogs)
        return " ".join(["FIX " + f for f in fix] + ["LOOK " + k for k in look])

    def test_what_the_channels_say(self):
        for text, wanted in (("Phone, web chat", True), ("Phone and chat on the website", True), ("Phone", False), ("Phone, SMS", False), ("Phone; no web chat", False),
                             ("Phone. Web chat: later", False), ("Phone now, chat in the next stage is not decided", True), ("", None)):
            self.assertIs(c.wants_chat(text), wanted, text)

    def test_a_chat_has_its_own_dialogs(self):
        self.assertIn("FIX \"Channels\" names a web chat", self.said("Phone, web chat", self.CALLS))
        some = dict(self.CALLS, **{"SDU-02(T)": "A table in the chat\nNora, 650 555 0122"})
        self.assertIn("FIX no (T) dialog in which the caller proves", self.said("Phone, web chat", some))
        self.assertEqual("", self.said("Phone, web chat", dict(some, **{"SDA-02(T)": "My date of birth is 05/02/1990"})))
        self.assertEqual("", self.said("Phone", self.CALLS))
        self.assertIn("LOOK there are (T) dialogs", self.said("Phone", some))
        self.assertIn("LOOK \"Channels\"", self.said("", self.CALLS))

    def test_the_sheet_is_read(self):
        rows = ["Sample Dialogs (2)", "", "Line ID", "SDU-01 · A table", "", "SDU-02 (t) · A table by chat"]
        cells = {(r, 1): (t, {}) for r, t in enumerate(rows, 1)}
        cells[5, 5], cells[7, 5] = ("650 555 0122", {}), ("typed", {})
        self.assertEqual({"SDU-01": "SDU-01 · A table\n650 555 0122", "SDU-02(T)": "SDU-02 (t) · A table by chat\ntyped"}, book_check.written_dialogs(cells))


if __name__ == "__main__":
    unittest.main()

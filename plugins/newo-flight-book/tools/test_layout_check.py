"""python3 -m unittest test_layout_check   (in the folder tools)"""
import json
import unittest

import layout_check as l

BLOCKS = {"role": {"text": "You are [[project_name]], the phone agent."}, "anti_jailbreak": {"text": "# About yourself\nAn AI assistant."},
          "speaking_style": {"attr": "style", "title": "Speaking style"}, "business_brief": {"module": "business_brief", "title": "In short"},
          "scenario_text": {"module": "scenario_text"}, "business_context": {"module": "business_context", "title": "Business information"},
          "faq": {"attr": "project_attributes_faq", "title": "Frequently asked questions"}, "working_schedule": {"module": "working_schedule", "title": "Opening hours"},
          "open_now": {"module": "open_now"}, "calendar": {"module": "calendar", "title": "Calendar"}, "turn_rules": {"text": "# Every turn\nShort."},
          "ivr_questions": {"module": "ivr_questions"}}
FULL = ["role", "anti_jailbreak", "speaking_style", "business_brief", "scenario_text", "faq", "working_schedule", "open_now", "calendar", "turn_rules"]


def agent(blocks=FULL, step="Ask which day.", tools=("check_table",), body="Ask which day.", **settings):
    contract = {"blocks": BLOCKS, "layouts": {"one": {"blocks": list(blocks)}}, "scenario_layouts": {"scenario_main": "one"}, "voice_tools": {"scenario_main": list(tools)},
                "scenarios": {"scenario_main": {"phases": [{"step": step}]}}, "native_tools": {"check_table": {}, "submit_booking": {}, "lookup_knowledge": {}}}
    return {l.PRIVATE + "cv2_contract": json.dumps(contract), l.PRIVATE + "cv2_scenario_texts": json.dumps({"scenario_main": {"title": "## Scenario: a table", "body": body}}),
            "style": "Warm.", "project_name": "Sam", "project_business_story": "A grill.", "project_attributes_faq": "Parking? Yes.", l.CALENDAR: "True", **settings}


def instruction(blocks=FULL, text="Ask which day.", **own):
    texts = {"role": "You are Sam, the phone agent.", "anti_jailbreak": "# About yourself\nAn AI assistant.", "speaking_style": "# Speaking style\n\nWarm.", "business_brief": "# In short\n\nA grill.",
             "scenario_text": "<ActiveScenarioFullText alt=''>\n## Scenario: a table\n%s</ActiveScenarioFullText>" % text, "faq": "# Frequently asked questions\n\nParking? Yes.",
             "working_schedule": "# Opening hours\n\n" + "Monday 10 to 22. " * 6, "calendar": "# Calendar\n\n" + "today Monday 2027-01-04 " * 6, "turn_rules": "# Every turn\nShort.",
             "business_context": "# Business information\n\n" + "Facts. " * 20, **own}
    return {"items": [{"data": {"arguments": [{"name": "instructions", "value": "\n\n".join(texts[b] for b in blocks if b in texts)}, {"name": "tools", "value": "[]" * 50}]}}]}


class LayoutCheck(unittest.TestCase):
    def found(self, settings, *answers, point=""):
        return ["%s %s" % f for f in l.Layouts(settings, answers=answers).run()[0] if point in f[1][:4]]

    def booking(self, **how):
        return agent(tools=("submit_booking",), **how)

    def test_a_short_complete_layout_is_silent(self):
        self.assertEqual([], self.found(self.booking(), instruction()))

    def test_the_limit_depends_on_the_kind(self):
        for tools, blocks, size, words in ((("submit_booking",), FULL, 15500, "the limit is 15,000"), (("submit_booking",), FULL, 13500, "better up to 13,000"), (("submit_booking",), FULL, 11000, ""),
                                           (("lookup_knowledge",), FULL, 12500, "the limit is 12,000"), ((), ["role", "speaking_style", "ivr_questions", "turn_rules"], 6500, "the limit is 6,000")):
            with self.subTest(words=words, size=size):
                long = {"scenario_text": {"text": "Step. " * (size // 6)}, "role": {"role": "You are Sam, the phone agent." + "x" * size}}["scenario_text" if "scenario_text" in blocks else "role"]
                lines = self.found(agent(blocks, tools=tools), instruction(blocks, **long), point="H49")
                self.assertEqual(bool(words), bool(lines), lines)
                self.assertIn(words, " ".join(lines))

    def test_the_longest_block_is_named(self):
        line = self.found(self.booking(), instruction(text="Step. " * 3000), point="H49")[0]
        self.assertIn("scenario_text 18,", line)
        self.assertIn("100 more for the tools", line)

    def test_above_the_limit_the_user_is_asked_and_nothing_is_blocked(self):
        faq = "# Frequently asked questions\n\n" + "Is there parking? Yes. " * 400
        line = self.found(self.booking(), instruction(text="Step. " * 1500, faq=faq), point="H49")[0]
        self.assertTrue(line.startswith("LOOK"), line)
        self.assertIn("ASK THE USER", line)
        self.assertIn("goes into the knowledge base: faq", line)
        self.assertIn("Shorten or split: scenario_text", line)
        self.assertNotIn("ASK THE USER", " ".join(self.found(self.booking(), instruction(text="Step. " * 2100), point="H49")))

    def test_without_a_call_it_is_an_estimate(self):
        found, left = l.Layouts(self.booking(body="x" * 20000)).run()
        self.assertEqual(1, left)
        self.assertIn("at least 20,", found[0][1])

    def test_the_faq_twice(self):
        faq = "Is there parking? Yes, behind the house. " * 12
        both = FULL + ["business_context"]
        self.assertIn("holds them as well", " ".join(self.found(self.booking(blocks=both, project_attributes_faq=faq), point="H50")))
        own = {l.PRIVATE + "business_context": "Only the address."}
        self.assertEqual([], self.found(self.booking(blocks=both, project_attributes_faq=faq, **own), point="H50"))
        line = "The kitchen takes the last order half an hour before we close, every day."
        self.assertIn("stand there twice", " ".join(self.found(self.booking(), instruction(faq="# Frequently asked questions\n%s\n%s" % (line, line)), point="H50")))

    def test_what_breaks_a_booking(self):
        for gone, words in (("calendar", "the calendar is not in the layout"), ("working_schedule", "opening hours are not in the layout"), ("scenario_text", "text of the scenario itself"), ("turn_rules", "rules for every turn")):
            with self.subTest(gone):
                self.assertIn(words, " ".join(f for f in self.found(self.booking(blocks=[b for b in FULL if b != gone]), point="H51") if f.startswith("RED")))
        self.assertIn("RED", self.found(self.booking(**{l.CALENDAR: "False"}), point="H51")[0])
        self.assertIn("came to the model empty", self.found(self.booking(), instruction(calendar="# Calendar\n"), point="H51")[0])

    def test_questions_need_no_calendar_but_a_source(self):
        less = [b for b in FULL if b not in ("calendar", "faq", "business_brief")]
        self.assertIn("RED H51  scenario_main: no facts", " ".join(self.found(agent(less, tools=()), point="H51")))
        self.assertNotIn("RED", " ".join(self.found(agent(less, tools=("lookup_knowledge",)), point="H51")))

    def test_a_menu_carries_nothing_else(self):
        self.assertIn("carries calendar, faq", self.found(agent(["role", "speaking_style", "ivr_questions", "calendar", "faq", "turn_rules"]), point="H50")[0])

    def test_a_scenario_without_a_layout(self):
        settings = self.booking()
        contract = json.loads(settings[l.PRIVATE + "cv2_contract"])
        contract["scenarios"]["scenario_move"] = {"phases": [{"step": "Ask for the new day."}]}
        settings[l.PRIVATE + "cv2_contract"] = json.dumps(contract)
        self.assertIn("RED H51  scenario_move: no layout belongs to it", " ".join(self.found(settings, point="H51")))

    def test_a_hole_in_a_sentence(self):
        self.assertIn("[[project_name]]", self.found(self.booking(project_name=" "), point="H51")[0])


if __name__ == "__main__":
    unittest.main()

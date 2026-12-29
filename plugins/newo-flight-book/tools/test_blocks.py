import json
import unittest

import blocks
from contract_forge import Contract

CONTRACT = {
    "scenarios": {"care": {"phases": [{"step": "Listen."}, {"native": "relay_message", "slot": "take_details", "step": "Take the details."}]},
                  "finish": {"phases": [{"step": "Say goodbye."}]}},
    "native_tools": {"relay_message": {"target": "tool_relay"}}, "platform_tools": {"tool_relay": {}, "tool_transfer_call": {"commit": {"phrases": {"English": "I'm connecting you with a co-worker now."}}}}, "fields": {}, "gates": {},
    "layouts": {"standard": {"blocks": ["role", "scenario_text", "turn_rules"]}, "unused": {"blocks": ["role"]}},
    "scenario_layouts": {"care": "standard", "finish": "standard"}}


def chosen(names=("phone", "message", "languages"), channel="voice", language="English", **facts):
    made = blocks.pick(list(names), channel, language)
    for name, block in made["blocks"].items():
        block["facts"] = {k: facts.get("%s_%s" % (name, k), "FACT") for k in block["facts"]}
    return made


class BlocksTest(unittest.TestCase):
    def test_every_block_is_complete(self):
        known = blocks.library()
        self.assertEqual(set(known["order"]), set(known) - {"order"})
        for channel in ("voice", "chat", "both"):
            made = chosen(known["order"], channel)
            text = blocks.text_of(made)
            self.assertNotRegex(text, r"\{\w+\}")
            self.assertLess(len(text), blocks.MOST * (2 if channel == "both" else 1))
        for name in known["order"]:
            self.assertTrue(known[name]["tests"], name)

    def test_the_two_that_are_always_in(self):
        self.assertEqual(list(chosen(["phone"])["blocks"]), ["one_question", "phone", "emergency"])

    def test_nothing_open_reaches_the_layer(self):
        with self.assertRaises(SystemExit) as stop:
            blocks.into_layer(blocks.pick(["phone"], "voice", "German"), Contract(CONTRACT), {})
        self.assertIn("emergency.number", str(stop.exception))
        self.assertIn("in German", str(stop.exception))

    def test_the_layer_keeps_the_steps_and_is_the_same_the_second_time(self):
        live = {"fields": {"company": {}}, "slots": {"care.take_details": [{"step": "Ask for the company."}, {"native": "relay_message", "step": "the template's"}]}}
        once, problems = blocks.into_layer(chosen(), Contract(CONTRACT), live)
        twice, _ = blocks.into_layer(chosen(), Contract(CONTRACT), once)
        self.assertEqual((problems, once), ([], twice))
        self.assertEqual(once["layouts"], {"standard": {"_merge": True, "blocks": ["role", "scenario_text", "usual_moments", "turn_rules"]}})
        self.assertEqual((once["slots"], once["fields"]), (live["slots"], live["fields"]))
        self.assertIn("MESSAGE FOR THE TEAM", once["blocks"]["usual_moments"]["text"])

    def test_a_transfer_starts_on_the_words_of_the_contract(self):
        pack = chosen(["transfer"])
        self.assertIn("I'm connecting you with a co-worker now.", blocks.text_of(pack))
        self.assertEqual(blocks.into_layer(pack, Contract(CONTRACT), {})[1], [])
        pack["blocks"]["transfer"]["phrases"]["go"] = "One moment, please."
        self.assertIn("word for word", blocks.into_layer(pack, Contract(CONTRACT), {})[1][0])
        self.assertEqual(blocks.wrong_commit({**pack, "channel": "chat"}, Contract(CONTRACT)), [])

    def test_a_transfer_requires_the_commit_for_the_agent_language(self):
        pack = chosen(["transfer"], language="Spanish")
        pack["blocks"]["transfer"]["phrases"]["go"] = "I'm connecting you with a co-worker now."
        self.assertTrue(blocks.wrong_commit(pack, Contract(CONTRACT)))
        self.assertTrue(blocks.wrong_commit(pack, Contract({})))

    def test_no_transfer_block_next_to_a_routing_directory(self):
        _, ask = blocks.wanted_settings(chosen(["transfer"]), {"project_attributes_setting_routing_directory": '[{"code": "sales"}]'})
        self.assertIn("leave this block out", " ".join(what for _, _, what in ask))

    def test_facts_that_are_also_settings(self):
        pack = chosen(["text_link", "languages"], text_link_kind="appointment", text_link_link="https://example.com/book", languages_others="Spanish, French")
        change = {idn: new for idn, _, new in blocks.wanted_settings(pack, {})[0]}
        self.assertEqual(change["project_attributes_general_appointment_url"], "https://example.com/book")
        self.assertEqual(json.loads(change["project_representative_agent_secondary_languages"]), ["Spanish", "French"])

    def test_an_empty_fact_leaves_no_trace(self):
        pack = chosen(languages_others="", message_answer="", message_about="")
        text = blocks.text_of(pack)
        self.assertNotIn("LANGUAGE.", text)
        self.assertNotIn("languages", " ".join(idn for idn, _, _ in blocks.wanted_settings(pack, {})[0]))
        self.assertIn("is enough: do not dig", text)
        self.assertIn("say so once. It failed", text)

    def test_the_conversations_fit_the_agent(self):
        ids = {c["id"] for c in blocks.tests(chosen(languages_others="", emergency_number="112"))}
        self.assertIn("B-SOS-1", ids)
        self.assertNotIn("B-LANG-1", ids)
        made = {c["id"]: c for c in blocks.tests(chosen(languages_others="Spanish", emergency_number="112"))}
        self.assertEqual(made["B-LANG-2"]["expect"][0], "112")
        json.dumps(list(made.values()))

    def test_check_finds_what_is_missing(self):
        pack = chosen(["phone", "message", "transfer"], emergency_number="911")
        self.assertGreater(len(blocks.check(pack, Contract(CONTRACT), {})), 4)
        layer, _ = blocks.into_layer(pack, Contract(CONTRACT), {})
        done = json.loads(json.dumps(CONTRACT))
        done["blocks"], done["layouts"]["standard"]["blocks"] = layer["blocks"], layer["layouts"]["standard"]["blocks"]
        settings = {"project_attributes_setting_transfer_call_enabled": "True", "project_attributes_setting_transfer_call_phone_numbers": "+16505550100",
                    "project_attributes_setting_emergency_services_number": "911"}
        self.assertEqual(blocks.check(pack, Contract(done), settings), [])


if __name__ == "__main__":
    unittest.main()

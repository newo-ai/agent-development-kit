import json
import unittest

import blocks
from contract_forge import Contract

CONTRACT = {
    "scenarios": {"care": {"phases": [{"step": "Listen."}, {"native": "relay_message", "slot": "take_details", "step": "Take the details."}]},
                  "finish": {"phases": [{"step": "Say goodbye."}]}},
    "native_tools": {"relay_message": {"target": "tool_relay"}}, "platform_tools": {"tool_relay": {}}, "fields": {}, "gates": {},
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
        self.assertIn("phone.who", str(stop.exception))
        self.assertIn("in German", str(stop.exception))

    def test_the_layer_keeps_the_tool_and_is_the_same_the_second_time(self):
        live = {"fields": {"company": {}}, "slots": {"care.take_details": [{"step": "Ask for the company."}, {"native": "relay_message", "step": "old"}]}}
        once, problems = blocks.into_layer(chosen(), Contract(CONTRACT), live)
        twice, _ = blocks.into_layer(chosen(), Contract(CONTRACT), once)
        self.assertEqual((problems, once), ([], twice))
        self.assertEqual(once["layouts"], {"standard": {"_merge": True, "blocks": ["role", "scenario_text", "usual_moments", "turn_rules"]}})
        steps = once["slots"]["care.take_details"]
        self.assertEqual((steps[0]["step"], steps[1]["native"], once["fields"]), ("Ask for the company.", "relay_message", {"company": {}}))
        self.assertIn("MESSAGE FOR THE TEAM", steps[1]["step"])

    def test_a_filled_slot_is_found_again(self):
        once, _ = blocks.into_layer(chosen(), Contract(CONTRACT), {})
        installed = json.loads(json.dumps(CONTRACT))
        installed["scenarios"]["care"]["phases"][1:] = once["slots"]["care.take_details"]
        self.assertEqual(blocks.into_layer(chosen(), Contract(installed), once), (once, []))

    def test_an_empty_fact_leaves_no_trace(self):
        text = blocks.text_of(chosen(languages_others="", languages_primary="English"))
        self.assertIn("LANGUAGE. Start in English. Another language:", text)
        step = blocks.fill(blocks.library()["message"]["step"], blocks.facts_of("message", chosen(message_answer="")))
        self.assertIn("say so once, and ask", step)

    def test_a_chat_reads_no_number_back(self):
        self.assertNotIn("say ALL its digits back", blocks.text_of(chosen(channel="chat")))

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
        done["scenarios"]["care"]["phases"][1:] = layer["slots"]["care.take_details"]
        settings = {"project_attributes_setting_transfer_call_enabled": "True", "project_attributes_setting_transfer_call_phone_numbers": "+16505550100",
                    "project_attributes_setting_emergency_services_number": "911"}
        self.assertEqual(blocks.check(pack, Contract(done), settings), [])


if __name__ == "__main__":
    unittest.main()

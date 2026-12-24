#!/usr/bin/env python3
"""Tests of contract_forge.py on invented dialogs and a small invented contract. Run: python3 test_contract_forge.py"""
import copy
import json
import os
import tempfile
import unittest

import contract_forge as forge


def dialog(name, title, *rows):
    out = [["%s · %s" % (name, title), "", "", "", "", "", "", "", "", "R-01"], ["Synthetic - covers R-01"]]
    for i, row in enumerate(rows, 1):
        who, text, fields, gates, scenario = (list(row) + ["", "", ""])[:5]
        out.append(["%s.%02d" % (name, i), "0", "1", who, text, "", fields, gates, scenario])
    return out


def sheet(*dialogs):
    return {"range": "'Sample Dialogs'!A1:J200", "values": [["Sample Dialogs"], ["Line ID"]] + [r for d in dialogs for r in d]}


# A new business customer asks for a call with a specialist.
REQUEST = dialog(
    "SDU-01", "HAPPY PATH · A new business customer asks for a call",
    ("Agent", "Example Repairs, how can I help you today?", "", "", "care"),
    ("Caller", "We would like a service contract for our office."),
    ("Agent", "What is your company called?"),
    ("Caller", "Harbor Studio."),
    ("Agent", "How many machines do you have?"),
    ("Caller", "Six."),
    ("Agent", "Who services them today?"),
    ("Caller", "I'd rather not say."),
    ("Agent", "And your name?"),
    ("Caller", "Dana Reed."),
    ("Agent", "I'm passing your message to the team right now."),
    ("Tool call", "relay_message(message='service contract', full_name='Dana Reed', company='Harbor Studio', machines='six', "
                  "current_provider='not given')", "company (required), machines (desired), current_provider (desired)"),
    ("Tool result", "ok"),
    ("Agent", "Done, a specialist will call you. Anything else?"))

# One caller, two people, two visits.
TWO = dialog(
    "SDU-02", "TWO PEOPLE · A parent books for both",
    ("Agent", "Example Clinic, how can I help?", "", "", "booking"),
    ("Caller", "Two visits please, one for me and one for my son."),
    ("Agent", "I have 9:00 and 11:00. Which would you like?"),
    ("Caller", "9:00 for me and 11:00 for him."),
    ("Agent", "What is your full name?"),
    ("Caller", "Olivia Reed."),
    ("Tool call", "book(person='Olivia Reed', slot='2027-01-07 09:00', phone='caller')"),
    ("Tool result", "booked"),
    ("Agent", "You are booked. Now your son: what is his full name?"),
    ("Caller", "Noah Reed."),
    ("Tool call", "book(person='Noah Reed', slot='2027-01-07 11:00', phone='caller')"),
    ("Tool result", "booked"),
    ("Agent", "Both are booked."))

CONTRACT = {
    "initial_scenario": "care",
    "fields": {
        "manager_message": {"kind": "collected", "requirement": "hard"}, "user_name": {"kind": "collected", "requirement": "hard"},
        "user_phone": {"kind": "collected", "requirement": "hard"}, "chosen_slot": {"kind": "collected", "requirement": "hard"},
        "agreed": {"kind": "collected", "requirement": "hard"},
        "fact_sent": {"kind": "fact"}, "fact_booked": {"kind": "fact"}},
    "gates": {
        "gate_relay_ready": {"reqs": ["manager_message", "user_name"]},
        "gate_booking_ready": {"reqs": ["user_name", "chosen_slot", "user_phone"]},
        "gate_booking_done": {"reqs": ["fact_booked"]}},
    "platform_tools": {
        "tool_relay": {"entry_gate": "gate_relay_ready", "produces": ["fact_sent"]},
        "tool_book": {"entry_gate": "gate_booking_ready", "produces": ["fact_booked"], "idempotency": "per_key",
                      "key_fields": ["chosen_slot", "user_name"], "consent_field": "agreed"}},
    "native_tools": {
        "relay_message": {"target": "tool_relay", "fields": {"message": "manager_message", "full_name": "user_name"},
                          "commit": {"phrases": {"English": "I'm passing your message to the team right now."}},
                          "schema": {"name": "relay_message", "parameters": {"type": "object", "properties": {"message": {"type": "string"}},
                                                                             "required": ["message"]}}},
        "book": {"target": "tool_book", "fields": {"person": "user_name", "slot": "chosen_slot", "phone": "user_phone"},
                 "commit": {"phrases": {"English": "I'm booking it right now."}}, "schema": {"name": "book"}}},
    "voice_tools": {"always": ["relay_message"]},
    "scenarios": {
        "care": {"phases": [{"step": "Help at once."}, {"slot": "details", "native": "relay_message", "step": "Take what is missing."}]},
        "booking": {"exit_gate": "gate_booking_done", "phases": [{"native": "book", "step": "Book it."}]}}}


def install(contract, layer):
    """What the platform does with a layer, as far as these tests need it."""
    out = copy.deepcopy(contract)
    for key, value in layer.items():
        if key == "slots":
            for place, steps in value.items():
                scenario, slot = place.split(".")
                phases = out["scenarios"][scenario]["phases"]
                at = next(i for i, p in enumerate(phases) if p.get("slot") == slot)
                phases[at:at + 1] = steps
        elif isinstance(value, dict):
            for name, item in value.items():
                old = out.setdefault(key, {}).get(name, {}) if item.get("_merge") else {}
                new = {k: v for k, v in item.items() if k != "_merge"}
                out[key][name] = {**old, **{k: {**old[k], **v} if isinstance(v, dict) and isinstance(old.get(k), dict) else v
                                            for k, v in new.items()}}
        else:
            out[key] = value
    return out


def texts(contract):
    out = {}
    for name, scenario in contract["scenarios"].items():
        lines = [p.get("step", "") for p in scenario["phases"]]
        lines += [contract["native_tools"][p["native"]]["commit"]["phrases"]["English"] for p in scenario["phases"] if p.get("native")]
        out[name] = {"body": "\n".join(lines)}
    return out


def decide(data, contract, **scenario_of):
    dialogs = forge.parse_dialogs(data)
    plan, notes = forge.read(dialogs, forge.Contract(contract))
    plan.update(decided=True, start="", questions_without_field=[], given={"user_phone": "caller ID", "manager_message": "the request"})
    for action in plan["actions"]:
        action["scenario"], action["slot"] = scenario_of[action["tool"]]
    for field in plan["fields"]:
        field["meaning"] = "What the caller says about it"
        field["question"] = "" if field["question"].startswith("<") else field["question"]
    return dialogs, plan, notes


def red(dialogs, plan, contract, layer=None, with_texts=False):
    found = forge.check(plan, forge.Contract(contract), dialogs, texts(contract) if with_texts else None, None, layer)
    return [text for level, text in found if level == "RED"]


class Fields(unittest.TestCase):
    def setUp(self):
        self.dialogs, self.plan, _ = decide(sheet(REQUEST), CONTRACT, relay_message=("care", "details"))
        provider = next(f for f in self.plan["fields"] if f["name"] == "current_provider")
        provider.update(level="asked", question="Who services them today?")  # refused in the dialog, so the script cannot tell the question

    def test_read_finds_fields_and_questions(self):
        fields = {f["name"]: f for f in self.plan["fields"]}
        self.assertEqual(fields["company"]["level"], "required")
        self.assertEqual(fields["company"]["question"], "What is your company called?")
        self.assertEqual(fields["machines"]["level"], "asked")
        self.assertEqual(fields["user_name"]["level"], "template")

    def test_new_fields_are_red_before_the_layer(self):
        self.assertTrue([t for t in red(self.dialogs, self.plan, CONTRACT) if "company" in t and "not a field" in t])

    def test_layer_makes_the_check_green_and_keeps_the_template_step(self):
        layer, problems = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        self.assertEqual(problems, [])
        self.assertEqual(layer["fields"]["company"]["requirement"], "hard")
        self.assertEqual(layer["fields"]["machines"]["requirement"], "soft")
        self.assertIn("manager_message", layer["gates"]["gate_relay_ready"]["reqs"])
        self.assertEqual(layer["slots"]["care.details"][-1]["native"], "relay_message")
        parameters = layer["native_tools"]["relay_message"]["schema"]["parameters"]
        self.assertIn("message", parameters["properties"])
        self.assertEqual(parameters["required"], ["message"])
        done = install(CONTRACT, layer)
        self.assertEqual(red(self.dialogs, self.plan, done, layer, True), [])

    def test_layer_can_be_built_again_on_its_own_result(self):
        layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        again, problems = forge.build_layer(self.plan, forge.Contract(install(CONTRACT, layer)), layer)
        self.assertEqual(problems, [])
        self.assertEqual(again["slots"], layer["slots"])
        self.assertEqual(again["fields"], layer["fields"])

    def test_a_field_one_purpose_needs_does_not_block_another(self):
        complaint = dialog("SDU-02", "COMPLAINT · A private person leaves a message", ("Caller", "Tell them the repair was bad. Ann Lee."),
                           ("Tool call", "relay_message(message='repair was bad', full_name='Ann Lee')"), ("Tool result", "ok"))
        dialogs = forge.parse_dialogs(sheet(REQUEST, complaint))
        layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        self.assertTrue([t for t in red(dialogs, self.plan, install(CONTRACT, layer)) if "SDU-02" in t and "company" in t])
        contract = copy.deepcopy(CONTRACT)
        contract["fields"]["wants_quote"] = {"kind": "signal"}
        for field in self.plan["fields"]:
            if field["level"] in ("required", "asked"):
                field["only_when"] = {"signal": "wants_quote", "says": "the caller asks for a quote"}
        layer, problems = forge.build_layer(self.plan, forge.Contract(contract), {})
        self.assertEqual(problems, [])
        done = install(contract, layer)
        self.assertEqual(red(dialogs, self.plan, done, layer, True), [])
        self.assertEqual(forge.Contract(done).missing("gate_relay_ready", {"manager_message": "x", "user_name": "y", "wants_quote": "true"}),
                         ["company", "!wants_quote", "machines", "!wants_quote", "current_provider", "!wants_quote"])

    def test_field_outside_every_gate_is_red(self):
        layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        layer["gates"]["gate_relay_ready"]["reqs"].remove("machines")
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer)) if "machines" in t and "in no gate" in t])

    def test_lost_template_step_is_red(self):
        layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        layer["slots"]["care.details"].pop()
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer), layer, True) if "commit phrase" in t])

    def test_undecided_plan_is_refused(self):
        plan, _ = forge.read(self.dialogs, forge.Contract(CONTRACT))
        with self.assertRaises(SystemExit):
            forge.build_layer(plan, forge.Contract(CONTRACT), {})


class Repeats(unittest.TestCase):
    def setUp(self):
        self.dialogs, self.plan, self.notes = decide(sheet(TWO), CONTRACT, book=("booking", ""))

    def loop(self):
        repeat = self.plan["repeats"][0]
        repeat.update(handling="loop", unit="person", pending="people_left")
        return repeat

    def test_read_sees_the_second_person_and_the_early_time(self):
        self.assertTrue([n for n in self.notes if "runs 2 times" in n])
        self.assertTrue([n for n in self.notes if "is said before the first" in n])

    def test_repeat_without_a_reset_is_red(self):
        repeat = self.loop()
        repeat["clear"] = ["user_name", "chosen_slot"]
        found = red(self.dialogs, self.plan, CONTRACT)
        self.assertTrue([t for t in found if "nothing forgets" in t])
        self.assertTrue([t for t in found if "still true from the first time" in t])

    def test_loop_builds_the_reset(self):
        repeat = self.loop()
        repeat.update(clear=["user_name", "chosen_slot"], keep=["user_phone"])
        layer, problems = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        self.assertTrue([p for p in problems if p.startswith("BY HAND")])
        self.assertEqual(layer["fields"]["next_person"]["clears"], ["fact_booked", "user_name", "chosen_slot", "agreed"])
        self.assertEqual(red(self.dialogs, self.plan, install(CONTRACT, layer), layer), [])

    def test_reset_set_by_a_tool_call_is_red(self):
        repeat = self.loop()
        repeat.update(clear=["user_name", "chosen_slot"], keep=["user_phone"])
        layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        layer["native_tools"] = {**layer.get("native_tools", {}), "next_one": {"implies": {"next_person": "true"}}}
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer)) if "clears nothing" in t])

    def test_message_for_the_rest_needs_no_reset(self):
        self.loop()["handling"] = "message"
        self.assertFalse([t for t in red(self.dialogs, self.plan, CONTRACT) if "nothing forgets" in t])


class Layer(unittest.TestCase):
    def test_keys_the_install_does_not_read(self):
        layer = {"voice_tools": {"always": ["x"]}, "scenarios": {"care": {"_merge": True, "extra_steps": ["Never quote a price"]}}}
        found = " ".join(forge.unread_keys(layer))
        self.assertIn("voice_tools", found)
        self.assertIn("scenarios.care.extra_steps", found)
        self.assertEqual(forge.unread_keys({"voice_tools": [{"enabled_when": {}, "value": {}}], "initial_scenario": "care"}), [])

    def test_order_of_silence_and_example_digits(self):
        plan = {"decided": True}
        layer = {"fields": {"user_phone": {"ask": [{"text": "For example 650 555 0142"}]}}, "standing_rules": ["Stay silent until it answers"]}
        found = " ".join(t for _, t in forge.check(plan, forge.Contract(CONTRACT), [], None, None, layer))
        self.assertIn("orders silence", found)
        self.assertIn("digits of an example", found)

    def test_impossible_numbers(self):
        def row(text):
            return {"text": text, "hidden": ""}
        self.assertEqual(len(forge.bad_phones(row("caller ID +1 555 01xx"))), 1)
        self.assertEqual(len(forge.bad_phones(row("+1 555 010 0142"))), 1)
        self.assertEqual(forge.bad_phones(row("+1 650 555 0142 on 2027-01-07 at 09:00")), [])

    def test_attribute_answer_is_unwrapped(self):
        self.assertEqual(forge.parse_call("book(person='A B', n=2); ok=true"), ("book", {"person": "A B", "n": "2", "ok": "true"}))

    def loaded(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "contract.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(data, handle)
            return forge.load(path)

    def test_a_connector_answer_is_read_as_the_app_saved_it(self):
        attribute = {"idn": "x", "value": json.dumps({"fields": {}})}
        self.assertEqual(self.loaded(attribute), {"fields": {}})
        self.assertEqual(self.loaded([{"type": "text", "text": json.dumps(attribute)}]), {"fields": {}})

    def test_a_hidden_value_is_named(self):
        with self.assertRaises(SystemExit) as stop:
            self.loaded({"idn": "x", "value": "***"})
        self.assertIn("Newo MCP", str(stop.exception))


if __name__ == "__main__":
    unittest.main()

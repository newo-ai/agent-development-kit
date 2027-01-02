#!/usr/bin/env python3
"""Tests of contract_forge.py on invented dialogs and a small invented contract. Run: python3 test_contract_forge.py"""
import copy
import json
import os
import pathlib
import subprocess
import sys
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
    ("Agent", "I'm booking it right now."),
    ("Tool call", "book(person='Olivia Reed', slot='2027-01-07 09:00', phone='caller')"),
    ("Tool result", "booked"),
    ("Agent", "You are booked. Now your son: what is his full name?"),
    ("Caller", "Noah Reed."),
    ("Agent", "I'm booking it right now."),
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
        "tool_relay": {"enabled": True, "scope": "global", "entry_gate": "gate_relay_ready", "produces": ["fact_sent"]},
        "tool_book": {"enabled": True, "scope": ["booking"], "entry_gate": "gate_booking_ready", "produces": ["fact_booked"], "idempotency": "per_key",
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
        "booking": {"exit_gate": "gate_booking_done", "phases": [{"native": "book", "tool": "tool_book", "step": "Book it."}]}}}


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
    for name, scenario in out["scenarios"].items():
        marker = scenario.pop("repeat_once", None)
        if marker:
            second_record(out, name, marker)
    return out


def second_record(contract, scenario, marker):
    """What the install makes of `repeat_once`, for the one action of these tests: copies of the fields, the gate and the tool."""
    own = {f: f + "_second" for f in ("user_name", "chosen_slot", "user_phone", "agreed", "fact_booked") if f not in marker["shared"]}
    for field, copied in own.items():
        contract["fields"][copied] = dict(contract["fields"][field])
    contract["gates"]["gate_booking_ready_second"] = {
        "reqs": [own.get(r, r) for r in contract["gates"]["gate_booking_ready"]["reqs"]]}
    contract["platform_tools"]["tool_book_second"] = {
        **contract["platform_tools"]["tool_book"], "entry_gate": "gate_booking_ready_second", "produces": ["fact_booked_second"]}
    contract["second_records"] = [{
        "scenario": scenario, "second": scenario + "_second", "after": marker["after"], "after_second": marker["after"] + "_second",
        "fields": own, "tools": {"tool_book": "tool_book_second"}, "native": {"book": "book_second"}, "subject": marker["subject"]}]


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

    def test_a_call_that_asks_for_the_number_it_came_from(self):
        ask = ["SDU-09.1", "", "", "Agent", "What is your phone number?"]
        phone, web = ([["SDU-09 · %s" % title], ask] for title in ("HAPPY PATH · a call back", "NO NUMBER ARRIVES · a web call"))
        told = lambda rows: [t for t in red(forge.parse_dialogs(sheet(REQUEST, rows)), self.plan, CONTRACT) if "the call brings it along" in t]
        self.assertIn("SDU-09.1", told(phone)[0])
        self.assertEqual(told(web), [])
        self.assertTrue([n for n in forge.read(forge.parse_dialogs(sheet(phone)), forge.Contract(CONTRACT))[1] if "SDU-09.1" in n and "phone number" in n])
        self.plan["no_caller_id"] = "R-12"
        self.assertEqual(told(phone), [])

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
                           ("Agent", "I'm passing your message to the team right now."),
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

    def second(self):
        repeat = self.plan["repeats"][0]
        repeat.update(handling="second", unit="visit", applies_when="A visit is booked and the caller wants another one.",
                      step="The first visit stays. Ask who the second one is for.", third_say="I pass this one to the team.")
        return repeat

    def layer(self, contract=CONTRACT):
        return forge.build_layer(self.plan, forge.Contract(contract), {})

    def test_read_sees_the_second_person_and_the_early_time(self):
        self.assertTrue([n for n in self.notes if "runs 2 times" in n])
        self.assertTrue([n for n in self.notes if "is said before the first" in n])
        repeat = self.plan["repeats"][0]
        self.assertEqual((repeat["subject"], repeat["shared"]), (["user_name"], ["user_phone"]))

    def test_one_record_is_red(self):
        self.second()
        found = red(self.dialogs, self.plan, CONTRACT)
        self.assertTrue([t for t in found if "holds no second visit" in t])
        self.assertTrue([t for t in found if "still true from the first time" in t])

    def test_second_builds_the_marker_and_the_check_is_green(self):
        self.second()
        layer, problems = self.layer()
        self.assertEqual(problems, [])
        marker = layer["scenarios"]["booking"]["repeat_once"]
        self.assertEqual((marker["after"], marker["shared"], marker["subject"]), ("fact_booked", ["user_phone"], ["user_name"]))
        self.assertEqual(marker["third"]["role"], "relay")
        self.assertNotIn("fields", layer)  # nothing is written by hand for the second one
        self.assertEqual(forge.unread_keys(layer), [])
        done = install(CONTRACT, layer)
        self.assertEqual(red(self.dialogs, self.plan, done, layer), [])
        again, problems = forge.build_layer(self.plan, forge.Contract(done), layer)
        self.assertEqual((again, problems), (layer, []))

    def test_a_value_shared_by_mistake_is_red(self):
        self.second().update(shared=["user_phone", "user_name"])
        layer, _ = self.layer()
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer), layer) if "the first one's place" in t])

    def several(self, *calls_of_dialogs):
        """Each dialog: the two sets of arguments of its two bookings."""
        rows = [dialog("SDU-%02d" % i, "TWO VISITS", *(row for args in calls for row in (
            ("Agent", "Whose visit is it, and when?"), ("Tool call", "book(%s)" % args), ("Tool result", "booked"))))
            for i, calls in enumerate(calls_of_dialogs, 1)]
        self.dialogs, self.plan, self.notes = decide(sheet(*rows), CONTRACT, book=("booking", ""))
        return self.plan["repeats"][0]

    TWO_DAYS = ("person='Olivia Reed', slot='2027-01-07 09:00', phone='caller'", "person='Olivia Reed', slot='2027-01-08 11:00', phone='caller'")
    TWO_PEOPLE = ("person='Olivia Reed', slot='2027-01-07 09:00', phone='caller'", "person='Noah Reed', slot='2027-01-07 11:00', phone='caller'")
    NO_PHONE = ("person='Olivia Reed', slot='2027-01-07 09:00', phone='caller'", "person='Noah Reed', slot='2027-01-07 11:00'")

    def test_every_dialog_counts_for_the_plan_in_any_order(self):
        for order in ((self.TWO_DAYS, self.TWO_PEOPLE), (self.TWO_PEOPLE, self.TWO_DAYS)):
            repeat = self.several(*order)
            self.assertEqual((repeat["differs"], repeat["subject"], repeat["shared"], repeat["seen_in"]),
                             (["user_name", "chosen_slot"], ["user_name"], ["user_phone"], ["SDU-01", "SDU-02"]))

    def test_a_value_left_out_once_stays_shared(self):
        for order in ((self.TWO_PEOPLE, self.NO_PHONE), (self.NO_PHONE, self.TWO_PEOPLE)):
            repeat = self.several(*order)
            self.assertEqual((repeat["subject"], repeat["shared"]), (["user_name"], ["user_phone"]))

    def test_an_old_plan_that_shares_the_name_of_two_people_is_red(self):
        self.several(self.TWO_DAYS, self.TWO_PEOPLE)
        self.second().update(differs=["chosen_slot"], subject=["user_name"], shared=["user_name", "user_phone"])  # read by 3.14.0
        layer, _ = self.layer()
        found = red(self.dialogs, self.plan, install(CONTRACT, layer), layer)
        self.assertTrue([t for t in found if "user_name of the second visit goes into the first one's place" in t], found)

    def test_one_person_on_two_days_may_share_the_name(self):
        self.several(self.TWO_DAYS)
        self.second()["subject"] = ["user_name"]  # the platform tells the two apart by the time
        self.assertEqual(self.plan["repeats"][0]["shared"], ["user_name", "user_phone"])
        layer, _ = self.layer()
        self.assertEqual(red(self.dialogs, self.plan, install(CONTRACT, layer), layer), [])

    def test_nothing_in_common_is_a_valid_answer(self):
        self.second()["shared"] = []
        self.assertEqual(forge.plan_errors(self.plan), [])
        del self.plan["repeats"][0]["shared"]
        self.assertTrue([e for e in forge.plan_errors(self.plan) if "has no \"shared\"" in e])

    def test_a_value_of_the_call_that_is_not_shared_is_shown(self):
        self.second()["shared"] = []
        layer, _ = self.layer()
        found = forge.check(self.plan, forge.Contract(install(CONTRACT, layer)), self.dialogs, None, None, layer)
        self.assertTrue([text for level, text in found if level == "LOOK" and "takes user_phone anew" in text])

    def test_a_plan_that_changes_to_message_takes_the_marker_out(self):
        self.second()
        first, _ = self.layer()
        done = install(CONTRACT, first)
        self.plan["repeats"][0]["handling"] = "message"
        self.assertTrue([t for t in red(self.dialogs, self.plan, done, first) if "still marks booking" in t])
        layer, _ = forge.build_layer(self.plan, forge.Contract(done), first)
        self.assertNotIn("scenarios", layer)
        self.assertIn("repeat_once", first["scenarios"]["booking"])  # the live layer itself is not touched
        first["scenarios"]["booking"]["title"] = "Visits"  # written by hand: stays
        layer, _ = forge.build_layer(self.plan, forge.Contract(done), first)
        self.assertEqual(layer["scenarios"]["booking"], {"_merge": True, "title": "Visits"})

    def test_an_agent_that_only_takes_requests_cannot_do_it_twice(self):
        self.second()
        contract = copy.deepcopy(CONTRACT)
        contract["platform_tools"]["tool_book"]["enabled"] = False
        layer, problems = self.layer(contract)
        self.assertTrue([p for p in problems if "cannot run a second time" in p])
        self.assertNotIn("scenarios", layer)

    def test_a_third_request_is_red(self):
        third = copy.deepcopy(TWO)
        third += dialog("SDU-02", "", ("Caller", "And one for my wife, Ida Reed."),
                        ("Agent", "I'm booking it right now."),
                        ("Tool call", "book(person='Ida Reed', slot='2027-01-07 12:00', phone='caller')"), ("Tool result", "booked"))[2:]
        self.dialogs, self.plan, notes = decide(sheet(third), CONTRACT, book=("booking", ""))
        self.assertTrue([n for n in notes if "succeeds 3 times" in n])
        self.second()
        layer, _ = self.layer()
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer), layer) if "a third book" in t])

    def test_the_old_reset_is_refused(self):
        self.second()["handling"] = "loop"
        self.assertTrue([e for e in forge.plan_errors(self.plan) if "failed on live calls" in e])
        self.second()
        self.assertEqual(forge.plan_errors(self.plan), [])
        layer, _ = self.layer()
        layer["fields"] = {"next_person": {"kind": "signal", "clears": ["fact_booked", "user_name"]}}
        self.assertTrue([t for t in red(self.dialogs, self.plan, install(CONTRACT, layer), layer) if "This reset failed" in t])

    def test_message_for_the_rest_needs_no_second_record(self):
        self.second()["handling"] = "message"
        self.assertFalse([t for t in red(self.dialogs, self.plan, CONTRACT) if "holds no second" in t])


class Waiting(unittest.TestCase):
    def test_a_tool_waits_on_purpose_only_with_both_signs(self):
        reason = {"silent": "the pause belongs to the caller"}
        self.assertTrue(forge.waits_on_purpose({"schema": {"behavior": "BLOCKING"}, "commit": reason}))
        for tool in (None, {}, {"commit": reason}, {"schema": {"behavior": "BLOCKING"}}, {"schema": {"behavior": "BLOCKING"}, "commit": {"silent": True}},
                     {"schema": {"behavior": "NON_BLOCKING"}, "commit": reason}):
            self.assertFalse(forge.waits_on_purpose(tool), tool)


class Layer(unittest.TestCase):
    def test_keys_the_install_does_not_read(self):
        layer = {"voice_tools": {"always": ["x"]}, "scenarios": {"care": {"_merge": True, "extra_steps": ["Never quote a price"]}}}
        found = " ".join(forge.unread_keys(layer))
        self.assertIn("voice_tools", found)
        self.assertIn("scenarios.care.extra_steps", found)
        self.assertEqual(forge.unread_keys({"voice_tools": [{"enabled_when": {}, "value": {}}], "initial_scenario": "care"}), [])

    def test_a_parameter_of_the_plan_goes_into_nouns(self):
        contract = forge.Contract(CONTRACT)
        plan = {"decided": True, "actions": [], "fields": [], "parameters": [{"name": "late_minutes", "value": "15"}, {"name": "fact", "value": "$5"}]}
        self.assertEqual([], forge.plan_errors(plan))
        layer, problems = forge.build_layer(plan, contract, {})
        self.assertEqual(({"late_minutes": "15"}, []), (layer["nouns"], problems))
        self.assertIn("BY HAND", forge.build_layer(plan, contract, {"nouns": {"late_minutes": "20"}})[1][0])
        self.assertTrue(any("does not stand in" in t for _, t in forge.check(plan, contract, [], None, None, {"nouns": {"late_minutes": "20"}})))
        self.assertTrue(forge.plan_errors({**plan, "parameters": [{"name": "Late Minutes", "value": "15"}]}))
        self.assertTrue(forge.undecided({**plan, "parameters": [{"name": "<a name>", "value": "15"}]}))

    def test_order_of_silence_and_example_digits(self):
        plan = {"decided": True}
        layer = {"fields": {"user_phone": {"ask": [{"text": "For example 650 555 0142"}]}}, "standing_rules": ["Stay silent until it answers"]}
        found = " ".join(t for _, t in forge.check(plan, forge.Contract(CONTRACT), [], None, None, layer))
        self.assertIn("orders silence", found)
        self.assertIn("digits of an example", found)

    def test_a_value_that_the_platform_drops_is_red(self):
        def found(text):
            layer = {"fields": {"insurance": {"description": text}}}
            return " ".join(t for _, t in forge.check({"decided": True}, forge.Contract(CONTRACT), [], None, None, layer))
        self.assertIn('orders the value "none"', found('No insurance is an answer: write "none".'))
        self.assertNotIn("orders the value", found('No insurance is an answer: write "has no insurance", never a single word like none.'))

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

    def test_an_answer_of_get_agent_contract_is_read_and_a_cut_one_refused(self):
        answer = {"part": "contract", "body": json.dumps({"fields": {}}), "offset": 0, "total_chars": 14, "next_offset": None, "organization_id": "o"}
        self.assertEqual(self.loaded(answer), {"fields": {}})
        for cut in ({"next_offset": 700}, {"offset": 700}):
            with self.assertRaises(SystemExit) as stop:
                self.loaded({**answer, **cut})
            self.assertIn("max_chars", str(stop.exception))

    def test_a_hidden_value_is_named(self):
        with self.assertRaises(SystemExit) as stop:
            self.loaded({"idn": "x", "value": "***"})
        self.assertIn("get_agent_contract", str(stop.exception))


class FalseGreen(unittest.TestCase):
    """Conditions that must not be reported as fine."""

    def setUp(self):
        self.dialogs, self.plan, _ = decide(sheet(REQUEST), CONTRACT, relay_message=("care", "details"))
        next(f for f in self.plan["fields"] if f["name"] == "current_provider").update(level="asked", question="Who services them today?")
        self.layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        self.done = install(CONTRACT, self.layer)

    def found(self, contract=None, dialogs=None, **more):
        return " | ".join(red(dialogs or self.dialogs, self.plan, contract or self.done, **more))

    def test_a_tool_the_platform_never_starts(self):
        self.assertEqual(self.found(), "")
        for change, text in (({"enabled": False}, "not enabled"), ({"scope": ["booking"]}, "its scope")):
            contract = copy.deepcopy(self.done)
            contract["platform_tools"]["tool_relay"].update(change)
            self.assertIn(text, self.found(contract))
        contract = copy.deepcopy(self.done)
        del contract["platform_tools"]["tool_relay"]
        self.assertIn("its target tool_relay is not in the contract", self.found(contract))

    def test_a_plan_older_than_the_dialogs(self):
        for call, text in (("book(person='Ann Lee')", "book is called in the dialogs"), ("invented(x='1')", "no tool invented"),
                           ("[contract fields]", "is not a tool"), ("relay_message(message='x', full_name='Ann', budget='low')", "gives budget")):
            more = dialog("SDU-02", "NEW", ("Caller", "Ann Lee."), ("Tool call", call), ("Tool result", "ok"))
            self.assertIn(text, self.found(dialogs=forge.parse_dialogs(sheet(REQUEST, more))))
        self.assertIn("nothing was compared", self.found(dialogs=forge.parse_dialogs(sheet(dialog("SDU-01", "LINES ONLY", ("Agent", "Hello."))))))

    def test_required_means_only_a_value_opens_the_gate(self):
        contract = copy.deepcopy(self.done)
        contract["fields"]["company"]["requirement"] = "soft"
        self.assertIn("a refusal opens the gate", self.found(contract))
        contract = copy.deepcopy(self.done)
        contract["gates"]["gate_relay_ready"]["reqs"].remove("company")
        contract["gates"]["gate_relay_ready"]["reqs"].append("gate_either")
        contract["gates"]["gate_either"] = {"reqs": ["company", "machines"], "open_when": "any"}
        self.assertIn("can run without it", self.found(contract))

    def test_asked_does_not_stand_in_consumes_required(self):
        contract = copy.deepcopy(self.done)
        contract["platform_tools"]["tool_relay"]["consumes_required"] = ["machines"]
        self.assertIn("takes no refusal", self.found(contract))

    def test_texts_are_found_by_key_and_missed_when_absent(self):
        contract = copy.deepcopy(self.done)
        filed = {"canvas_care": {**texts(contract)["care"], "key": "care"}}
        run = forge.check(self.plan, forge.Contract(contract), self.dialogs, filed, None, None)
        self.assertEqual([t for level, t in run if level == "RED"], [])
        filed["canvas_care"]["body"] = "Something else"
        run = forge.check(self.plan, forge.Contract(contract), self.dialogs, filed, None, None)
        self.assertTrue([t for _, t in run if "commit phrase is not in the text" in t])
        run = forge.check(self.plan, forge.Contract(contract), self.dialogs, {"other": {"body": "x"}}, None, None)
        self.assertTrue([t for _, t in run if "no text of care" in t])

    def test_a_third_person_after_a_retry_is_a_repeat(self):
        def repeats(*calls):
            rows = [row for args, result in calls for row in (("Tool call", "book(person='%s')" % args), ("Tool result", result))]
            return list(forge.repeats_of(forge.parse_dialogs(sheet(dialog("SDU-01", "BOOK", *rows)))[0]))
        self.assertEqual(repeats(("Ann", "refused"), ("Ann", "booked")), [])
        self.assertEqual(repeats(("Ann", "booked"), ("Ann", "booked")), [])
        self.assertEqual(len(repeats(("Ann", "failed"), ("Ann", "booked"), ("Ben", "booked"))), 1)
        self.assertEqual(len(repeats(("Ann", "booked"), ("Ann", "booked"), ("Ben", "booked"))), 1)

    def test_an_action_is_not_taken_for_a_lookup(self):
        for name in ("checkout_order", "waitlist_add", "budget_offer", "update_status"):
            self.assertFalse(forge.LOOKUP.search(name), name)
        for name in ("check_availability", "lookup_knowledge", "get_order", "order_status", "checkAvailability"):
            self.assertTrue(forge.LOOKUP.search(name), name)

    def test_a_tool_that_runs_once_drops_the_second_request(self):
        contract = copy.deepcopy(self.done)
        contract["platform_tools"]["tool_relay"].update(idempotency="once", produces=[])
        two = dialog("SDU-02", "TWO", *[row for name in ("Ann", "Ben") for row in (
            ("Tool call", "relay_message(message='x', full_name='%s', company='A', machines='1', current_provider='B')" % name), ("Tool result", "ok"))])
        self.assertIn("the second request is dropped", self.found(contract, forge.parse_dialogs(sheet(two))))

    def test_slips_in_the_plan_are_named(self):
        self.assertEqual(forge.plan_errors(self.plan), [])
        for key, change in (("fields", {"level": "Required"}), ("fields", {"action": "relay"}), ("actions", {"kind": "Action"}),
                            ("actions", {"scenario": ""})):
            plan = copy.deepcopy(self.plan)
            plan[key][0].update(change)
            self.assertTrue(forge.plan_errors(plan), change)
        plan = copy.deepcopy(self.plan)
        del plan["fields"][0]["level"]
        self.assertTrue(forge.plan_errors(plan))


class LayerKeeps(unittest.TestCase):
    """What an earlier layer holds is not lost when it is built again."""

    def setUp(self):
        self.dialogs, self.plan, _ = decide(sheet(REQUEST), CONTRACT, relay_message=("care", "details"))
        self.layer, _ = forge.build_layer(self.plan, forge.Contract(CONTRACT), {})
        self.done = forge.Contract(install(CONTRACT, self.layer))

    def test_a_step_written_by_hand_stays(self):
        self.layer["slots"]["care.details"].insert(0, {"step": "Written by hand"})
        again, _ = forge.build_layer(self.plan, self.done, self.layer)
        self.assertIn({"step": "Written by hand"}, again["slots"]["care.details"])
        self.assertEqual(again["slots"]["care.details"][-1]["native"], "relay_message")

    def test_a_question_that_would_go_is_named(self):
        next(f for f in self.plan["fields"] if f["name"] == "machines")["level"] = "template"
        _, problems = forge.build_layer(self.plan, self.done, self.layer)
        self.assertTrue([p for p in problems if "How many machines do you have?" in p])

    def test_a_changed_field_follows_the_plan(self):
        next(f for f in self.plan["fields"] if f["name"] == "company").update(level="asked", question="Which company?")
        again, _ = forge.build_layer(self.plan, self.done, self.layer)
        self.assertEqual(again["fields"]["company"]["requirement"], "soft")
        self.assertIn("Which company?", again["fields"]["company"]["ask"][0]["text"])

    def test_read_knows_the_fields_of_the_account(self):
        plan, _ = forge.read(self.dialogs, self.done, self.layer)
        levels = {f["name"]: f["level"] for f in plan["fields"]}
        self.assertEqual((levels["company"], levels["machines"], levels["user_name"]), ("required", "asked", "template"))

    def test_a_gate_the_account_replaced_stays_replaced(self):
        live = {"gates": {"gate_relay_ready": {"reqs": ["manager_message"], "note": "own"}}}
        again, _ = forge.build_layer(self.plan, forge.Contract(install(CONTRACT, live)), live)
        self.assertEqual(again["gates"]["gate_relay_ready"], {"reqs": ["manager_message", "company", "machines"], "note": "own"})

    def test_two_actions_do_not_share_a_slot_silently(self):
        contract = copy.deepcopy(CONTRACT)
        contract["native_tools"]["second"] = {**copy.deepcopy(CONTRACT["native_tools"]["relay_message"]), "target": "tool_second"}
        contract["platform_tools"]["tool_second"] = {"entry_gate": "gate_relay_ready"}
        self.plan["actions"].append({**self.plan["actions"][0], "tool": "second"})
        self.plan["fields"].append({"name": "city", "level": "asked", "action": "second", "question": "Which city?", "meaning": "City"})
        layer, problems = forge.build_layer(self.plan, forge.Contract(contract), {})
        self.assertTrue([p for p in problems if "already fills the slot" in p])
        self.assertIn("What is your company called?", json.dumps(layer["slots"]))


class Reading(unittest.TestCase):
    def test_the_translation_is_not_the_question(self):
        rows = dialog("SDU-01", "FELIZ", ("Agent", "¿Cómo se llama su empresa? (What is your company called?)"), ("Caller", "Estudio Puerto."),
                      ("Agent", "I'm passing your message to the team right now."),
                      ("Tool call", "relay_message(company='Estudio Puerto')"))
        plan, _ = forge.read(forge.parse_dialogs(sheet(rows)), forge.Contract(CONTRACT))
        self.assertEqual(plan["fields"][0]["question"], "¿Cómo se llama su empresa?")

    def test_a_dialog_without_its_title_is_not_added_to_the_one_before(self):
        lost = dialog("SDU-02", "LOST", ("Agent", "Hello."))[2:]
        with self.assertRaises(SystemExit) as stop:
            forge.parse_dialogs(sheet(REQUEST, lost))
        self.assertIn("SDU-02", str(stop.exception))
        out = dialog("SDU-03(out)", "CALL", ("Agent", "Hello."))
        out[2][0] = "SDU-03.01"
        self.assertEqual(len(forge.parse_dialogs(sheet(out))[0]["rows"]), 1)

    def test_an_order_number_or_a_foreign_number_is_no_mistake(self):
        for text in ("My order is 1234567890", "+49 1512345678"):
            self.assertEqual(forge.bad_phones({"text": text, "hidden": ""}), [], text)
        self.assertEqual(len(forge.bad_phones({"text": "book(phone='5550100142')", "hidden": ""})), 1)


class Days(unittest.TestCase):
    """A caller names a day: the calendar is computed, stands in the layout of that scenario, and a step says what to do with it."""
    ON, OFF = {forge.CALENDAR: "True"}, [{"idn": forge.CALENDAR, "value": "False"}]
    RULE = "A day they name is complete: take its date from your calendar."

    def setUp(self):
        self.data = sheet(dialog(
            "SDU-01", "HAPPY PATH · A visit on a day of the week",
            ("Agent", "Example Repairs, how can I help you?", "", "", "care"),
            ("Caller", "Somebody should come on Friday at eight."),
            ("Agent", "What is your name?"),
            ("Caller", "Dana Reed."),
            ("Agent", "I'm passing your message to the team right now."),
            ("Tool call", "relay_message(message='visit on Friday', full_name='Dana Reed')"),
            ("Tool result", "ok")))
        self.dialogs, self.plan, _ = decide(self.data, CONTRACT, relay_message=("care", "details"))
        self.contract = copy.deepcopy(CONTRACT)
        self.contract.update(default_layout="usual", layouts={"usual": {"blocks": ["role", "scenario_text", "turn_rules"]}})

    def found(self, settings, contract=None):
        run = forge.check(self.plan, forge.Contract(contract or self.contract), self.dialogs, None, None, None, settings)
        return [t for level, t in run if level == "RED" and "name a day" in t]

    def test_a_template_without_a_calendar_is_red_in_three_places(self):
        found = self.found(self.OFF)
        self.assertEqual(len(found), 3, found)
        self.assertIn("SDU-01.02 \"Friday\"", found[0])
        self.assertIn("is False", found[0])
        self.assertIn("missing or empty", self.found([])[0])

    def test_setting_block_and_rule_make_it_green(self):
        self.contract["layouts"]["usual"]["blocks"].insert(2, "calendar")
        self.contract["scenarios"]["care"]["phases"][0]["step"] = self.RULE
        self.assertEqual(self.found(self.ON), [])

    def test_the_settings_file_may_be_the_answer_of_one_read(self):
        def load(data):
            with tempfile.TemporaryDirectory() as folder:
                file = pathlib.Path(folder) / "settings.json"
                file.write_text(json.dumps(data), encoding="utf-8")
                return forge.setting(forge.load_settings(str(file)), forge.CALENDAR)
        one = {"idn": forge.CALENDAR, "value": "True"}
        for data in (one, [one], {"data": one}, [{"type": "text", "text": json.dumps(one)}], self.ON, "True"):
            self.assertEqual(load(data), "True", data)
        self.assertIsNone(load({"idn": "project_attributes_setting_test_mode", "value": "True"}))
        self.assertIsNone(forge.load_settings(None))

    def test_the_layout_of_the_scenario_wins_and_a_tool_can_bring_the_block(self):
        self.contract["scenarios"]["care"]["phases"][0]["step"] = self.RULE
        self.contract["layouts"]["own"] = {"blocks": ["role", "calendar"]}
        self.contract["scenarios"]["care"]["layout"] = "own"
        self.assertEqual(self.found(self.ON), [])
        del self.contract["scenarios"]["care"]["layout"]
        self.assertEqual(len(self.found(self.ON)), 1)
        self.contract["native_tools"]["relay_message"]["needs_context"] = ["calendar"]
        self.assertEqual(self.found(self.ON), [])

    def test_a_day_that_only_passes_through_is_shown_not_red(self):
        self.contract["scenarios"]["intro"] = {"phases": [{"step": "Find out what they want."}], "layout": "short"}
        self.contract["layouts"]["short"] = {"blocks": ["role"]}
        self.contract["layouts"]["usual"]["blocks"].append("calendar")
        self.contract["scenarios"]["care"]["phases"][0]["step"] = self.RULE
        for row in self.dialogs[0]["rows"]:
            row["scenario"] = "intro" if row["scenario"] == "care" else row["scenario"]
        run = forge.check(self.plan, forge.Contract(self.contract), self.dialogs, None, None, None, self.ON)
        self.assertEqual(self.found(self.ON), [])
        self.assertTrue([t for level, t in run if level == "LOOK" and t.startswith("intro: a day is said there")])

    def test_a_contract_without_layouts_needs_the_setting_and_the_rule_only(self):
        self.assertEqual(len(self.found(self.ON, CONTRACT)), 1)

    def test_no_day_no_question(self):
        dialogs, plan, _ = decide(sheet(REQUEST), CONTRACT, relay_message=("care", "details"))  # "today" is said by the agent only
        run = forge.check(plan, forge.Contract(self.contract), dialogs, None, None, None, None)
        self.assertFalse([t for _, t in run if "name a day" in t])

    def test_a_translation_counts_and_a_greeting_does_not(self):
        self.assertTrue(forge.DAY.search("Para el viernes. (For Friday.)"))
        self.assertTrue(forge.DAY.search("Some time at the weekend"))
        for text in ("Good evening, I have a question.", "My name is Sunny.", "Happy to wait a week or so."):
            self.assertIsNone(forge.DAY.search(text), text)

    def test_what_must_be_said_and_placeholders_are_shown(self):
        layer = {"slots": {"care.details": [{"step": "A cancellation: you cannot do it, say so. Name [[project_business_name]]."}]}}
        run = forge.check(self.plan, forge.Contract(self.contract), self.dialogs, None, None, layer, self.ON)
        shown = " ".join(t for level, t in run if level == "LOOK")
        self.assertIn('the layer says "say so"', shown)
        self.assertIn("placeholders in the layer (project_business_name)", shown)


class WordsBeforeATool(unittest.TestCase):
    """The default: the caller hears that they were understood before any tool runs."""
    SILENT = dialog(
        "SDU-05", "A caller names a department",
        ("Agent", "Example Clinic, which department would you like?"),
        ("Caller", "Dental, please."),
        ("Tool call", "route_call(need='dental')"),
        ("Tool result", "transfer"),
        ("Agent", "I'm transferring you to Dental now."))
    CONTRACT = {**CONTRACT, "native_tools": {**CONTRACT["native_tools"], "route_call": {"schema": {"name": "route_call"}}},
                "scenarios": {"care": {"phases": [{"slot": "routing", "native": "route_call", "step": "Call route_call. Wait silently for the result."}]}}}

    def found(self, rows, **more):
        dialogs, plan, notes = decide(sheet(rows), self.CONTRACT, route_call=("care", "routing"))
        plan["actions"][0].update(kind="lookup", **more)
        self.assertEqual(forge.plan_errors(plan), [])
        return notes, forge.check(plan, forge.Contract(self.CONTRACT), dialogs, None, None, None)

    def test_a_call_right_after_the_caller_is_red(self):
        notes, run = self.found(self.SILENT)
        self.assertTrue([n for n in notes if n.startswith("RED  route_call is called without a word to the caller (SDU-05.03)")])
        self.assertTrue([t for level, t in run if level == "RED" and "without a word" in t])
        shown = " ".join(t for level, t in run if level == "LOOK")
        self.assertIn("the step of care orders silence", shown)
        self.assertIn("route_call: no commit phrase", shown)

    def test_a_phrase_alone_is_not_an_order(self):
        """The phrase is in the contract, but nothing that the model reads tells it to say the phrase first."""
        def quiet(description="Finds the department.", step="Find the department.", blocks=None, rules=None):
            tool = {"schema": {"name": "route_call", "description": description}, "commit": {"phrases": {"English": "One moment, please."}}}
            care = {"phases": [{"slot": "routing", "native": "route_call", "step": step}]}
            data = {**self.CONTRACT, "native_tools": {"route_call": tool}, "scenarios": {"care": care}}
            data["standing_rules"] = rules or []
            if blocks:
                data.update(default_layout="short", layouts={"short": {"blocks": blocks}})
            return [name for name, _ in forge.without_words(forge.Contract(data))]
        self.assertEqual(["route_call"], quiet())
        self.assertEqual([], quiet("FIRST say what you heard, THEN call it, in the same turn."))
        self.assertEqual([], quiet({"cases": [{"value": "Say one short line and call it in the same turn."}]}))
        self.assertEqual([], quiet(step='Say "One moment, please." and call route_call in the same turn.'))
        rule = ["NO SILENCE BEFORE A TOOL: say its commit phrase first."]
        self.assertEqual([], quiet(rules=rule))
        self.assertEqual(["route_call"], quiet(rules=rule, blocks=["role", "scenario"]))
        self.assertEqual([], quiet(rules=rule, blocks=["role", "standing_rules"]))

    def test_a_short_answer_before_the_call_is_right(self):
        spoken = copy.deepcopy(self.SILENT)
        spoken.insert(4, ["SDU-05.025", "0", "1", "Agent", "Got it, Dental. One moment, please.", "", "", "", ""])
        notes, run = self.found(spoken)
        self.assertNotIn("without a word", " ".join(notes) + " ".join(t for _, t in run))

    def test_silent_on_purpose_needs_a_reason(self):
        _, run = self.found(self.SILENT, silent="an emergency: the transfer comes first")
        self.assertEqual([t for _, t in run if "without a word" in t or "silence" in t or "commit phrase" in t], [])
        dialogs, plan, _ = decide(sheet(self.SILENT), self.CONTRACT, route_call=("care", "routing"))
        plan["actions"][0]["silent"] = True
        self.assertIn("holds the reason", " ".join(forge.plan_errors(plan)))

    def test_a_tool_that_only_notes_a_value_is_named_apart(self):
        rows = dialog("SDU-06", "A name", ("Agent", "Your name?"), ("Caller", "Dana Reed."),
                      ("Tool call", "record_name(full_name='Dana Reed')"), ("Agent", "Thank you, Dana."))
        dialogs = forge.parse_dialogs(sheet(rows))
        self.assertEqual(forge.wordless(dialogs), [])
        self.assertEqual([name for name, _ in forge.wordless(dialogs, None, True)], ["record_name"])  # named apart, as a LOOK

    def test_a_chat_lookup_answers_after_it_searches(self):
        def lookup(name):
            return dialog(name, "Opening hours", ("Caller", "When do you open?"),
                          ("Tool call", "tool_search_knowledge()"), ("Tool result", "9 AM"), ("Agent", "We open at 9 AM."))
        contract = forge.Contract({"platform_tools": {"tool_search_knowledge": {"enabled": True}}})
        chat = forge.parse_dialogs(sheet(lookup("SDU-06 (T)")))
        voice = forge.parse_dialogs(sheet(lookup("SDU-06")))
        plan, notes = forge.read(chat + voice, contract)
        self.assertIn("SDU-06.02", " ".join(notes))
        self.assertNotIn("SDU-06 (T).02", " ".join(notes))
        plan = {"decided": True, "actions": [{"tool": "tool_search_knowledge", "kind": "lookup"}]}
        self.assertEqual(forge.check(plan, contract, chat, None, None, None), [])
        self.assertTrue(any("without a word" in reason for _, reason in forge.check(plan, contract, voice, None, None, None)))
        plan["actions"][0]["kind"] = "action"
        self.assertTrue(any("without a word" in reason for _, reason in forge.check(plan, contract, chat, None, None, None)))

    def test_chat_when_is_read_on_phases_and_guards(self):
        mark = {"channels": ["voice"], "chat_when": {"all": ["has_permission"]}}
        layer = {"scenarios": {"care": {"phases": [{"step": "Ask.", **mark}], "guards": [{"say": "Wait.", **mark}]}}}
        self.assertEqual(forge.unread_keys(layer), [])


class CommandLine(unittest.TestCase):
    def run_forge(self, *args, **files):
        with tempfile.TemporaryDirectory() as folder:
            paths = {}
            for name, data in files.items():
                paths[name] = os.path.join(folder, name + ".json")
                with open(paths[name], "w", encoding="utf-8") as handle:
                    handle.write(data if isinstance(data, str) else json.dumps(data))
            script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contract_forge.py")
            done = subprocess.run([sys.executable, script] + [paths.get(a, a) for a in args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace")

    def test_a_broken_or_missing_input_is_never_green(self):
        _, plan, _ = decide(sheet(REQUEST), CONTRACT, relay_message=("care", "details"))
        layer, _ = forge.build_layer(plan, forge.Contract(CONTRACT), {})
        done = install(CONTRACT, layer)
        good = {"plan": plan, "contract": done, "dialogs": sheet(REQUEST), "texts": texts(done), "layer": layer,
                "report": {"installed": True, "scenario_texts": {"conflicts": []}}}
        args = ["check", "plan"] + [x for n in ("contract", "dialogs", "texts", "report", "layer") for x in ("--" + n, n)]
        code, out = self.run_forge(*args, **good)
        self.assertEqual((code, "The dialogs may run" in out), (0, True), out)
        for name in ("plan", "contract", "dialogs", "texts", "report"):
            for bad in ("", "{", "{}", "[]", '{"idn": "x", "value": ""}', '"***"'):
                code, out = self.run_forge(*args, **{**good, name: bad})
                self.assertNotEqual(code, 0, (name, bad))
                self.assertNotIn("Traceback", out, (name, bad))
        self.assertNotEqual(self.run_forge("check", "plan", "--contract", "contract", **good)[0], 0)
        self.assertNotIn("may run", self.run_forge(*args[:6], **good)[1])
        self.assertNotIn("Traceback", self.run_forge(*args, "--settings", "settings", **good, settings=[])[1])
        self.assertNotEqual(self.run_forge("walk", *args[1:6], "--dialog", "SDU-99", **good)[0], 0)

    def test_walk_accepts_the_chat_id_as_written_in_the_book(self):
        rows = dialog("SDU-07 (T)", "Opening hours", ("Caller", "When do you open?"), ("Agent", "At nine."))
        code, out = self.run_forge("walk", "plan", "--contract", "contract", "--dialogs", "dialogs", "--dialog", "SDU-07 (t)",
                                   plan={"decided": True, "actions": []}, contract=CONTRACT, dialogs=sheet(rows))
        self.assertEqual(code, 0, out)
        self.assertIn("SDU-07 (T).01", out)


if __name__ == "__main__":
    unittest.main()

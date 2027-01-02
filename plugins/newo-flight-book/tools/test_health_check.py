"""python3 -m unittest test_health_check   (in this folder)"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

import health_check as h

SET, PRIVATE = h.SET, h.PRIVATE
VOICE = {"v2v_mode": "genai", "genai_v2v_model": "gemini-3.8-live", h.HEARS: "en-US", h.SPEAKS: "en-US", "v2v_mode_user_stt": "None", "followup_enabled": "False", "genai_v2v_voice": "Alnilam",
         "background_sound_enabled": "True", "background_sound_track": "restaurant", "background_sound_volume": "low", "voice_filter_krisp_noise_suppression_level": "100.0"}
CONTRACT = {
    "scenarios": {"scenario_main": {"phases": [{"step": "Ask for the day."}]}},
    "native_tools": {"record_user_phone": {}, "check_table": {"target": "tool_check", "commit": {"phrases": {"English": "Saturday at seven, let me look."}}}},
    "platform_tools": {"tool_check": {"enabled": True, "commit": {"phrases": {"English": "x"}}, "consumes_required": ["day"], "idempotency": "once"}}}
GOOD = {
    PRIVATE + "cv2_contract": CONTRACT, PRIVATE + "cv2_scenario_texts": {"scenario_main": {"body": "Call [[emergency]]."}}, "emergency": "911",
    PRIVATE + "cv2_install_report": {"installed": True, "ran": "2026-12-20T10:00:00", "ignored_layer_keys": [], "flag_warnings": []},
    SET + "voice_session_close_after_call_s": "", SET + "voice_session_close_after_goodbye_s": "", SET + "test_mode": "True", h.OWN_QUEUE: "True", **h.NO_ANALYSIS,
    SET + "conversation_session_timeout_unfinished_chat": "580", h.AGENT + "primary_language": "English",
    h.BOOK: "https://docs.google.com/spreadsheets/d/exampleFlightBookOfHarborGrill", h.AGENT + "gender": "male", h.AGENT + "name": "Sam",
    h.AGENT + "voice_greeting_phrase": "Harbor Grill, this is Sam.", PRIVATE + "voice_greeting_phrase": "Harbor Grill, this is Sam.", "project_business_industry": "Restaurant", SET + "cv2_contract_org_layer": {}}
NAME = "Harbor Grill [STAGE]"
CONNECTORS = {"voice": {n: VOICE for n in h.VOICE}, "all": ["program_timer/notification_timer"]}


def call(*rows):
    return {"id": "call-one", "messages": [{"datetime": "2026-12-20T10:%02d:%02dZ" % divmod(t, 60), "role": r, "text": x} for t, r, x in rows]}


TALK = [(0, "agent", "Harbor Grill, this is Sam."), (5, "user", "A table, please."), (7, "agent", "Gladly. For which day?"), (9, "user", "Saturday."),
        (12, "agent", "Saturday, let me look."), (20, "agent", "System log: The call ended because the user terminated it."),
        (30, "agent", "System log: Session ended.")]


class HealthTest(unittest.TestCase):
    def found(self, change=None, voice=None, calls=(call(*TALK),), drop=(), every=CONNECTORS["all"]):
        settings = copy.deepcopy(GOOD)
        settings.update(change or {})
        for name in drop:
            settings.pop(name)
        settings = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in settings.items()}
        connectors = {"voice": {h.VOICE[0]: VOICE, h.VOICE[1]: dict(VOICE, **(voice or {}))}, "all": every}
        return ["%s %s" % f for f in h.Health(settings, connectors, list(calls)).run()]

    def red(self, point, **how):
        return [f for f in self.found(**how) if f.startswith("RED %s " % point)]

    def look(self, point, **how):
        return [f for f in self.found(**how) if f.startswith("LOOK %s " % point)]

    def sounds(self, change=None, voice=None, **how):
        settings = {**GOOD, **(change or {})}
        both = {n: dict(VOICE, **(voice or {})) for n in h.VOICE}
        return [f for f in ("%s %s" % g for g in h.Health(settings, {"voice": both, "all": []}, [], **how).run()) if " H47 " in f]

    def test_every_line_has_the_sound_of_its_industry(self):
        self.assertEqual([], self.sounds())
        for change, voice, how, words in (
                ({}, {"background_sound_enabled": "False"}, {}, "RED H47 newo_voice_connector: no sound behind the voice"),
                ({}, {"background_sound_track": "call_center"}, {}, "Recommend the change"),
                ({}, {"background_sound_track": ""}, {}, "the sound is reception"),
                ({}, {"background_sound_volume": "high"}, {}, "LOOK H47 newo_voice_connector: the sound is high"),
                ({"project_business_industry": "", "project_business_name": ""}, {}, {}, "do not name the industry"),
                ({}, {}, {"industry": "dental clinic"}, "sounds like reception"),
                ({}, {"background_sound_enabled": "False"}, {"no_sound": "R-12"}, "LOOK H47 newo_voice_connector: no sound behind the voice, as the owner asked in R-12")):
            with self.subTest(words=words):
                self.assertIn(words, "\n".join(self.sounds(change, voice, **how)).replace("  ", " "))

    def test_the_name_of_the_account_says_its_role(self):
        said = lambda name, role: [f[1] for f in h.Health(GOOD, CONNECTORS, [], name=name, role=role).run() if f[1].startswith("H48")]
        self.assertEqual([], said(NAME, "STAGE"))
        self.assertIn("rename it to 'Harbor Grill [PROD]'", said(NAME, "PROD")[0])
        self.assertIn("no official role", said(NAME, "testing")[0])
        self.assertIn("not given", said("", "")[0])

    def test_a_parameter_stands_in_one_place(self):
        layer = lambda *steps: {"change": {SET + "cv2_contract_org_layer": {"nouns": {"late_minutes": "15"}, "slots": {"main.extra": [{"step": t} for t in steps]}}}}
        self.assertEqual([], self.red("H54", **layer("Held {noun:late_minutes} minutes.", "After {noun:late_minutes} minutes it is gone.")))
        self.assertIn("15 minutes is written out in 2 places", self.red("H54", **layer("Held 15 minutes.", "After 15 minutes it is gone."))[0])
        self.assertIn("late_minute}", self.red("H54", **layer("Held {noun:late_minute} minutes."))[0])
        self.assertTrue(any("H54" in f for f in self.look("H54", **layer("Held 15 minutes."))))

    def test_the_callers_own_number_is_offered_and_never_asked_for(self):
        asks = call(*TALK[:2], (7, "agent", "What is the best phone number to reach you?"), (10, "user", "650 555 0142"))
        named = call(*TALK[:2], (7, "agent", "I see your phone ends in 0142. May I use it?"), (10, "user", "Yes."), (12, "agent", "And what is your phone number?"))
        for known in (dict(asks, caller_id=True), named):
            found = self.red("H55", calls=[known])
            self.assertEqual(len(found), 1)
            self.assertIn("asked for the phone number", found[0])
            self.assertNotIn("0142", found[0])
        self.assertEqual(self.red("H55", calls=[dict(asks, caller_id=False)]), [])  # a web call
        self.assertEqual(self.red("H55", calls=[dict(asks, channel="text")]), [])
        self.assertEqual(self.red("H55", calls=[asks]), [])
        self.assertTrue(any("caller_number.py mark" in f for f in self.look("H55", calls=[asks])))
        step = {"scenarios": {"scenario_support_care": {"phases": [{"step": "Say that you are writing it down, take the name, then ask for the phone number."}]}}}
        self.assertEqual(len(self.red("H55", **self.contract(**step))), 1)

    def test_a_healthy_agent_has_no_red_line(self):
        self.assertEqual([f for f in self.found() if f.startswith("RED")], [])

    def contract(self, **change):
        contract = copy.deepcopy(CONTRACT)
        for part, value in change.items():
            contract[part] = {**contract[part], **value} if isinstance(value, dict) else value
        return {"change": {PRIVATE + "cv2_contract": contract}}

    def test_the_contract_gives_words_before_every_tool(self):
        self.assertEqual(1, len(self.look("H44")))  # record_user_phone
        self.assertEqual([], self.look("H44", **self.contract(native_tools={"record_user_phone": None})))
        silent = {"route_call": {"schema": {"description": "Finds the department."}}}
        self.assertIn("route_call", self.red("H44", **self.contract(native_tools=silent))[0])
        for text in ("FIRST say what you heard, THEN call it, in the same turn.",):
            spoken = {"route_call": {"schema": {"description": text}}}
            self.assertEqual([], self.red("H44", **self.contract(native_tools=spoken)))

    def test_a_newer_sample_is_named(self):
        name = "restaurant/tables-by-link"
        now = h.samples.load(h.samples.LIBRARY / name / "sample.json")["version"]
        self.assertEqual([], self.look("H45"))
        self.assertEqual([], self.look("H45", **self.contract(_sample="%s %s" % (name, now))))
        self.assertEqual(1, len(self.look("H45", **self.contract(_sample=name + " 0.1.0"))))
        self.assertEqual(1, len(self.look("H45", **self.contract(_sample="restaurant/gone 1.0.0"))))

    def test_words_before_a_tool(self):
        contract = copy.deepcopy(CONTRACT)
        del contract["native_tools"]["check_table"]["commit"], contract["platform_tools"]["tool_check"]["commit"]
        self.assertIn("check_table", self.look("H4", change={PRIVATE + "cv2_contract": contract})[0])
        report = dict(GOOD[PRIVATE + "cv2_install_report"], flag_warnings=[{"code": "action_without_commit", "text": "check_table has no phrase"}])
        self.assertTrue(self.red("H4", change={PRIVATE + "cv2_install_report": report}))

    def test_a_tool_whose_result_can_be_silence_needs_no_phrase(self):
        contract = copy.deepcopy(CONTRACT)
        contract["native_tools"]["next_line"] = {}
        self.assertIn("next_line", self.look("H4", change={PRIVATE + "cv2_contract": contract})[0])
        contract["native_tools"]["next_line"] = {"answer_scheduling": {"default": "WHEN_IDLE", "when_result_has": {"listen": "SILENT"}}}
        self.assertEqual(self.look("H4", change={PRIVATE + "cv2_contract": contract}), [])

    def test_calls_from_before_the_install_prove_nothing(self):
        report = dict(GOOD[PRIVATE + "cv2_install_report"], ran="2026-12-21T08:00:00")
        bad = call((0, "agent", "Call [[emergency]] now."))
        self.assertTrue(self.red("H6", calls=[bad]))
        self.assertEqual(self.red("H6", calls=[bad], change={PRIVATE + "cv2_install_report": report}), [])
        self.assertIn("1 of 1 conversations are older", self.look("H19", calls=[bad], change={PRIVATE + "cv2_install_report": report})[0])

    def test_a_setting_that_blocks_all_others(self):
        self.assertIn("refuses every later write", " ".join(self.red("H14", voice={"followup_enabled": "True", "followup_phrase": "Hello?"})))
        said = {"followup_enabled": "True", "followup_phrase": "Hello?", "followup_final_phrase": "Bye."}
        self.assertNotIn("refuses", " ".join(self.red("H14", voice=said)))

    def test_an_order_of_silence_names_its_owner(self):
        contract = copy.deepcopy(CONTRACT)
        contract["scenarios"]["scenario_main"]["phases"][0]["step"] = "Wait silently for the result."
        self.assertIn("the template", self.red("H5", change={PRIVATE + "cv2_contract": contract})[0])
        layer = {"scenarios": {"scenario_main": {"slots": {"x": "Wait silently for the result."}}}}
        self.assertIn("this agent's layer", self.red("H5", change={PRIVATE + "cv2_contract": contract, SET + "cv2_contract_org_layer": layer})[0])
        contract["scenarios"]["scenario_main"]["phases"][0]["step"] = "Say nothing about the price."
        self.assertEqual(self.red("H5", change={PRIVATE + "cv2_contract": contract}), [])
        for step in ("Never stay silent while a tool works.", "Do not remain silent: say what you do.", "You must not just stay quiet."):
            contract["scenarios"]["scenario_main"]["phases"][0]["step"] = step
            self.assertEqual(self.red("H5", change={PRIVATE + "cv2_contract": contract}), [], step)
        for step in ("Do not say anything.", "Do not greet, stay silent."):
            contract["scenarios"]["scenario_main"]["phases"][0]["step"] = step
            self.assertTrue(self.red("H5", change={PRIVATE + "cv2_contract": contract}), step)

    def test_an_empty_placeholder(self):
        self.assertTrue(self.red("H6", change={"emergency": " "}))
        self.assertTrue(self.look("H6", drop=["emergency"]))
        for text in ("Call [[emergency|911]].", "Say [[ the number ]]."):
            self.assertIn("in a form that nobody fills in", self.red("H6", change={PRIVATE + "cv2_scenario_texts": {"scenario_main": {"body": text}}})[0])

    def test_timings(self):
        self.assertTrue(self.red("H11", change={h.AFTER_CALL: "300"}))
        self.assertTrue(self.red("H11", change={h.AFTER_GOODBYE: "60"}))
        old = SET + "conversation_session_timeout_unfinished_voice"
        self.assertTrue(self.red("H11", drop=[h.AFTER_CALL], change={old: "300"}))
        self.assertTrue(self.look("H11", drop=[h.AFTER_CALL], change={old: "90"}))
        self.assertEqual(self.red("H11", change={old: "300"}), [])  # not read when the new setting is there
        self.assertTrue(self.look("H12", change={SET + "conversation_session_timeout_unfinished_chat": "60"}))

    def test_no_analysis_after_a_call_unless_a_requirement_asks_for_it(self):
        def said(change=None, **how):
            return [" ".join(f) for f in h.Health({**GOOD, **(change or {})}, CONNECTORS, [], **how).run() if f[1].startswith("H56")]
        on, closes = {h.ANALYSIS: "True"}, {h.CLOSE_AT_HANGUP: "True"}
        for how, level in (({"new_agent": True}, "RED"), ({}, "LOOK")):
            self.assertEqual([], said(**how))
            for change, words in ((on, "no requirement was named"), ({h.ANALYSIS: ""}, "no requirement was named"), (closes, "starts from zero")):
                with self.subTest(level=level, change=change):
                    self.assertTrue(said(change, **how)[0].startswith(level))
                    self.assertIn(words, said(change, **how)[0])
            self.assertEqual([], said({**closes, h.AFTER_CALL: "0"}, **how))  # each call is a new conversation, on purpose
            self.assertEqual([], said(on, analysis="R-12", **how))
            self.assertIn("RED H56  R-12 asks for", said(analysis="R-12", **how)[0])
            for name in h.NO_ANALYSIS:
                self.assertIn("was not read", said({name: "***"}, **how)[0])

    def test_nothing_decides_by_the_words_that_were_said(self):
        def said(code, layer=None):
            change = {SET + "cv2_contract_org_layer": layer} if layer else {}
            return [" ".join(f) for f in h.Health({**GOOD, **change}, CONNECTORS, [], code=code).run() if f[1].startswith("H57")]
        line = '{% set t = act.arguments.get("transcript") %}{% if '
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn("holds no .nsl code", said([folder])[0])
            for condition, level in (('t.endswith("good day")', "RED H57"), ('status == "closing_done"', None)):
                with open(os.path.join(folder, "EndSkill.nsl"), "w", encoding="utf-8") as f:
                    f.write(line + condition + " %}")
                self.assertEqual([level] if level else [], [f[:7] for f in said([folder])])
        self.assertIn("was not given", said(None)[0])
        self.assertEqual([], said([]))
        self.assertIn("LOOK H57", said([], {"scenarios": {"scenario_end": {"applies_when": ['The caller says "that is all".']}}})[0])

    def test_people_who_talk_at_the_same_time_do_not_wait_for_each_other(self):
        self.assertEqual(self.look("H40"), [])
        for value in ("", "False"):
            self.assertIn("share one queue", self.look("H40", change={h.OWN_QUEUE: value})[0])
        for unread in ({"drop": [h.OWN_QUEUE]}, {"change": {h.OWN_QUEUE: "***"}}):
            self.assertIn("was not read", self.look("H40", **unread)[0])
        self.assertEqual(self.red("H40", change={h.OWN_QUEUE: ""}), [])

    def spelling(self, text, calls=()):
        health = h.Health(dict(GOOD, **{PRIVATE + "cv2_scenario_texts": {"scenario_main": {"body": text}}}), CONNECTORS, list(calls), [])
        health.heard()
        health.letter_table()
        return [" ".join(f) for f in health.out if "H41" in f[1]]

    def test_the_letter_table(self):
        words = "apple boy cat dog Edward Frank George hotel India John king Larry Mary Nancy Oscar Peter queen Robert Sam Tom umbrella Victor William X-ray yellow zebra"
        table = ", ".join("%s as in %s" % (w[0].upper(), w) for w in words.split())
        self.assertEqual(self.spelling(table), [])
        self.assertEqual(self.spelling("Ask for the day."), [])
        self.assertIn("for 2 of 26", self.spelling("B as in boy, C as in \"cat\".")[0])
        self.assertIn("several words: boy, bravo", self.spelling(table + " B as in Bravo")[0])
        self.assertIn("does not begin", self.spelling(table.replace("yellow", "Victor"))[0])
        self.assertTrue(self.spelling("Read the address back letter by letter.")[0].startswith("LOOK"))
        said = [call(*(TALK[:2] + [(7, "agent", "Y as in yes, B as in boy. Is that right?")] + TALK[3:]))]
        self.assertEqual(len(self.spelling(table, said)), 1)
        self.assertIn("letter Y was read with other words", self.spelling(table, said)[0])

    def test_a_step_says_what_happens_in_a_chat(self):
        def out(step, every=("newo_chat/chat",), layer=True, calls=()):
            data = {"scenarios": {"main": {"phases": [{"step": step}]}}}
            settings = dict(GOOD, **{SET + "cv2_contract_org_layer": data if layer else {}, PRIVATE + "cv2_contract": data})
            health = h.Health(settings, {"all": None if every is None else list(every)}, list(calls), [])
            health.heard()
            health.two_channels()
            return [" ".join(f) for f in health.out if "H42" in f[1]]
        order = "Ask for the phone number. Read the number back and ask \"Is that right?\""
        self.assertTrue(out(order)[0].startswith("RED"))
        self.assertTrue(out("Ask: \"Is the number you're calling from right?\"")[0].startswith("RED"))
        self.assertTrue(out(order, layer=False)[0].startswith("LOOK"))
        self.assertIn("not read", out(order, every=None)[0])
        for fine in ("BY VOICE: read the number back. IN A CHAT: go on.", "Do not read the number back.", "Repeat the request back in one sentence."):
            self.assertEqual(out(fine), [], fine)
        self.assertEqual(out(order, every=["newo_voice/x"]), [])
        rows = [(0, "agent", "What is your number?"), (5, "user", "650 555 0142"), (7, "agent", "I have 650 555 0142. Is that right?")]
        chat = dict(call(*rows), channel="text")
        self.assertIn("typed value", out("Hello.", calls=[chat])[0])
        self.assertNotIn("555", out("Hello.", calls=[chat])[0])
        self.assertEqual(out("Hello.", calls=[dict(chat, channel="voice")]), [])

    def test_the_chat_version_is_on(self):
        def out(conflicts):
            settings = dict(GOOD, **{h.CHAT_VERSION: "True", PRIVATE + "cv2_install_report": {"channel_versions": {"on": True, "conflicts": conflicts}}})
            health = h.Health(settings, {"all": ["newo_chat/chat"]}, [], [])
            health.two_channels()
            return [f[0] for f in health.out if "H42" in f[1]]
        self.assertEqual(out([]), ["LOOK"])
        self.assertIn("RED", out(["step ask_name"]))

    def test_a_chat_does_what_it_promises(self):
        def out(every=("newo_chat/chat",), **settings):
            health = h.Health(dict(GOOD, **settings), {"all": list(every)}, [], [])
            health.chat_promises()
            return [f[0] for f in health.out if "H43" in f[1]]
        self.assertEqual(out(**{h.PROMISED: "True", h.CHAT_NATIVE: "True"}), [])
        self.assertIn("RED", out(**{h.PROMISED: "", h.CHAT_NATIVE: "True"}))
        self.assertEqual(out(**{h.PROMISED: "False"}), ["LOOK"])
        self.assertEqual(len(out()), 1)  # never read: said, not passed over
        self.assertEqual(out(every=("newo_voice/x",), **{h.CHAT_NATIVE: "True"}), [])

    def test_the_phrases_are_read_before_a_chat_starts_actions_by_them(self):
        for settings in ({h.PROMISED: "False"}, {h.PROMISED: "False", h.CHAT_NATIVE: "True"}):
            health = h.Health(dict(GOOD, **settings), {"all": ["newo_chat/chat"]}, [], [])
            health.chat_promises()
            self.assertIn("does every commit phrase name its action", health.out[0][1])

    def test_a_chat_that_nobody_looked_for(self):
        for connectors in (None, {"voice": {}}):
            health = h.Health(dict(GOOD, **{h.PROMISED: "False", h.CHAT_NATIVE: "True"}), connectors, [], [])
            health.run()
            self.assertIn("H43", health.gaps)
            health = h.Health(dict(GOOD, **{h.PROMISED: "True"}), connectors, [], [])
            health.run()
            self.assertNotIn("H43", health.gaps)  # right with a chat and without one

    def test_a_call_that_stays_open(self):
        late = TALK[:-1] + [(200, "agent", "System log: Session ended.")]
        self.assertTrue(self.red("H11", calls=[call(*late)], drop=[h.AFTER_CALL]))
        self.assertIn("a text", self.look("H11", calls=[call(*late)])[0])  # a text that still waits keeps the session open, 300 s at most
        self.assertEqual(self.red("H11", calls=[call(*late)]), [])
        self.assertTrue(self.red("H11", calls=[call(*(TALK[:-1] + [(400, "agent", "System log: Session ended.")]))]))
        again = TALK[:-1] + [(150, "agent", "System log: The call ended because the user terminated it."), (200, "agent", "System log: Session ended.")]
        self.assertEqual(self.red("H11", calls=[call(*again)]), [])

    def test_the_voice_connectors(self):
        self.assertTrue(self.red("H13", voice={h.HEARS: ""}))
        self.assertTrue(self.red("H14", voice={"v2v_mode_user_stt": "deepgram"}))
        self.assertTrue(self.red("H14", voice={"v2v_mode": "grok"}))  # phone and web differ
        self.assertTrue(self.red("H3", every=["newo_chat/chat"]))

    def test_the_languages_of_the_account_and_of_the_connectors(self):
        self.assertTrue(self.red("H13", voice={h.HEARS: "es-US"}))
        self.assertTrue(self.red("H13", drop=[h.AGENT + "primary_language"]))
        self.assertTrue(self.red("H13", change={h.AGENT + "secondary_languages": '["Spanish"]'}))  # no connector listens for it

    SPANISH = {h.AGENT + "primary_language": "Spanish", h.AGENT + "voice_speaking_style": "Habla español. Eres hombre.", SET + "cv2_translate_directives": "True",
               h.TRANSLATED: {"lang": "Spanish", "complete": True, "coverage": "178/178", "failed": [], "left": 0}}

    def test_the_texts_are_translated(self):
        self.assertEqual([f for f in self.red("H29", change=self.SPANISH) if "phrase" not in f], [])
        for change, reason in (({SET + "cv2_translate_directives": "False"}, "in English"), ({h.TRANSLATED: ""}, "no translation report"),
                               ({h.TRANSLATED: {"lang": "German", "complete": True}}, "into German"),
                               ({h.TRANSLATED: {"lang": "Spanish", "complete": False, "coverage": "170/178", "failed": ["a"], "left": 7}}, "170/178 of the core texts, 1 failed, 7 waiting")):
            self.assertIn(reason, " ".join(self.red("H29", change=dict(self.SPANISH, **change))))

    def test_a_phrase_in_every_language(self):
        self.assertIn("check_table", " ".join(self.red("H29", change=self.SPANISH)))
        self.assertIn("no phrase in Spanish", self.look("H29", change={h.AGENT + "secondary_languages": '["Spanish"]'})[0])
        self.assertEqual(self.look("H29") + self.red("H29"), [])

    def test_the_speaking_style(self):
        self.assertEqual(self.look("H30", change=self.SPANISH) + self.red("H30", change=self.SPANISH), [])
        style = h.AGENT + "voice_speaking_style"
        self.assertIn("does not name Spanish", self.look("H30", change=dict(self.SPANISH, **{style: "Eres hombre."}))[0])
        self.assertIn("as a woman or as a man", self.look("H30", change=dict(self.SPANISH, **{style: "Habla español."}))[0])
        self.assertIn("names French", self.look("H30", change={style: "You speak French."})[0])
        self.assertTrue(self.red("H30", change=dict(self.SPANISH, **{h.AGENT + "gender": "auto"})))

    def test_voice_gender_and_name(self):
        self.assertIn("female voice Kore", self.red("H31", voice={"genai_v2v_voice": "Kore"})[0])
        self.assertIn('"Sam", its gender is male, its voice is Alnilam (male)', self.look("H31")[0])

    def test_an_agent_without_a_flight_book(self):
        first = [f for f in self.found(drop=[h.BOOK]) if f.startswith("RED")][0]
        self.assertTrue(first.startswith("RED H0 "))
        self.assertIn("Recommend the migration first", first)
        self.assertIn("Recommend the migration first", self.red("H0", change={PRIVATE + "cv2_contract": ""})[0])
        self.assertIn("was not read", self.look("H1", drop=[PRIVATE + "cv2_contract"])[0])

    def test_a_transfer_without_a_number_is_a_question(self):
        self.assertIn("Ask the user: which number", self.look("H17", change={SET + "transfer_call_enabled": "True"})[0])
        self.assertEqual(self.look("H17", change={SET + "transfer_call_enabled": "True", SET + "transfer_call_phone_numbers": "+16505550100"}), [])

    def test_an_old_greeting_and_a_refused_transfer(self):
        self.assertTrue(self.red("H15", change={h.AGENT + "voice_greeting_phrase": "Welcome to Harbor Grill."}))
        self.assertTrue(self.red("H17", change={SET + "routing_directory": {"destinations": {}}}))

    def test_what_a_call_shows(self):
        slow = TALK[:4] + [(30, "agent", "Saturday is free.")]
        self.assertIn("before the agent's line at 10:00:30", self.look("H4", calls=[call(*slow)])[0])
        self.assertEqual(self.look("H4"), [])
        self.assertTrue(self.red("H6", calls=[call((0, "agent", "Call [[emergency]] now."))]))
        self.assertTrue(self.red("H5", calls=[call((0, "agent", "..."))]))
        self.assertTrue(self.red("H14", calls=[call((0, "agent", "Hello."), (4, "agent", "Hello?"), (9, "agent", "Are you there?"))]))
        self.assertTrue(self.look("H19", calls=[]))

    def test_the_words_of_the_rule_instead_of_the_digits(self):
        for said in ("Is the number ending in the last four digits right?", "¿El número terminado en los últimos cuatro dígitos es correcto?"):
            self.assertTrue(self.red("H20", calls=(call(*TALK[:2], (7, "agent", said), *TALK[4:]),)))
        self.assertTrue(self.red("H20", calls=(call(*TALK[:2], (7, "agent", "Is it the one ending in the last four digits, or another one?"), *TALK[4:]),)))
        for said in ("Is the number ending in 0199 right?", "Is the number ending in your last four digits, 0199, right?", "Is it the one ending in the last four digits zero one nine nine?",
                     "¿El número terminado en los últimos cuatro dígitos cero uno nueve nueve?", "Please tell me the last four digits of your card.", "What are the last four digits?"):
            self.assertEqual(self.red("H20", calls=(call(*TALK[:2], (7, "agent", said), *TALK[4:]),)), [])

    def test_the_line_for_the_log_says_what_was_not_checked(self):
        settings = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in GOOD.items()}
        old = call(*TALK)
        for message in old["messages"]:
            message["datetime"] = "2020" + message["datetime"][4:]
        with tempfile.TemporaryDirectory() as folder:
            def run(*calls, connectors=CONNECTORS, book=GOOD[h.BOOK], dialogs=True):
                sheet = os.path.join(folder, "dialogs.json")
                with open(sheet, "w", encoding="utf-8") as f:
                    json.dump({"values": [["SDU-01 · HAPPY PATH"], ["SDU-01.1", "", "", "Agent", "Good morning."]]}, f)
                names = []
                for i, data in enumerate((settings, connectors) + calls):
                    names.append(os.path.join(folder, "%d.json" % i))
                    with open(names[-1], "w", encoding="utf-8") as f:
                        json.dump(data, f)
                argv = ["health_check.py", names[0], "--code", "none", "--name", NAME, "--role", "STAGE"] + (["--book", book] if book else []) + (["--connectors", names[1]] if connectors else []) + (["--dialogs", sheet] if dialogs else []) + (["--calls"] + names[2:] if calls else [])
                out = io.StringIO()
                with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
                    code = h.main()
                self.assertIn("part 3  the Flight Book", out.getvalue())
                return code, out.getvalue().strip().splitlines()[-1]
            line = "For the Implementation Log: Health check, <moment>: 0 RED"
            self.assertEqual(run(call(*TALK)), (0, line))
            self.assertEqual(run(old, call(*TALK)), (0, line))
            self.assertEqual(run(), (0, line + "; not checked: H19"))
            self.assertEqual(run(call(*TALK), dialogs=False), (0, line + "; not checked: H55"))
            self.assertEqual(run(call(*TALK), book=""), (0, line + "; not checked: H25"))
            other = run(call(*TALK), book="https://docs.google.com/spreadsheets/d/anotherSheetOfAnotherAgent12")
            self.assertEqual(other, (1, line.replace("0 RED", "1 RED")))
            self.assertEqual(run(connectors=None), (0, line + "; not checked: H3, H13, H19, H42, H43, H52"))
            for nothing in (old, {"id": "x", "messages": []}):
                code, said = run(nothing)
                self.assertEqual(code, 1)
                self.assertIn("no line for the log", said)

    def test_the_record_for_knowledge_studio(self):
        settings = {k: json.dumps(v) if isinstance(v, dict) else v for k, v in GOOD.items()}
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "settings.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(settings, f)
            os.utime(path, (1798700000, 1798700000))

            def run(*more):
                out = io.StringIO()
                with mock.patch.object(sys, "argv", ["health_check.py", path, "--book", GOOD[h.BOOK], *more]), contextlib.redirect_stdout(out), \
                        mock.patch.dict(os.environ, {"NEWO_FLIGHT_BOOK_STATE": os.path.join(folder, "state")}):
                    h.main()
                lines = out.getvalue().strip().splitlines()
                self.assertTrue(lines[-1].startswith("For the Implementation Log"))
                said.append(out.getvalue())
                updates = [json.loads(line.split(": ", 1)[1])["updates"] for line in lines if line.startswith("For update_attributes")]
                self.assertTrue(all([u["idn"] for u in one] == [h.RECORD] for one in updates))
                return [json.loads(one[0]["value"]) for one in updates]
            said, agent = [], ("--agent", "C_NE_EXAMPLE")
            sha = "ab" * 32
            self.assertEqual(run(), [])
            with mock.patch.object(h.time, "time", return_value=1798800000):
                self.assertEqual(run(*agent, "--contract-sha256", sha), [{"at": "2026-12-31T06:53:20Z", "red": 0, "harness": h.stay_current.version(), "contract_sha256": sha}])
                self.assertIsNone(run(*agent, "--contract-sha256", "null")[0]["contract_sha256"])
                with mock.patch.dict(os.environ, {"NEWO_FLIGHT_BOOK_STATE": os.path.join(folder, "state")}):
                    h.book_state.save("C_NE_EXAMPLE", installed=1798700001)
                self.assertEqual(run(*agent, "--contract-sha256", sha), [])
                self.assertIn("No record for Knowledge Studio: the contract was installed after", said[-1])
                os.utime(path, (1798700002, 1798700002))
                self.assertEqual(run(*agent, "--contract-sha256", sha)[0]["at"], "2026-12-31T06:53:22Z")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({k: v for k, v in settings.items() if k != h.PRIVATE + "cv2_contract"}, f)
                self.assertEqual(run(*agent, "--contract-sha256", sha), [])
                self.assertIn("No record for Knowledge Studio: the installed contract was not read", said[-1])
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertRaises(SystemExit, run, *agent, "--contract-sha256", sha[:-1])
                self.assertRaises(SystemExit, run, "--contract-sha256", sha)

    def spoken(self, *rows, calls=1, silent=(), contract=CONTRACT, ran="2026-12-20T09:00:00"):
        """rows: (second, event, the tool's name, its parameters)"""
        events = []
        for n in range(calls):
            for i, (at, kind, *tool) in enumerate(rows):
                given = [{"name": "name", "value": tool[0]}, {"name": "parameters", "value": json.dumps(tool[1] if len(tool) > 1 else {})}] if tool else []
                one = {"session_id": "call-%d" % n, "external_event_id": "%d-%d" % (n, i), "reference_idn": kind, "arguments": given,
                       "datetime": "2026-12-20T10:00:%02d.%03d000Z" % (int(at), round(at % 1 * 1000))}
                events += [dict(one, arguments=[]), one, one]  # each flow stores it again
        found = h.Health({PRIVATE + "cv2_contract": contract, PRIVATE + "cv2_install_report": {"ran": ran}}, None, [], events[::-1], silent)
        found.spoken()
        return [" ".join(f) for f in found.out]

    def test_words_before_a_tool_are_counted_in_the_calls(self):
        heard, starts, ends, tool = "user_speech_ended", "agent_speech_started", "agent_speech_ended", "tool_called"
        says = [(1, heard), (1.6, starts), (3.1, tool, "check_table"), (3.4, ends), (5, starts)]
        quiet = [(0, starts), (0.5, ends), (1.1, heard), (1.7, tool, "check_table"), (4.2, starts)]
        self.assertEqual(self.spoken(*says, calls=5), ["LOOK H4  the agent spoke before 5 of 5 tool calls (100%)"])
        out = self.spoken(*quiet, calls=5)
        self.assertIn("RED H4  no words before the tool: check_table 5 of 5; the caller waited up to 3.1 s for a word", out)
        self.assertTrue(self.spoken(*quiet, calls=4)[1].startswith("LOOK"))  # too few for a share
        self.assertTrue(self.spoken(*quiet, *[(t + 10, *rest) for t, *rest in says], calls=3)[1].startswith("RED"))
        over = [(1, heard), (1.6, starts), (2, heard), (2.2, tool, "check_table"), (3, ends)]  # "mhm" while the agent speaks
        self.assertIn("5 of 5", self.spoken(*over, calls=5)[0])
        self.assertIn("0 of 5", self.spoken(*over[:-1], calls=5)[0])  # the ends of speech were not read

    def test_tools_that_may_be_silent_are_not_counted(self):
        def tool(name, given=None):
            return self.spoken((1, "user_speech_ended"), (1.6, "tool_called", name, given or {}), (3, "agent_speech_started"))
        for name, given in (("record_name", None), ("route_emergency", None), ("route_call", {"emergency": True}), ("route_call", {"reason": "Crisis line"})):
            self.assertIn("no tool call that needs words", " ".join(tool(name, given)), name)
        self.assertIn("route_call 1 of 1", " ".join(tool("route_call", {"emergency": False, "department": "Dental"})))
        rows = (1, "user_speech_ended"), (1.6, "tool_called", "next_line"), (3, "agent_speech_started")
        self.assertIn("next_line 1 of 1", " ".join(self.spoken(*rows)))
        self.assertNotIn("next_line", " ".join(self.spoken(*rows, silent=["next_line"])))
        listens = {"native_tools": {"next_line": {"answer_scheduling": {"when_result_has": {"listen": "SILENT"}}}}}
        self.assertNotIn("next_line", " ".join(self.spoken(*rows, contract=dict(CONTRACT, **listens))))

    def test_events_that_prove_nothing_are_named(self):
        rows = (1, "user_speech_ended"), (1.6, "tool_called", "check_table"), (3, "agent_speech_started")
        self.assertIn("no tool call that needs words", " ".join(self.spoken(*rows, ran="2026-12-21T08:00:00")))
        self.assertIn("no tool call that needs words", " ".join(self.spoken(*rows[:2])))
        self.assertIn("without the tool's name", " ".join(self.spoken(rows[0], (1.6, "tool_called"), rows[2])))
        used = call(*TALK[:4], (10, "agent", "System log: Tool called - check_table"), *TALK[4:])
        self.assertIn("--events", self.look("H4", calls=[used])[0])

    def test_the_web_chat_looks_like_the_business(self):
        site = {"project_business_website_url": "https://www.harbor.example/menu", h.AGENT + "chat_greeting_phrase": "Hello, how can I help?"}
        good = {"color": "#A01020", "client_website_url": "harbor.example", "agent_name": "Sam", "greeting_phrase": "Hello,  how can I help?"}

        def out(change=None, settings=site, every=("newo_chat/chat",)):
            chat = None if change is None else {"chat": {k: v for k, v in dict(good, **change).items() if v is not None}}
            health = h.Health(dict(GOOD, **settings), {"all": list(every), "chat": chat}, [])
            health.chat_widget()
            return [" ".join(f) for f in health.out]
        self.assertEqual(out({}), [])
        self.assertEqual(out({"client_website_url": "https://order.harbor.example"}), [])
        self.assertEqual(out({"client_website_url": "https://www.harbor.example, https://portal.newo.ai"}), [])
        for change, level, text in (({"color": ""}, "RED", "has no colour"), ({"color": "red"}, "RED", "#RRGGBB"), ({"color": "#FFCC00"}, "LOOK", "hard to read"),
                                    ({"client_website_url": "https://other.example"}, "RED", "other.example"), ({"agent_name": "Mia"}, "RED", "agent_name"),
                                    ({"greeting_phrase": "Welcome to the other one"}, "RED", "greeting_phrase"), ({"color": None}, "LOOK", "not read: color")):
            found = out(change)
            self.assertEqual(len(found), 1, change)
            self.assertTrue(found[0].startswith(level + " H39") and text in found[0], found)
        self.assertNotIn("Welcome", out({"greeting_phrase": "Welcome to the other one"})[0])
        self.assertIn("was not read", out()[0])
        self.assertEqual(out(every=("program_timer/notification_timer",)), [])
        self.assertTrue(out({"color": "", "client_website_url": ""}, settings={})[0].startswith("LOOK"))
        builder = {"color": "", "client_website_url": "https://builder.newo.ai, https://portal.newo.ai", "agent_name": "", "greeting_phrase": ""}

        def named(name, **change):
            health = h.Health(dict(GOOD, **site), {"all": ["newo_chat/" + name], "chat": {name: dict(builder, **change)}}, [])
            health.chat_widget()
            return [" ".join(f) for f in health.out]
        for name in h.PLATFORM_CHATS:
            self.assertEqual(named(name), [])  # the builder's own chat: nobody who visits the business sees it
            self.assertTrue(named(name, client_website_url="https://other.example"))  # the same name on a business page is checked
        self.assertEqual(len(named("newo_chat")), 2)  # the chat of the business left on the builder's page stays a finding
        self.assertAlmostEqual(h.contrast("#000000"), 21, 1)
        self.assertAlmostEqual(h.contrast("#FFFFFF"), 1, 2)

    def test_silence_before_any_line(self):
        for rows, line in (([(0, "agent", "Hi."), (5, "user", "Saturday."), (7, "agent", "Saturday, let me look."), (47, "agent", "It is free.")], "agent's line at 10:00:47"),
                           ([(0, "agent", "Hi."), (9, "user", "Saturday."), (30, "user", "Hello? Are you there?"), (32, "agent", "Yes.")], "caller's line at 10:00:30"),
                           ([(0, "agent", "Hi."), (5, "user", "Saturday."), (7, "agent", "Let me look."), (40, "user", "Hello?")], "caller's line at 10:00:40"),
                           ([(0, "agent", "Hi."), (5, "user", "Saturday."), (6, "agent", "THOUGHTS: a table"), (35, "agent", "It is free.")], "agent's line at 10:00:35")):
            self.assertIn(line, " ".join(self.look("H4", calls=[call(*rows)])))
            newest_first = dict(call(*rows), messages=call(*rows)["messages"][::-1])
            self.assertIn(line, " ".join(self.look("H4", calls=[newest_first])))
        thinks = [(0, "agent", "Hi."), (5, "user", "A table."), (7, "agent", "For which day?"), (40, "user", "Saturday."), (42, "agent", "For how many?"), (70, "agent", "Are you there?")]
        self.assertEqual(self.look("H4", calls=[call(*thinks)]), [])  # the caller thinks

    def test_what_was_not_read_is_said(self):
        for bad in ({"error": "not found"}, {"id": "x", "messages": []}, ["x"]):
            self.assertIn("1 of 1 files hold no conversation", " ".join(self.look("H19", calls=[bad])))
        settings = {k: v for k, v in GOOD.items()}
        empty = h.Health(settings, {"voice": {n: {} for n in h.VOICE}, "all": None}, [call(*TALK)]).run()
        text = " ".join("%s %s" % f for f in empty)
        for part in ("newo_voice_connector: not read: v2v_mode", "newo_voice_connector_web: not read: v2v_mode", "H3  the list of all connectors was not given"):
            self.assertIn(part, text)
        self.assertEqual([f for f in self.look("H14") if "not read" in f], [])

    def test_a_hidden_value_is_not_an_empty_one(self):
        greeting = PRIVATE + "voice_greeting_phrase"
        self.assertEqual(self.red("H15", change={greeting: "***"}), [])
        self.assertIn("not read", self.look("H15", change={greeting: "***"})[0])
        self.assertIn("not read", self.look("H15", drop=[greeting])[0])
        studio = {"part": "greeting", "body": json.dumps({"text": "Welcome to an older name."}), "offset": 0, "next_offset": None}
        self.assertIn("older greeting", self.red("H15", change={greeting: studio, h.AGENT + "voice_greeting_phrase": "Welcome to Harbor Grill."})[0])
        self.assertEqual(self.red("H15", change={greeting: dict(studio, body=json.dumps({"text": "Welcome to Harbor Grill."})), h.AGENT + "voice_greeting_phrase": "Welcome to Harbor Grill."}), [])
        none = dict(self.SPANISH, **{h.TRANSLATED: {"error": {"code": "not_found", "message": "none"}}})
        self.assertIn("no translation report", " ".join(self.red("H29", change=none)))
        self.assertIn("not read", " ".join(self.look("H29", change=dict(none, **{h.TRANSLATED: {"error": {"code": "busy"}}}))))
        spanish = dict(self.SPANISH, **{h.TRANSLATED: "***"})
        self.assertEqual([f for f in self.red("H29", change=spanish) if "phrase" not in f], [])
        self.assertIn("not read", " ".join(self.look("H29", change=spanish)))
        self.assertEqual(self.red("H6", change={"emergency": "***"}), [])

    def test_the_spoken_greeting_has_the_phonetic_name(self):
        said, ready = h.AGENT + "voice_greeting_phrase", PRIVATE + "voice_greeting_phrase"
        names = {"project_business_name": "Harbor Grill", "project_business_name_phonetic": "Harber Gril"}
        text = "Harbor Grill, this is Sam."
        spoken = "This call may be recorded. " + text.replace("Harbor Grill", "Harber Gril")
        self.assertEqual(self.red("H15", change=dict(names, **{said: text, ready: spoken})), [])
        for old in (text, spoken.replace("Sam", "Max")):  # the setup has not run since the phonetic name, or since the new text
            self.assertIn("older greeting", self.red("H15", change=dict(names, **{said: text, ready: old}))[0])

    def test_a_phone_without_a_greeting(self):
        greeting = PRIVATE + "voice_greeting_phrase"
        for none in ("", {"error": {"code": "not_found", "message": "none"}}):
            self.assertIn("no greeting", self.red("H15", change={greeting: none})[0])
        chat = ["%s %s" % f for f in h.Health(dict(GOOD, **{greeting: ""}), None, []).run()]
        self.assertEqual([f for f in chat if f.startswith("RED H15")], [])
        self.assertIn("no greeting", " ".join(f for f in chat if f.startswith("LOOK H15")))

    def test_a_row_without_a_time(self):
        rows = call(*TALK)
        rows["messages"][-1]["datetime"] = None
        self.assertEqual([f for f in self.found(calls=[rows]) if f.startswith("RED")], [])

    def test_nothing_that_was_said_is_printed(self):
        said = "I have 650 555 0142 for John Smith, is that right?"
        rows = [(0, "agent", said), (2, "user", "It's John Smith, 650 555 0142"), (40, "agent", said), (41, "agent", "<no speech> John Smith")]
        out = " ".join(self.found(calls=[call(*rows)]))
        self.assertIn("the same line twice", out)
        for private in ("John", "555"):
            self.assertNotIn(private, out)

    def test_no_address_is_printed(self):
        self.assertNotIn("sam@example.com", " ".join(self.found(change={"project_business_manager_email": "sam@example.com"})))


if __name__ == "__main__":
    unittest.main()

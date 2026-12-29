"""python3 -m unittest test_health_check   (in this folder)"""
import copy
import json
import unittest

import health_check as h

SET, PRIVATE = h.SET, h.PRIVATE
VOICE = {"v2v_mode": "genai", "genai_v2v_model": "gemini-3.8-live", h.HEARS: "en-US", h.SPEAKS: "en-US", "v2v_mode_user_stt": "None", "genai_v2v_voice": "Alnilam",
         "background_sound_enabled": "True", "voice_filter_krisp_noise_suppression_level": "100.0"}
CONTRACT = {
    "scenarios": {"scenario_main": {"phases": [{"step": "Ask for the day."}]}},
    "native_tools": {"record_user_phone": {}, "check_table": {"target": "tool_check", "commit": {"phrases": {"English": "Saturday at seven, let me look."}}}},
    "platform_tools": {"tool_check": {"enabled": True, "commit": {"phrases": {"English": "x"}}, "consumes_required": ["day"], "idempotency": "once"}}}
GOOD = {
    PRIVATE + "cv2_contract": CONTRACT, PRIVATE + "cv2_scenario_texts": {"scenario_main": {"body": "Call [[emergency]]."}}, "emergency": "911",
    PRIVATE + "cv2_install_report": {"installed": True, "ran": "2026-12-20T10:00:00", "ignored_layer_keys": [], "flag_warnings": []},
    SET + "voice_session_close_after_call_s": "", SET + "voice_session_close_after_goodbye_s": "", SET + "test_mode": "True",
    SET + "conversation_session_timeout_unfinished_chat": "580", h.AGENT + "primary_language": "English",
    h.BOOK: "https://docs.google.com/spreadsheets/d/x", h.AGENT + "gender": "male", h.AGENT + "name": "Sam",
    h.AGENT + "voice_greeting_phrase": "Harbor Grill, this is Sam.", PRIVATE + "voice_greeting_phrase": "Harbor Grill, this is Sam."}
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

    def test_a_healthy_agent_has_no_red_line(self):
        self.assertEqual([f for f in self.found() if f.startswith("RED")], [])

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

    def test_an_empty_placeholder(self):
        self.assertTrue(self.red("H6", change={"emergency": " "}))
        self.assertTrue(self.look("H6", drop=["emergency"]))

    def test_timings(self):
        self.assertTrue(self.red("H11", change={h.AFTER_CALL: "300"}))
        self.assertTrue(self.red("H11", change={h.AFTER_GOODBYE: "60"}))
        old = SET + "conversation_session_timeout_unfinished_voice"
        self.assertTrue(self.red("H11", drop=[h.AFTER_CALL], change={old: "300"}))
        self.assertTrue(self.look("H11", drop=[h.AFTER_CALL], change={old: "90"}))
        self.assertEqual(self.red("H11", change={old: "300"}), [])  # not read when the new setting is there
        self.assertTrue(self.look("H12", change={SET + "conversation_session_timeout_unfinished_chat": "60"}))

    def test_a_call_that_stays_open(self):
        late = TALK[:-1] + [(200, "agent", "System log: Session ended.")]
        self.assertTrue(self.red("H11", calls=[call(*late)]))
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
        self.assertTrue(self.red("H25", drop=[h.BOOK]))

    def test_an_old_greeting_and_a_refused_transfer(self):
        self.assertTrue(self.red("H15", change={h.AGENT + "voice_greeting_phrase": "Welcome to Harbor Grill."}))
        self.assertTrue(self.red("H17", change={SET + "routing_directory": {"destinations": {}}}))

    def test_what_a_call_shows(self):
        slow = TALK[:4] + [(30, "agent", "Saturday is free.")]
        self.assertIn("Saturday.", self.look("H4", calls=[call(*slow)])[0])
        self.assertEqual(self.look("H4"), [])
        self.assertTrue(self.red("H6", calls=[call((0, "agent", "Call [[emergency]] now."))]))
        self.assertTrue(self.red("H5", calls=[call((0, "agent", "..."))]))
        self.assertTrue(self.red("H14", calls=[call((0, "agent", "Hello."), (4, "agent", "Hello?"), (9, "agent", "Are you there?"))]))
        self.assertTrue(self.look("H19", calls=[]))

    def test_the_words_of_the_rule_instead_of_the_digits(self):
        for said in ("Is the number ending in the last four digits right?", "¿El número terminado en los últimos cuatro dígitos es correcto?"):
            self.assertTrue(self.red("H20", calls=(call(*TALK[:2], (7, "agent", said), *TALK[4:]),)))
        for said in ("Is the number ending in 0199 right?", "Please tell me the last four digits of your card.", "What are the last four digits?"):
            self.assertEqual(self.red("H20", calls=(call(*TALK[:2], (7, "agent", said), *TALK[4:]),)), [])

    def test_no_address_is_printed(self):
        self.assertNotIn("sam@example.com", " ".join(self.found(change={"project_business_manager_email": "sam@example.com"})))


if __name__ == "__main__":
    unittest.main()

import contextlib
import io
import json
import os
import pathlib
import tempfile
import time
import unittest
from unittest import mock

import build

IDN = "C_NE_EXAMPLE"
DIALOGS = {"values": [["SDU-01 · HAPPY PATH · hours", "", "", "", "", "", "", "", "", "R-01"], ["SDU-01.1", "", "", "Agent", "How can I help?"],
                      ["SDU-01.2", "", "", "User", "When do you open?"]]}
PLAN = {"decided": True, "start": "", "actions": [], "fields": [], "repeats": [], "dialogs": ["SDU-01"]}
LAYER = {"blocks": {"x": {"text": "y"}}}


def report(ran):
    return json.dumps({"installed": True, "ran": ran})


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.p = build.Project(self.temp.name)

    def start(self, **more):
        self.p.state = {"idn": IDN, "org": "o", "name": "Mia", "channel": "voice", "language": "English", "yes": {"words": "yes"}, **more}
        self.p.save()

    def account(self, ran, layer=None, name="settings", **more):
        self.p.write("platform/%s.json" % name, {build.HIDDEN["report"]: report(ran), build.LAYER: json.dumps(layer or {}), **more})

    def ready(self):
        """All files up to the layer."""
        self.start()
        self.p.write("contract/dialogs.json", DIALOGS)
        self.p.write("contract/plan.json", PLAN)
        self.p.write("contract/blocks.json", {"channel": "voice", "language": "English", "blocks": {}})
        self.p.write("contract/layer.json", LAYER)

    def step(self):
        return build.look(self.p)

    def test_the_steps_open_one_after_another(self):
        self.p.state = {"idn": IDN}
        self.assertEqual(self.step()[0], 1)
        self.start()
        self.assertEqual(self.step()[0], 2)
        self.p.write("contract/dialogs.json", DIALOGS)
        self.assertEqual(self.step()[0], 3)
        self.p.write("contract/plan.json", {**PLAN, "decided": False})
        self.p.write("contract/blocks.json", {"blocks": {"phone": {"facts": {"who": "<who>"}}}})
        number, missing, _ = self.step()
        self.assertEqual((number, len(missing)), (3, 2))

    def test_a_dialog_without_a_translation(self):
        self.start(language="Spanish")
        self.p.write("contract/dialogs.json", DIALOGS)
        self.assertEqual(self.step()[:2], (2, ["SDU-01 has no translation"]))

    def test_no_install_without_the_state_before(self):
        self.ready()
        self.account("2026-01-01T10:00:00")
        number, missing, then = self.step()
        self.assertEqual((number, then), (4, "build.py read --before"))
        self.assertTrue(build.gate(self.p, "install", number))
        self.account("2026-01-01T10:00:00", name="settings.before")
        self.assertEqual(self.step()[0], 5)
        self.assertFalse(build.gate(self.p, "install", 5))
        self.assertTrue(build.gate(self.p, "test", 5))

    def test_a_later_change_of_the_plan_closes_the_install(self):
        self.ready()
        self.account("2026-01-01T10:00:00", name="settings.before")
        os.utime(str(self.p.path("contract/layer.json")), (time.time() - 60,) * 2)
        self.assertEqual(self.step()[0], 4)

    def test_red_lines_and_the_way_past_them(self):
        self.ready()
        self.account("2026-01-01T10:00:00", name="settings.before")
        self.account("2026-01-01T11:00:00", LAYER)
        with mock.patch.object(build.Project, "tool", return_value=(1, ["RED  H3 a wrong hour", "1 RED, 0 LOOK"])):
            self.assertEqual(self.step()[0], 5)
            self.p.state["aside"] = [{"line": "H3 a wrong", "why": "the text says it"}]
            self.assertGreater(self.step()[0], 5)

    def test_what_an_install_resets_comes_back(self):
        name = build.SET + "test_mode"
        self.start()
        self.account("2026-01-01T10:00:00", name="settings.before", **{name: "True", build.SET + "a": "1", build.PRIVATE + "x": "1"})
        self.account("2026-01-01T11:00:00", **{name: "False", build.SET + "a": "2", build.PRIVATE + "x": "2"})
        self.p.state["planned"] = {build.SET + "a": "2"}
        self.assertEqual(build.resets(self.p), [(name, "True", "False")])
        build.step_reset(self.p)
        self.assertEqual(self.p.json("platform/restore.json"), {"updates": [{"idn": name, "value": "True"}]})

    def chat(self, file, install, started, grades, **more):
        self.p.write("runs/%s.json" % file, {"customer": IDN, "channel": "chat", "kind": "full", "build": install,
                                             "started": started, "results": [{"id": case, "grade": grade} for case, grade in grades.items()], **more})

    def test_only_full_results_from_the_target_build_count_and_rates_stay_separate(self):
        self.ready()
        installed, old, after = "2026-01-02T00:00:00Z", "2026-01-01T00:00:00Z", "2026-01-03T00:00:00Z"
        self.account(installed, LAYER)
        self.chat("old", old, after, {"SDU-01": "Success A"})
        self.chat("wrong-agent", installed, after, {"SDU-01": "Success A"}, customer="C_NE_OTHER")
        self.chat("smoke", installed, after, {"SDU-01": "Success A"}, kind="smoke")
        self.assertIn("chat cases without a full-run grade on this build: SDU-01", build.step_full(self.p)[0])
        self.chat("full", installed, after, {"SDU-01": "Fail"})
        voice = {"case": "SDU-01", "grade": "Success B", "session": "s", "customer": IDN, "build": installed,
                 "channel": "voice", "kind": "full", "run_id": "voice 1", "at": after}
        self.p.state["results"] = [{**voice, "kind": "smoke"}]
        self.assertIn("voice cases without a full-run grade on this build: SDU-01", build.step_full(self.p)[0])
        self.p.state["results"] = [voice]
        self.assertTrue(build.step_full(self.p)[0])
        self.assertEqual(self.p.rate, "chat: 0% (0 of 1), voice: 100% (1 of 1)")
        self.chat("full", installed, after, {"SDU-01": "Success A"})
        self.assertEqual(build.step_full(self.p)[0], [])

    def test_two_incomplete_runs_cannot_complete_one_regression(self):
        self.ready()
        self.p.state["channel"] = "chat"
        dialogs = {"values": DIALOGS["values"] + [["SDU-02 · hours"], ["SDU-02.1", "", "", "User", "Are you open?"]]}
        self.p.write("contract/dialogs.json", dialogs)
        installed = "2026-01-02T00:00:00Z"
        self.account(installed, LAYER)
        self.chat("older", installed, "2026-01-03T00:00:00Z", {"SDU-01": "Success A"}, run_id="one")
        self.chat("newer", installed, "2026-01-04T00:00:00Z", {"SDU-02": "Success A"}, run_id="two")
        self.assertIn("chat cases without a full-run grade on this build: SDU-01", build.step_full(self.p)[0])

    def test_a_failed_check_process_keeps_the_install_step_open(self):
        self.ready()
        self.account("2026-01-01T10:00:00", name="settings.before")
        self.account("2026-01-01T11:00:00", LAYER)
        results = [(0, ["0 RED, 0 LOOK"]), (1, ["Traceback"]), (1, ["Error"])]
        with mock.patch.object(build.Project, "tool", side_effect=results):
            self.assertEqual(self.step()[:2], (5, ["blocks.py did not complete: Traceback", "health_check.py did not complete: Error"]))

    def sampled(self):
        """A project made from a sample of the library."""
        self.start()
        self.p.write("contract/dialogs.json", DIALOGS)
        self.p.write("contract/base.json", {"sample": "x/y", "version": "1.0.0", "facts": {}, "changes": []})
        self.p.write("contract/base/layer.json", LAYER)
        self.p.write("contract/settings.json", {"_comment": "x", build.SET + "a": "True"})
        self.p.write("contract/layer.json", LAYER)

    def test_an_agent_made_from_a_sample_needs_no_plan(self):
        self.sampled()
        self.assertEqual(self.step()[::2], (4, "build.py read --before"))
        self.p.write("contract/layer.json", {"blocks": {"x": {"text": "z"}}})
        number, missing, _ = self.step()
        self.assertEqual((number, len(missing)), (3, 1))
        self.assertIn("blocks.x.text differs from the base", missing[0])

    def test_the_install_of_a_sample_takes_its_settings_along(self):
        self.sampled()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.make_layer(self.p), 0)
        written = {u["idn"]: u["value"] for u in self.p.json("contract/install.json")["updates"]}
        self.assertEqual(written, {build.SET + "a": "True", build.LAYER: json.dumps(LAYER)})
        self.account("2026-01-01T10:00:00")  # an account that does not know one of the names: that one is created, not written
        with contextlib.redirect_stdout(io.StringIO()):
            build.make_layer(self.p)
        new = [u["idn"] for u in self.p.json("contract/create.json")]
        self.assertIn(build.SET + "a", new)
        self.assertEqual(set(), set(new) & {u["idn"] for u in self.p.json("contract/install.json")["updates"]})
        self.account("2026-01-01T10:00:00", name="settings.before")
        self.account("2026-01-01T11:00:00", LAYER)
        self.assertEqual(build.resets(self.p), [(build.SET + "a", "True", None)])
        self.account("2026-01-01T11:00:00", LAYER, **{build.SET + "a": "True"})
        self.assertEqual(build.resets(self.p), [])

    def command(self, *words):
        with mock.patch.object(build.sys, "argv", ["build.py", *words, "--dir", self.temp.name]), contextlib.redirect_stdout(io.StringIO()):
            build.main()
        self.p = build.Project(self.temp.name)

    def test_a_new_agent_writes_no_analysis_after_a_call(self):
        self.command("start", "--idn", IDN)
        self.assertEqual(self.p.wanted(), build.NO_ANALYSIS)
        self.account("2026-01-01T10:00:00", name="settings.before", **build.NO_ANALYSIS)
        self.account("2026-01-01T11:00:00", **{**build.NO_ANALYSIS, build.CLOSE_AT_HANGUP: "True"})  # the install put one of them back
        self.assertEqual(build.resets(self.p), [(build.CLOSE_AT_HANGUP, "False", "True")])
        self.command("start", "--analysis", "R-12")
        self.assertEqual(self.p.wanted(), {build.ANALYSIS: "True", build.CLOSE_AT_HANGUP: "False"})
        self.command("start", "--name", "Mia")
        self.assertEqual(self.p.state["analysis"], "R-12")

    def test_the_health_check_of_the_build_knows_what_the_requirements_ask(self):
        for analysis, words in ((None, []), ("off", ["--new-agent"]), ("R-12", ["--new-agent", "--analysis", "R-12"])):
            self.ready()
            self.start(**({"analysis": analysis} if analysis else {}))
            self.account("2026-01-01T10:00:00", name="settings.before")
            self.account("2026-01-01T11:00:00", LAYER)
            with mock.patch.object(build.Project, "tool", return_value=(0, ["0 RED, 0 LOOK"])) as tool:
                self.step()
            given = next(c.args for c in tool.call_args_list if c.args[0] == "health_check.py")
            self.assertEqual(words, [x for x in given if x in ("--new-agent", "--analysis", "R-12")])

    def test_the_health_check_reads_the_projects_beside_the_template(self):
        self.assertEqual([], self.p.code())
        self.p.path("code").mkdir(parents=True)
        self.assertEqual(["none"], self.p.code())
        self.p.path("mock").mkdir()
        self.p.path("mock/HandleSkill.nsl").write_text("x", encoding="utf-8")
        self.assertEqual([str(self.p.path("mock"))], self.p.code())
        self.p.path("connection").mkdir()
        self.p.path("connection/adapter.py").write_text("x", encoding="utf-8")
        self.assertEqual([str(self.p.path("connection")), str(self.p.path("mock"))], self.p.code())

    def test_a_build_from_before_the_rule_keeps_its_analysis(self):
        self.start()
        self.command("start", "--name", "Mia")
        self.assertEqual(self.p.wanted(), {})

    def test_the_install_of_a_new_agent_from_a_sample_switches_the_analysis_off(self):
        self.sampled()
        self.p.state["analysis"] = "off"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.make_layer(self.p), 0)
        written = {u["idn"]: u["value"] for u in self.p.json("contract/install.json")["updates"]}
        self.assertEqual({**written, **build.NO_ANALYSIS}, written)

    def test_mcp_snapshot_keeps_the_unmasked_report_and_layer(self):
        self.ready()
        self.p.write("platform/settings.json", {"attributes": [
            {"idn": build.HIDDEN["report"], "value": "***"},
            {"idn": build.LAYER, "value": '{"blocks":{"old":{}}}'},
        ]})
        ran = "2026-01-01T10:00:00"
        self.p.write("platform/report.json", {"ran": ran, "installed": True})
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.read_account(self.p, True, from_files=True), 0)
        self.assertEqual(self.p.report(self.p.settings("platform/settings.before.json"))["ran"], ran)
        self.assertEqual(self.p.json("platform/live_layer.json"), {"blocks": {"old": {}}})
        self.assertEqual(self.step()[0], 5)

    def test_another_agent_is_read_from_the_answers_of_studio_without_starting_a_build(self):
        answer = {"part": "install_report", "body": json.dumps({"ran": "2026-01-01T10:00:00"}), "offset": 0, "total_chars": 30, "next_offset": None,
                  "organization_id": "o"}
        body = json.dumps({"data": {"attributes": [
            {"idn": build.HIDDEN["report"], "value": "***"},
            {"idn": build.HIDDEN["contract"], "value": "***"},
            {"idn": build.CHAT_VERSION, "value": "True"},
            {"idn": build.LAYER, "value": json.dumps(LAYER)},
        ]}})
        settings = {"http": "HTTP 200 GET /api/v1/bff/customer/attributes", "status": 200,
                    "content_type": "application/json", "body": body, "offset": 0,
                    "total_chars": len(body), "next_offset": None}
        self.p.write("platform/settings.json", settings)
        self.p.write("platform/report.json", answer)
        self.p.write("platform/contract.json", {**answer, "part": "contract", "body": json.dumps({"fields": {"x": {}}})})
        self.p.write("platform/greeting.json", {**answer, "part": "greeting", "body": json.dumps({"text": "Harbor Grill, hello."})})
        self.p.write("platform/translation.json", {"error": {"code": "not_found", "message": "This agent has no stored translation_report."}})
        words = ["build.py", "read", "--from-files", "--idn", "C_NE_OTHER", "--dir", self.temp.name]
        with mock.patch.object(build.sys, "argv", words), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.main(), 0)
        self.assertFalse(self.p.path(build.STATE).exists())
        self.assertEqual(self.p.json("platform/contract.json"), {"fields": {"x": {}}})
        self.assertEqual(self.p.report(self.p.settings())["ran"], "2026-01-01T10:00:00")
        self.assertEqual(self.p.settings()[build.CHAT_VERSION], "True")
        self.assertEqual(self.p.json("platform/live_layer.json"), LAYER)
        for invalid in ({"next_offset": 10}, {"offset": 10}, {"status": 403}, {"body": "{}"}, {"body": None}):
            with self.subTest(invalid=invalid):
                self.p.write("platform/settings.json", {**settings, **invalid})
                with mock.patch.object(build.sys, "argv", words), self.assertRaises(SystemExit):
                    build.main()
                self.assertEqual(self.p.json("platform/live_layer.json"), LAYER)
        self.start()
        with mock.patch.object(build.sys, "argv", words), self.assertRaises(SystemExit) as stop:
            build.main()
        self.assertIn(IDN, str(stop.exception))

    def test_a_voice_agent_needs_a_call_unless_the_test_caller_cannot_run(self):
        self.ready()
        install = "2026-01-01T00:00:00"
        self.account(install, LAYER)
        self.chat("full", install, "2026-01-03T00:00:00Z", {"SDU-01": "Success A"})
        self.assertIn("no call yet", build.step_smoke(self.p)[0][0])
        self.p.state["no_assessor"] = "declined"  # the name of older projects
        self.assertEqual(build.step_smoke(self.p)[0], [])
        del self.p.state["no_assessor"]
        self.p.state["no_test_caller"] = "not open for this organization"
        self.assertEqual(build.step_smoke(self.p)[0], [])
        self.assertIn("invite the user's own calls", build.step_full(self.p)[1])
        self.assertTrue(build.step_full(self.p)[0])

    def test_a_sample_without_a_text_run_asks_for_calls_only(self):
        self.ready()
        install = "2026-01-01T00:00:00Z"
        self.account(install, LAYER)
        self.p.write("contract/base.json", {"sample": "x/y", "no_text_run": "only the line shows the pauses"})
        self.assertIn("no graded call on this build", build.step_smoke(self.p)[0][0])
        row = {"case": "SDU-01", "grade": "Success A", "session": "s", "customer": IDN, "build": install, "channel": "voice", "run_id": "r"}
        self.p.state["results"] = [{**row, "kind": "smoke", "at": "2026-01-03T00:00:00Z"}]
        self.assertEqual([], build.step_smoke(self.p)[0])
        self.assertEqual(["voice cases without a full-run grade on this build: SDU-01", ], build.step_full(self.p)[0][:1])
        self.p.state["results"] = [{**row, "kind": "full", "at": "2026-01-03T00:00:00Z"}]
        self.assertEqual([], build.step_full(self.p)[0])

    def test_a_whole_contract_of_a_sample_is_installed_too(self):
        self.sampled()
        self.p.write("contract/industry.json", {"native_tools": {}})
        self.assertTrue(build.pending(self.p, {build.LAYER: json.dumps(LAYER)}))
        self.assertFalse(build.pending(self.p, {build.LAYER: json.dumps(LAYER), build.INDUSTRY: '{"native_tools": {}}'}))

    def test_with_the_chat_version_on_the_text_run_plays_the_t_cases(self):
        self.ready()
        install, at = "2026-01-01T00:00:00", "2026-01-03T00:00:00Z"
        self.account(install, LAYER, **{build.CHAT_VERSION: "True"})
        for step in (build.step_smoke, build.step_full):
            self.assertIn("no (T) dialog", " ".join(step(self.p)[0]))
        with mock.patch.object(build, "parse_dialogs", return_value=[{"id": "SDU-01"}, {"id": "SDU-02(T)"}]):
            self.chat("words", install, at, {"SDU-01": "Success A"})
            self.assertIn("0 graded text conversations", build.step_smoke(self.p)[0][0])
            self.chat("full", install, "2026-01-04T00:00:00Z", {"SDU-02 (T)": "Success A"})
            self.assertIn("no call yet", build.step_smoke(self.p)[0][0])
            missing = " ".join(build.step_full(self.p)[0])
            self.assertIn("voice cases without a full-run grade on this build: SDU-01", missing)
            self.assertNotIn("chat cases", missing)
            self.assertNotIn("SDU-02", missing)

    def test_a_case_with_two_calls_needs_no_chat_that_nobody_can_play(self):
        self.ready()
        install, at = "2026-01-01T00:00:00Z", "2026-01-03T00:00:00Z"
        self.account(install, LAYER)
        self.p.write("contract/dialogs.json", {"values": DIALOGS["values"] + [["SDU-02 · call back"], ["SDU-02.1", "", "", "User", "Hello?"],
                     ["SDU-02.2", "", "", "", "[The line drops. The caller calls back 45 s later.]"], ["SDU-02.3", "", "", "User", "Me again."]]})
        self.chat("full", install, at, {"SDU-01": "Success A"})
        self.assertEqual(build.step_full(self.p)[0], ["voice cases without a full-run grade on this build: SDU-01, SDU-02"])
        self.p.write("sheet/text.json", {"sheets": [{"properties": {"title": "Test Cases"}, "data": [{"startRow": 8, "rowData": [
            {"values": [{"formattedValue": "SDU-01"}, {}, {"formattedValue": "U: Hi"}]},
            {"values": [{"formattedValue": "SDU-03"}, {}, {"formattedValue": "U: Hi\n[call 1 ends; call 2 starts 60 s later from the same number]\nU: Me again."}]}]}]}]})
        self.assertEqual(build.step_full(self.p)[0], ["voice cases without a full-run grade on this build: SDU-01, SDU-03"])
        self.p.path("sheet/text.json").unlink()
        self.p.state["channel"] = "chat"
        missing, then = build.step_full(self.p)
        self.assertEqual(missing, ["chat cases without a full-run grade on this build: SDU-02"])
        self.assertIn("play both chats of SDU-02 by hand", then)
        self.assertIn('--run-id "%s"' % at, then)
        self.p.state["results"] = [{"case": "SDU-02", "grade": "Success A", "session": "s", "customer": IDN, "build": install,
                                    "channel": "chat", "kind": "full", "run_id": at, "at": "2026-01-03T01:00:00Z"}]
        self.assertEqual(build.step_full(self.p)[0], [])

    def test_a_full_chat_run_matches_the_legacy_id_in_the_book(self):
        self.ready()
        install = "2026-01-01T00:00:00"
        self.account(install, LAYER, **{build.CHAT_VERSION: "True"})
        self.p.write("sheet/text.json", {"sheets": [{"properties": {"title": "Test Cases"}, "data": [
            {"startRow": 8, "rowData": [
                {"values": [{"formattedValue": "SDU-01"}]},
                {"values": [{"formattedValue": "SDU-02(t)"}]},
            ]},
        ]}]})
        self.chat("full", install, "2026-01-03T00:00:00Z", {"SDU-02(T)": "Success A"})
        self.assertEqual(build.step_full(self.p)[0], ["voice cases without a full-run grade on this build: SDU-01"])

    def test_chat_only_build_suggests_chat_only_commands(self):
        self.ready()
        self.p.state["channel"] = "chat"
        self.account("2026-01-01T00:00:00", LAYER, **{build.CHAT_VERSION: "True"})
        for step in (build.step_smoke, build.step_full):
            with self.subTest(step=step.__name__):
                missing, command = step(self.p)
                self.assertTrue(missing)
                self.assertIn("--chat-agent", command)
                self.assertNotIn("voice run", command)

    def test_after_a_fix_only_what_was_broken(self):
        self.ready()
        old, new = "2026-01-02T00:00:00Z", "2026-01-04T00:00:00Z"
        self.account(new, LAYER)
        self.p.state["channel"] = "chat"
        self.chat("a", old, "2026-01-03T00:00:00Z", {"SDU-01": "Fail", "SDU-02": "Success A"})
        self.assertEqual(len(build.step_smoke(self.p)[0]), 2)
        self.chat("b", new, "2026-01-05T00:00:00Z", {"SDU-01": "Success A"}, kind="smoke")
        self.assertEqual(build.step_smoke(self.p)[0], [])

    def test_a_gate_opened_with_a_reason(self):
        self.start(opened=[{"what": "test", "why": "x", "at": build.now().isoformat()}, {"what": "full", "why": "x", "at": "2026-01-01T00:00:00Z"}])
        self.assertFalse(build.gate(self.p, "test", 2))
        self.assertTrue(build.gate(self.p, "full", 2))
        self.assertTrue(build.gate(self.p, "install", 2))

    def test_six_lines_for_the_next_session(self):
        self.start()
        with contextlib.redirect_stdout(io.StringIO()):
            build.handover(self.p)
        self.assertEqual(len(self.p.path("HANDOVER.md").read_text(encoding="utf-8").strip().split("\n")), 6)

    def test_the_account_is_read_without_its_secrets(self):
        self.start()
        attributes = {"attributes": [{"idn": "project_attributes_setting_test_mode", "value": "True"}, {"idn": "weather_api_key", "value": "k-1"}]}
        connector = {"connector_idn": "newo_voice_connector", "integration_idn": "newo_voice", "settings": [
            {"idn": "v2v_mode", "value": "genai"}, {"idn": "websocket_api_key", "value": "k-2"}]}
        chat = {"connector_idn": "chat", "integration_idn": "newo_chat", "settings": [
            {"idn": "color", "value": "#A01020"}, {"idn": "client_secret", "value": "k-3"}, {"idn": "showcase_url", "value": "k-4"}]}
        done = mock.Mock(returncode=0, stdout=json.dumps([attributes, connector, chat]), stderr="")
        with mock.patch.object(build.shutil, "which", return_value="newo"), mock.patch.object(build, "newo", return_value={"signed_in": True}), \
                mock.patch.object(build.subprocess, "run", return_value=done), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.read_account(self.p, True), 0)
        kept = "".join(f.read_text(encoding="utf-8") for f in pathlib.Path(self.temp.name).rglob("*.json"))
        self.assertNotIn("k-1", kept)
        self.assertNotIn("k-2", kept)
        self.assertNotIn("k-3", kept)
        self.assertNotIn("k-4", kept)
        self.assertIn("genai", kept)
        self.assertIn("#A01020", kept)


if __name__ == "__main__":
    unittest.main()

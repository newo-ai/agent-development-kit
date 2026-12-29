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

    def test_only_one_build_counts(self):
        self.ready()
        self.account("2026-01-02T00:00:00", LAYER)
        old = {"channel": "chat", "started": "2026-01-01T00:00:00Z", "results": [{"id": "SDU-01", "grade": "Success A"}]}
        self.p.write("runs/old.json", old)
        self.assertEqual(build.results(self.p), [])
        self.assertIn("not graded on this build: SDU-01", build.step_full(self.p)[0])
        self.p.write("runs/new.json", {**old, "started": "2026-01-03T00:00:00Z"})
        self.assertEqual(build.step_full(self.p)[0], ["no case was played by voice yet"])
        self.p.state["results"] = [{"case": "SDU-01", "grade": "Success B", "session": "s", "channel": "voice", "kind": "full", "at": "2026-01-03T01:00:00Z"}]
        self.assertEqual(build.step_full(self.p)[0], [])
        self.assertIn("100%", self.p.rate)

    def test_a_voice_agent_needs_a_call(self):
        self.ready()
        self.account("2026-01-01T00:00:00", LAYER)
        self.p.write("runs/a.json", {"channel": "chat", "started": "2026-01-03T00:00:00Z", "results": [{"id": "C%d" % i, "grade": "Success A"} for i in range(4)]})
        self.assertIn("no call yet", build.step_smoke(self.p)[0][0])
        self.p.state["channel"] = "chat"
        self.assertEqual(build.step_smoke(self.p)[0], [])

    def test_after_a_fix_only_what_was_broken(self):
        self.ready()
        self.account("2026-01-04T00:00:00", LAYER)
        self.p.state["channel"] = "chat"
        self.p.write("runs/a.json", {"channel": "chat", "started": "2026-01-03T00:00:00Z", "results": [
            {"id": "C%d" % i, "grade": "Success A" if i else "Fail"} for i in range(4)]})
        self.assertEqual(len(build.step_smoke(self.p)[0]), 2)
        self.p.write("runs/b.json", {"channel": "chat", "started": "2026-01-05T00:00:00Z", "results": [{"id": "C0", "grade": "Success A"}]})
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
        done = mock.Mock(returncode=0, stdout=json.dumps([attributes, connector]), stderr="")
        with mock.patch.object(build.shutil, "which", return_value="newo"), mock.patch.object(build, "newo", return_value={"signed_in": True}), \
                mock.patch.object(build.subprocess, "run", return_value=done), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.read_account(self.p, True), 0)
        kept = "".join(f.read_text(encoding="utf-8") for f in pathlib.Path(self.temp.name).rglob("*.json"))
        self.assertNotIn("k-1", kept)
        self.assertNotIn("k-2", kept)
        self.assertIn("genai", kept)


if __name__ == "__main__":
    unittest.main()

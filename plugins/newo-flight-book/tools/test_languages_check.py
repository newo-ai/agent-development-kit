#!/usr/bin/env python3
"""Tests of languages_check.py on invented data. Run: python3 -m unittest test_languages_check   (in the folder tools)"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

TOOL = pathlib.Path(__file__).resolve().parent / "languages_check.py"
HEAD = ["ID", "Requirement", "Phase", "Area", "Source (document, call, person, date)", "Legacy test plan IDs", "Owner", "Status (Agreed / OPEN)", "Notes"]
AGREED = "Languages: primary English; secondary Spanish; multilingual no"
SOURCE = "English: the website. Spanish: the owner, interview, 2026-12-27"


def requirements(text=AGREED, source=SOURCE, status="Agreed"):
    return {"values": [["Requirements (1)"], [], HEAD, ["R-01", text, "1", "card", source, "", "", status]]}


def dialogs(*titles):
    rows = []
    for i, title in enumerate(titles, 1):
        rows += [["SDU-%02d · %s" % (i, title)], ["Synthetic"], ["SDU-%02d.01" % i, "0", "1", "Agent", "Hello!"]]
    return {"values": rows}


def account(primary="English", secondary='["Spanish"]', multilingual="False"):
    return {"project_representative_agent_primary_language": primary, "project_representative_agent_secondary_languages": secondary,
            "project_representative_agent_multilingual": multilingual}


def voice(hears="en-US,es-US", speaks="en-US", **more):
    one = {"v2v_mode": "genai", "genai_v2v_model": "gemini-3.8-live", "genai_v2v_input_transcription_language_codes": hears,
           "genai_v2v_speech_language_code": speaks, **more}
    return {"newo_voice_connector": one, "newo_voice_connector_web": dict(one)}


BOTH = dialogs("HAPPY PATH · a table", "SPANISH · the caller speaks Spanish")


class Languages(unittest.TestCase):
    def run_tool(self, need=None, talk=BOTH, settings=None, connectors=None):
        with tempfile.TemporaryDirectory() as folder:
            args = []
            for name, data in (("", need or requirements()), ("dialogs", talk), ("settings", settings or account()), ("connectors", connectors or voice())):
                file = pathlib.Path(folder) / ((name or "requirements") + ".json")
                file.write_text(json.dumps(data), encoding="utf-8")
                args += (["--" + name] if name else []) + [str(file)]
            done = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def assertRed(self, text, **data):
        code, out = self.run_tool(**data)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def assertGreen(self, **data):
        code, out = self.run_tool(**data)
        self.assertEqual((code, "0 RED" in out), (0, True), out)
        return out

    def test_all_places_agree(self):
        self.assertIn("The languages agree.", self.assertGreen())

    def test_one_language(self):
        need = requirements("Languages: primary German; secondary none; multilingual no", "German: the website")
        self.assertGreen(need=need, talk=dialogs("HAPPY PATH · a table"), settings=account("German", "[]", ""), connectors=voice("de-DE", "de-DE"))

    def test_multilingual_without_a_wish(self):
        self.assertRed("multilingual is True and nobody asked for it", settings=account(multilingual="True"))

    def test_multilingual_needs_a_source(self):
        text = AGREED.replace("multilingual no", "multilingual yes")
        self.assertRed("multilingual (the switch) has no source", need=requirements(text), settings=account(multilingual="True"))
        said = SOURCE + ". Multilingual: the owner, \"it must answer in any language\", 2026-12-27"
        self.assertGreen(need=requirements(text, said), settings=account(multilingual="True"))
        self.assertRed("multilingual is agreed, and", need=requirements(text, said))

    def test_a_language_from_old_texts(self):
        self.assertRed("comes only from old texts", need=requirements(source="English: the website. Spanish: the old agent's prompt"))
        self.assertGreen(need=requirements(source="English: the website. Spanish: old prompt, confirmed by the owner 2026-12-27"))
        self.assertGreen(need=requirements(source="Spanish: 9 of 120 calls to the old agent"))
        for old in ("the texts of an earlier agent", "the earlier agent's settings", "the owner's old agent prompt", "the old prompt, not confirmed",
                    "old prompt, the owner has not confirmed it", "old prompt, to be confirmed by the owner"):
            self.assertRed("comes only from old texts", need=requirements(source="English: the website. Spanish: " + old))
        self.assertGreen(need=requirements(source="Spanish: the earlier agent's texts, confirmed by the owner 2026-12-27"))

    def test_a_language_without_a_source(self):
        self.assertRed("Spanish (a second language) has no source", need=requirements(source="the website"))

    def test_an_empty_source_does_not_take_the_next_one(self):
        need = "Languages: primary English; secondary Spanish, French; multilingual no"
        for source in ("Spanish:\nFrench: the owner, 2026-12-27", "Spanish: ; French: the owner, 2026-12-27", "Spanish: . French: the owner, 2026-12-27"):
            self.assertRed("Spanish (a second language) has no source", need=requirements(need, source))

    def test_an_open_row(self):
        self.assertRed("the languages are OPEN, not Agreed", need=requirements(status="OPEN"))

    def test_a_short_header(self):
        need = requirements()
        need["values"][2] = ["ID", "Requirement", "Phase", "Area", "Source", "", "Owner", "Status"]
        self.assertGreen(need=need)

    def test_no_row(self):
        self.assertRed("Requirements: no row of the form", need=requirements("The agent speaks English and Spanish"))

    def test_dialogs(self):
        self.assertRed("no dialog in which the caller speaks Spanish", talk=dialogs("HAPPY PATH · a table"))
        self.assertRed("SDU-03: the caller speaks Italian, which nobody agreed on",
                       talk=dialogs("A", "SPANISH · the caller speaks Spanish", "ITALIAN · a table"))

    def test_only_the_most_frequent_second_language_needs_a_dialog(self):
        need = requirements("Languages: primary English; secondary Spanish, French; multilingual no", SOURCE + ". French: the owner, 2026-12-27")
        out = self.assertGreen(need=need, settings=account(secondary='["French", "Spanish"]'), connectors=voice("en-US,es-US,fr-CA"))
        self.assertIn("LOOK no dialog in which the caller speaks French", out)

    def test_the_account(self):
        self.assertRed("the account's secondary languages are none, agreed are Spanish", settings=account(secondary="[]"))
        self.assertRed("the account's primary language is empty, agreed is English", settings=account(primary=""))

    def test_a_setting_that_nobody_read(self):
        for key in ("multilingual", "secondary_languages"):
            unread = account()
            del unread["project_representative_agent_" + key]
            self.assertRed("project_representative_agent_%s was not read" % key, settings=unread)
            self.assertRed("project_representative_agent_%s was not read" % key, settings={**account(), "project_representative_agent_" + key: "***"})
        self.assertGreen(settings=[{"idn": k, "value": v} for k, v in account().items()])

    def test_the_connectors(self):
        self.assertRed("newo_voice_connector listens for none", connectors=voice(""))
        self.assertRed("primary first", connectors=voice("es-US,en-US"))
        self.assertRed("listens for en-US, es-US, it-IT", connectors=voice("en-US,es-US,it-IT"))
        self.assertRed("speaks es-US, the primary language is English", connectors=voice(speaks="es-US"))
        self.assertRed("newo_voice_connector_web was not given", connectors={"newo_voice_connector": voice()["newo_voice_connector"]})

    def test_models_without_codes(self):
        self.assertIn("takes no language codes", self.assertGreen(connectors=voice("", "", v2v_mode="grok")))
        self.assertGreen(connectors=voice("", "", genai_v2v_model="gemini-live-2.5-flash"))


if __name__ == "__main__":
    unittest.main()

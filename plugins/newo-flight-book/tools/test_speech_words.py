import json
import pathlib
import tempfile
import unittest
import zipfile

import speech_words as s

LINE = '{% set t = GetTriggeredAct().arguments.get("transcript")|string|lower %}'
WORDS = (
    LINE + '{% if t.endswith("have a good day") %}', LINE + '{% if re.search("good ?bye", t) %}', LINE + '{% set c = t.strip() %}{% if c == closing %}',
    LINE + '{% if "bye" in t %}', LINE + '{% if t in ["yes", "no"] %}', LINE + '{% if "goodbye" == t %}', LINE + '{% if IsSimilar(t, closing) %}',
    LINE + '{% set over = "good day" in t %}{% if over %}', '{% if "bye" in GetMemory(count=1) %}', '{% if GetTriggeredAct().arguments.transcript.endswith("good day") %}',
    '{% for l in GetMemory(count=4).split("\\n") %}{% if "adios" in l %}', '{{Set(name="t", value=GetTriggeredAct(fields=["transcript"]))}}{{#if t == "stop"}}')
STATE = (
    LINE + '{% if not t %}', LINE + '{% if t|length > 40 %}', LINE + '{% set n = t|length %}{% if n == 0 %}', LINE + '{% if t.startswith("<no speech") %}',
    LINE + '{% if GetUser().name ~ ":" in t %}', LINE + '{% set d = re.findall("\\d", t) %}', LINE + '{# if "bye" in t #}', LINE + '{% if step == "closing" and t %}',
    LINE + '{% set answer = ask_model(text=t) %}{% if answer == "stop" %}', '{% set t = act.arguments.get("status") %}{% if t == "stop" %}',
    LINE + '{{_log(transcript=t, event="call_ended")}}', LINE + '{% set s = "transcript" %}{% if s == "transcript" %}')


class SpeechWordsTest(unittest.TestCase):
    def test_a_condition_on_the_words_of_a_line_is_found(self):
        for code in WORDS:
            with self.subTest(code=code):
                self.assertTrue(s.in_text(code))

    def test_state_length_speaker_digits_and_answers_of_the_model_are_not(self):
        for code in STATE:
            with self.subTest(code=code):
                self.assertEqual([], s.in_text(code))

    def test_the_line_of_the_file_is_named(self):
        self.assertEqual([3], [line for line, _ in s.in_text("{# one\ntwo #}" + LINE + '\n{% if "bye" in t %}')])

    def test_a_folder_a_zip_and_one_file_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            (folder / "flows").mkdir()
            (folder / "flows" / "EndSkill.nsl").write_text(WORDS[0], encoding="utf-8")
            (folder / "notes.md").write_text(WORDS[0], encoding="utf-8")
            with zipfile.ZipFile(str(folder / "mock.zip"), "w") as packed:
                packed.writestr("flows/OtherSkill.nslg", WORDS[3])
                packed.writestr("project.yaml", "x")
            number, hits = s.in_code(folder)
            self.assertEqual((number, sorted(pathlib.PurePath(name).name for name, _, _ in hits)), (2, ["EndSkill.nsl", "OtherSkill.nslg"]))
            self.assertEqual(s.in_code(folder / "flows" / "EndSkill.nsl")[0], 1)
            with self.assertRaises(SystemExit):
                s.in_code(folder / "nothing")

    def test_a_condition_of_a_layer_names_the_meaning_not_a_phrase(self):
        found = lambda text: s.in_layer({"scenarios": {"scenario_end": {"applies_when": [text]}}})
        self.assertIn("scenarios.scenario_end.applies_when", found('The caller says "I want a person".')[0][1])
        self.assertTrue(found("El cliente dice «quiero cancelar»."))
        for text in ("The caller wants to speak with a person.", 'The caller wants a person, for example says "give me a human".', "The caller says goodbye."):
            self.assertEqual([], found(text))
        self.assertEqual([], s.in_layer({"scenarios": {"scenario_end": {"phases": [{"step": 'Say: "Goodbye." When they say "no", ask again.'}]}}}))

    def test_the_library_keeps_the_rule(self):
        self.assertEqual([], s.in_code(s.pathlib.Path(s.__file__).parent / "library")[1])
        for path in (pathlib.Path(s.__file__).parent / "library").glob("*/*/contract/layer.json"):
            self.assertEqual([], s.in_layer(json.loads(path.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    unittest.main()

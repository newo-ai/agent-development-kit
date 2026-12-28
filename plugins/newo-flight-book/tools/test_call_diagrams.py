"""Tests of call_diagrams.py: python3 -m unittest discover -s tools"""
import json
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from io import StringIO

import call_diagrams as c

SPEC = {"today": ["Your front desk", "Answers and routes"], "general": ["Opening hours", "Prices"],
        "caller_specific": ["Move my appointment", "My test results"], "complex": ["A complaint"]}


def texts(svg):
    return [e.text for e in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")]


class Levels(unittest.TestCase):
    def setUp(self):
        self.spec = c.read(SPEC)
        self.drawn = [c.draw_level(self.spec, n) for n in range(4)]

    def test_only_the_colour_and_who_resolves_change(self):
        ai = [texts(s).count("AI Support Agent resolves") for s in self.drawn]
        people = [texts(s).count("Human team resolves") for s in self.drawn]
        self.assertEqual((ai, people), ([0, 0, 1, 2], [3, 3, 2, 1]))
        self.assertEqual(1, len({ET.fromstring(s).get("viewBox") for s in self.drawn}))

    def test_every_picture_says_how_much_the_ai_resolves(self):
        found = [next(t for t in texts(s) if t.startswith("AI resolution rate")) for s in self.drawn]
        self.assertEqual(["AI resolution rate: 0%", "AI resolution rate: 0%",
                          "AI resolution rate: ~20-40% of all inquiries (estimate)",
                          "AI resolution rate: ~40-70% of all inquiries (estimate)"], found)

    def test_the_words_of_the_business_are_in_every_picture(self):
        for svg in self.drawn:
            for example in SPEC["general"] + SPEC["caller_specific"] + SPEC["complex"]:
                self.assertIn(example, texts(svg))
        self.assertIn("Your front desk", " ".join(texts(self.drawn[0])))
        self.assertNotIn("Your front desk", " ".join(texts(self.drawn[1])))

    def test_own_shares_and_translation(self):
        spec = c.read(dict(SPEC, shares={"2": [30, 30]}, labels={"Caller": "Paciente", "AI resolution rate": "Resueltas"}))
        found = texts(c.draw_level(spec, 2))
        self.assertIn("Paciente", found)
        self.assertIn("Resueltas: ~30% of all inquiries (estimate)", found)

    def test_text_stays_inside_the_picture(self):
        long = "A very long example with exactly forty c"
        spec = c.read(dict(SPEC, general=[long] * 3, caller_specific=[long] * 3, complex=["A & B <c>"],
                           today=["Your reception and call center", "People answer"]))
        for n in range(4):
            root = ET.fromstring(c.draw_level(spec, n))
            for e in root.iter("{http://www.w3.org/2000/svg}text"):
                half = c.width(e.text, int(e.get("font-size")))
                left = float(e.get("x")) - (half / 2 if e.get("text-anchor") else 0)
                self.assertTrue(0 <= left and left + half <= c.WIDTH, e.text)


class Input(unittest.TestCase):
    def test_wrong_input_is_named(self):
        for change, word in (({"general": []}, "general"), ({"complex": ["x" * 41]}, "40 characters"), ({"today": "x"}, "today"),
                             ({"shares": {"1": [5, 9]}}, "shares"), ({"shares": {"3": [10, 30]}}, "level 3"),
                             ({"labels": {"Calller": "x"}}, "Calller")):
            with self.assertRaisesRegex(c.SpecError, word):
                c.read(dict(SPEC, **change))

    def test_files_and_table(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()) as out:
            path = os.path.join(folder, "spec.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(SPEC, f)
            self.assertEqual(0, c.main(["levels", path, os.path.join(folder, "out")]))
            self.assertEqual(0, c.main(["position", path, os.path.join(folder, "out")]))
            self.assertEqual(0, c.main(["text", path]))
            self.assertEqual(1, c.main(["text", os.path.join(folder, "missing.json")]))
            names = sorted(os.listdir(os.path.join(folder, "out")))
        self.assertEqual(["ai-behind-ivr.svg", "ai-first.svg", "ai-second.svg", "as-is.svg", "levels.html", "position.html",
                          "to-be-1.svg", "to-be-2.svg", "to-be-3.svg"], names)
        self.assertIn("| **TO-BE 2** | AI IVR | AI | Human team | Human team | ~20-40% |", out.getvalue())


if __name__ == "__main__":
    unittest.main()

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
        boxes = [[r.get("height") for r in ET.fromstring(s).iter("{http://www.w3.org/2000/svg}rect") if r.get("width") == "256"]
                 for s in self.drawn]
        self.assertTrue(boxes[0] and all(b == boxes[0] for b in boxes))

    def test_the_bar_has_the_colour_of_the_ai_boxes_and_the_range_is_hatched(self):
        for level, solid, hatched in ((1, 0, 0), (2, 1, 1), (3, 1, 1)):
            bars = [r for r in ET.fromstring(self.drawn[level]).iter("{http://www.w3.org/2000/svg}rect") if r.get("height") == "14"]
            self.assertEqual(solid, sum(r.get("fill") == c.BLUE[0] for r in bars))
            self.assertEqual(hatched, sum(r.get("fill") == "url(#upto%d)" % level for r in bars))
        self.assertNotIn("#185FA5\" stroke", "".join(self.drawn))

    def test_benefits_stand_on_every_to_be_and_not_on_as_is(self):
        self.assertEqual([0, 1, 1, 1], [sum(t.startswith("Benefits:") for t in texts(s)) for s in self.drawn])
        self.assertIn("20-40%", " ".join(texts(self.drawn[2])))
        own = c.read(dict(SPEC, shares={"2": [15, 25]}, benefits={"3": "Our own words."}))
        self.assertIn("15-25% of the load", " ".join(texts(c.draw_level(own, 2))))
        self.assertIn("Benefits: Our own words.", texts(c.draw_level(own, 3)))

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


class OtherBusinesses(unittest.TestCase):
    RESTAURANT = {"picture": "restaurant", "today": ["Your host", "Answers"], "general": ["Parking"], "booking": ["A table for two"],
                  "caller_specific": ["Cancel my table"], "complex": ["Private dining"], "systems": "Booking system"}

    def test_a_restaurant_has_two_levels_and_its_own_words(self):
        spec = c.read(self.RESTAURANT)
        self.assertEqual(2, len(spec["pic"]["levels"]))
        self.assertNotIn("orders", [b["key"] for b in spec["pic"]["blocks"]])
        self.assertIn("orders", [b["key"] for b in c.read(dict(self.RESTAURANT, orders=["Pickup"]))["pic"]["blocks"]])
        found = [texts(c.draw_level(spec, n)) for n in range(3)]
        self.assertTrue(all("Guest" in f for f in found))
        self.assertEqual([0, 2, 3], [f.count("AI Host resolves") for f in found])
        self.assertIn("Table booking (~40-45%)", found[1])

    def test_the_ai_never_resolves_more_than_its_boxes(self):
        shares = [x["share"] for x in c.read(self.RESTAURANT)["pic"]["levels"]]
        self.assertEqual([[50, 60], [70, 90]], shares)
        self.assertEqual([60, 70], c.read(dict(self.RESTAURANT, orders=["Pickup"]))["pic"]["levels"][0]["share"])
        own = c.read(dict(self.RESTAURANT, parts={"general": [5, 5], "booking": [10, 10]}))
        self.assertIn("AI resolution rate: ~15% of all inquiries (estimate)", texts(c.draw_level(own, 1)))
        self.assertEqual([20, 25], c.read(dict(SPEC, parts={"general": [25, 25]}))["pic"]["levels"][1]["share"])
        with self.assertRaisesRegex(c.SpecError, "at most 60%"):
            c.read(dict(self.RESTAURANT, shares={"1": [50, 80]}))

    def test_the_ready_texts_promise_no_stars_and_no_revenue(self):
        for name, picture in c.PICTURES.items():
            for level in picture["levels"]:
                self.assertNotRegex(level["benefits"].lower(), r"\bstars?\b|rating|review|revenue", name)

    def test_every_ready_picture_draws_and_fits(self):
        for name in c.PICTURES:
            blocks = {b["key"]: ["An example with exactly forty characters"] * 3 for b in c.PICTURES[name]["blocks"]}
            spec = c.read(dict(blocks, picture=name, today=["Your front desk", "Answers"]))
            for n in range(len(spec["pic"]["levels"]) + 1):
                for e in ET.fromstring(c.draw_level(spec, n)).iter("{http://www.w3.org/2000/svg}text"):
                    half = c.width(e.text, int(e.get("font-size")))
                    left = float(e.get("x")) - (half / 2 if e.get("text-anchor") else 0)
                    self.assertTrue(0 <= left and left + half <= c.WIDTH, e.text)
            self.assertLessEqual(max(len(x["benefits"]) for x in spec["pic"]["levels"]), 330)

    def test_an_own_picture(self):
        own = json.loads(json.dumps(c.PICTURES["medical"]))
        own["caller"] = "Owner"
        spec = c.read({"picture": own, "today": ["Your desk", "Answers"], "general": ["Hours"], "booking": ["A first visit"],
                       "caller_specific": ["Move a visit"], "complex": ["An emergency"]})
        self.assertIn("Owner", texts(c.draw_level(spec, 1)))
        with self.assertRaisesRegex(c.SpecError, "picture restaurant"):
            c.read({"picture": {"caller": "x"}})
        with self.assertRaisesRegex(c.SpecError, "own object"):
            c.read({"picture": "zoo"})


class Result(unittest.TestCase):
    def test_a_correct_hand_over_is_not_resolved_by_the_ai(self):
        spec = c.read(dict(SPEC, run={"name": "First run", "general": [5, 6], "caller_specific": [3, 4], "complex": [2, 2]}))
        found = " ".join(texts(c.draw_result(spec)))
        self.assertIn("After: 67% of the test inquiries resolved by the AI (8 / 12)", found)
        self.assertIn("2 / 2 handed to a person correctly", found)
        level2 = c.read(dict(SPEC, run={"name": "First run", "level": 2, "general": [5, 6], "caller_specific": [3, 4]}))
        self.assertIn("After: 50%", " ".join(texts(c.draw_result(level2))))
        for run in (None, {"name": "x"}, {"name": "x", "general": [3, 2]}, {"name": "x", "general": [1, 2], "level": 7}):
            with self.assertRaisesRegex(c.SpecError, "run"):
                c.draw_result(c.read(dict(SPEC, run=run)))

    def test_a_box_with_a_wrong_name_is_refused(self):
        for run in ({"name": "x", "general": [6, 6], "caller-specific": [0, 10]}, {"name": "x", "general": [6, 6], "orders": [0, 10]}):
            with self.assertRaisesRegex(c.SpecError, "no box is named (caller-specific|orders)"):
                c.draw_result(c.read(dict(SPEC, run=run)))

    def test_live_numbers_are_not_called_a_test(self):
        run = {"name": "April", "general": [300, 400], "caller_specific": [50, 100]}
        test, live = (" ".join(texts(c.draw_result(c.read(dict(SPEC, run=dict(run, live=x)))))) for x in (False, True))
        self.assertIn("A test run, not live calls yet.", test)
        self.assertIn("After: 70% of all inquiries resolved by the AI (350 / 500)", live)
        self.assertIn("300 / 400 resolved", live)
        self.assertIn("Measured in live calls.", live)
        self.assertNotRegex(live, "[Tt]est")
        with self.assertRaisesRegex(c.SpecError, "live"):
            c.draw_result(c.read(dict(SPEC, run=dict(run, live="yes"))))

    def test_the_map(self):
        rows = [["Book a table", "ready", "3 of 3 tests"], ["Change a booking", "in work", ""], ["Large group", "next", ""],
                ["Hours and menu", "ready", ""]]
        svg = c.draw_map(c.read(dict(SPEC, map=rows)))
        self.assertTrue(all(r[0] in texts(svg) for r in rows))
        self.assertEqual(2, texts(svg).count("in work"))
        with self.assertRaisesRegex(c.SpecError, "map"):
            c.draw_map(c.read(dict(SPEC, map=[["x", "done", ""]])))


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

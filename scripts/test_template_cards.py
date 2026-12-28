"""python3 -m unittest test_template_cards   (in the folder scripts)"""
import copy
import json
import pathlib
import tempfile
import unittest

import template_cards as cards

GOOD = {"template": "survey", "version": "1.0", "status": "planned", "title": "Survey", "use_when": ["a"], "not_for": ["b"], "can": ["c"],
        "cannot": ["d"], "languages": ["English"], "dialogs": [{"id": "SV-01", "needs": []}, {"id": "SV-02", "needs": ["limit"]}],
        "ask_client": [{"id": "limit", "question": "A limit?", "attribute": None, "scope": "template", "required": False, "default": "",
                        "without_answer": "none", "check": "", "show_and_confirm": False}],
        "proven": {"runs": 0, "calls": 0, "fail_percent": None, "date": None}}


class Cards(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.write(cards.DIALOGS + "/templates-survey.md", "| SV-01 | x |\n| SV-02 | y |\n")
        self.manifest = copy.deepcopy(GOOD)

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text, encoding="utf-8")

    def problems(self, page=None):
        self.write(cards.PLUGIN + "/templates/survey.manifest.json", json.dumps(self.manifest))
        self.write(cards.CARDS, page or cards.renew("<!-- card: survey -->\n<!-- end of card -->\n", {"survey": cards.card(self.manifest)}))
        found = []
        cards.check(self.root, found)
        return " ".join(found)

    def test_a_fresh_card_passes_and_an_older_one_is_found(self):
        self.assertEqual(self.problems(), "")
        self.assertIn("older than its manifest", self.problems("<!-- card: survey -->\nold\n<!-- end of card -->\n"))
        self.assertIn("no card for the manifest 'survey'", self.problems("nothing"))

    def test_the_rules_of_a_manifest(self):
        question = self.manifest["ask_client"][0]
        question["default"] = None
        self.assertIn("needs a default", self.problems())
        question.update(required=True, default="5")
        self.assertIn("its default is null", self.problems())
        question.update(default=None, attribute=["some_setting"])
        self.assertIn("from status trial on", self.problems())
        self.manifest["status"] = "trial"
        self.assertEqual(self.problems(), "")
        self.assertIn("| none | `some_setting` |", cards.card(self.manifest))
        question["attribute"] = "some_setting"
        self.write(cards.PLUGIN + "/templates/survey.manifest.json", json.dumps(self.manifest))
        self.assertIn("as a list", self.problems("<!-- card: survey -->\n<!-- end of card -->\n"))
        question["attribute"] = ["some_setting"]
        self.manifest["dialogs"] = [{"id": "SV-03", "needs": ["colour=red"]}]
        self.assertIn("SV-03 is in no template file", self.problems())
        self.assertIn("'colour=red', which nobody asks", self.problems())

    def test_ranges(self):
        self.assertEqual(cards.ranges(["IV-01", "IV-02", "IV-03", "IV-05", "G-08", "G-09"]), "IV-01 to IV-03, IV-05, G-08, G-09")


if __name__ == "__main__":
    unittest.main()

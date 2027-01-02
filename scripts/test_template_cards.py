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

    def test_a_choice_and_its_dialogs(self):
        question = self.manifest["ask_client"][0]
        question["values"] = ["short", "long"]
        self.manifest["dialogs"] = [{"id": "SV-01", "needs": ["limit=short|long"]}, {"id": "SV-02", "needs": ["limit=short"]}]
        self.assertEqual(self.problems(), "")
        self.assertIn("with `limit=short or long` SV-01", cards.card(self.manifest))
        self.manifest["dialogs"][0]["needs"] = ["limit=lnog"]
        found = self.problems()
        self.assertIn("'lnog' is no value of that question", found)
        self.assertIn("limit: no dialog for the value 'long'", found)

    def test_incomplete_manifests_are_reported(self):
        self.manifest["dialogs"].append({"id": "SV-01", "needs": []})
        self.manifest["ask_client"][0]["question"] = "This | that?"
        found = self.problems()
        self.assertIn("SV-01 is there twice", found)
        self.assertIn("breaks the table", found)
        page = "<!-- card: survey -->\n<!-- end of card -->\n"
        del self.manifest["ask_client"][0]["required"]
        self.assertIn("keys missing or unknown: required", self.problems(page))
        self.manifest["ask_client"] = []
        self.assertIn("ask_client is empty", self.problems(page))

    def test_a_missing_page_or_a_broken_manifest_is_a_problem(self):
        found = []
        cards.check(self.root, found)
        self.assertIn("page of the template cards is missing", " ".join(found))
        found = []
        self.write(cards.CARDS, "nothing")
        cards.check(self.root, found)
        self.assertEqual([], found)  # no template has a card today
        self.write(cards.PLUGIN + "/templates/survey.manifest.json", "{")
        cards.check(self.root, found)
        self.assertIn("is not JSON", " ".join(found))

    def test_the_writer_renews_an_old_card_and_never_empties_one(self):
        page = "<!-- card: survey -->\nold\n<!-- end of card -->\n"
        self.problems(page)
        self.assertEqual(cards.write(self.root), [])
        self.assertIn("## Card: survey", (self.root / cards.CARDS).read_text(encoding="utf-8"))
        two = page + "<!-- card: gone -->\nkept\n<!-- end of card -->\n"
        self.write(cards.CARDS, two)
        self.assertIn("no manifest for the card 'gone'", " ".join(cards.write(self.root)))
        self.assertEqual((self.root / cards.CARDS).read_text(encoding="utf-8"), two)

    def test_ranges(self):
        self.assertEqual(cards.ranges(["IV-01", "IV-02", "IV-03", "IV-05", "G-08", "G-09"]), "IV-01 to IV-03, IV-05, G-08, G-09")


if __name__ == "__main__":
    unittest.main()

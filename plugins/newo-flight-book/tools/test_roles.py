"""python3 -m unittest test_roles   (in the folder tools)"""
import unittest

import roles as r


class Roles(unittest.TestCase):
    def test_a_right_name_is_left_alone(self):
        for name in ("Harbor Grill - reservations [PROD]", "Harbor Grill [RC]", "Harbor Grill [Spanish] [STAGE]", "Harbor Grill [DEMO]"):
            self.assertEqual("", r.wrong_name(name))

    def test_old_words_become_one_role(self):
        for name, role, right in (("Harbor Grill [test]", "STAGE", "Harbor Grill [STAGE]"), ("Harbor Grill [STAGING]", "STAGE", "Harbor Grill [STAGE]"),
                                  ("Harbor Grill <prod>", "PROD", "Harbor Grill [PROD]"), ("Harbor Grill [PROD] [LIVE]", "PROD", "Harbor Grill [PROD]"),
                                  ("Harbor Grill", "RC", "Harbor Grill [RC]"), ("Harbor Grill [STAGE]", "PROD", "Harbor Grill [PROD]"),
                                  ("Harbor Grill [Spanish]", "STAGE", "Harbor Grill [Spanish] [STAGE]")):
            self.assertEqual(right, r.named(name, role))
            self.assertIn("'%s'" % right, r.wrong_name(name, role))

    def test_without_a_role_the_name_must_say_one(self):
        self.assertIn("[PROD, RC or STAGE]", r.wrong_name("Harbor Grill"))
        self.assertIn("Harbor Grill [STAGE]'", r.wrong_name("Harbor Grill [preprod]"))
        self.assertIn("role", r.wrong_name("Harbor Grill [PROD] [STAGE]"))

    def test_the_column_knows_only_the_official_words(self):
        self.assertEqual("", r.wrong_role("STAGE"))
        self.assertIn("probably STAGE", r.wrong_role("Tested agent"))
        self.assertIn("probably PROD", r.wrong_role("Production"))
        self.assertIn("probably RC", r.wrong_role("rc"))
        self.assertIn("empty", r.wrong_role(""))

    def test_a_source_needs_no_word_in_its_name(self):
        self.assertEqual("", r.wrong_name("Harbor Grill", "SOURCE"))


if __name__ == "__main__":
    unittest.main()

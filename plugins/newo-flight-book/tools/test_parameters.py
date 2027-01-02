"""One parameter, one place: what is found in the texts of a layer, and what is left alone."""
import unittest

import parameters as p

GOOD = {"nouns": {"large_party_from": "10"},
        "fields": {"is_large_group": {"compute": {"from": "party_size", "op": ">=", "default": "{noun:large_party_from}"}}},
        "scenarios": {"book": {"phases": [{"step": "{noun:large_party_from} or more guests: take a message."}]}}}


def put(**parts):
    return {**GOOD, **parts}


def step(*texts):
    return put(scenarios={"book": {"phases": [{"step": t} for t in texts]}})


class ParametersTest(unittest.TestCase):
    def red(self, layer, contract=None):
        return [t for level, t in p.check(layer, contract) if level == "RED"]

    def test_one_place_is_green(self):
        self.assertEqual([], p.check(GOOD))

    def test_every_wording_means_the_same_number(self):
        for text in ("10 guests or more", "ten or more guests", "more than 9 people", "a party of 10 or more", "groups larger than nine", "up to 9 guests",
                     "from 10 guests", "10 o más personas", "más de 9 comensales"):
            self.assertEqual(["guests from 10"], [k for k, _ in p.found(text)], text)

    def test_a_number_in_a_field_and_in_a_text_is_two_places(self):
        twice = put(nouns={"large_party_size": "10 guests or more"}, fields={"is_large_group": {"compute": {"from": "party_size", "op": ">=", "default": "10"}}}, scenarios={})
        self.assertIn("2 places: nouns.large_party_size, fields.is_large_group.compute.default", self.red(twice)[0])

    def test_minutes_money_hours_and_links(self):
        for one, two in (("We hold it 15 minutes.", "After fifteen minutes it is gone."), ("The fee is $20.", "Say 20 dollars."),
                         ("The team is there 10 AM to 6 PM.", "From 10:00 am until 6 p.m."), ("Text https://example.com/menu.", "See https://example.com/menu")):
            self.assertEqual(1, len(self.red(step(one, two))), one)
            self.assertEqual([], self.red(step(one)), one)

    def test_a_link_is_not_printed(self):
        self.assertNotIn("example.com", self.red(step("https://example.com/menu", "https://example.com/menu"))[0])

    def test_style_and_examples_are_no_parameters(self):
        self.assertEqual([], p.check(step("Say two short sentences and the last four digits.", "Two short sentences; the last four digits. One day soon.",
                                          "A table for two on Friday at 7 PM", "A table for two on Friday at 7 PM")))

    def test_a_name_that_nobody_defined(self):
        self.assertIn("A slip of the pen for large_party_from?", self.red(step("{noun:large_party_form} or more guests"))[0])
        self.assertEqual([], self.red(step("{noun:booking} for {noun:customers}")))

    def test_what_the_install_left_open(self):
        self.assertIn("was not filled in", self.red(GOOD, {"fields": {"x": {"description": "{noun:lost}"}}})[0])

    def test_no_parameter_in_a_parameter(self):
        self.assertIn("nouns.large holds another parameter", self.red(put(nouns={"large_party_from": "10", "large": "{noun:large_party_from} guests or more"}))[0])

    def test_words_in_a_number_never_compare(self):
        self.assertIn("never becomes true", self.red(put(nouns={"large_party_from": "10 guests"}))[0])

    def test_a_number_of_the_template_would_win(self):
        field = {"is_large_group": {"_merge": True, "compute": {"default": "{noun:large_party_from}"}}}
        contract = {"fields": {"is_large_group": {"compute": {"threshold_attr": "some_setting", "default": "10"}}}}
        self.assertIn("without _merge", self.red(put(fields=field), contract)[0])
        self.assertEqual([], self.red(put(fields=field), {"fields": {"is_large_group": {"compute": {"default": "10"}}}}))

    def test_two_sizes_and_a_fact_are_looked_at(self):
        self.assertTrue(any("guests from 10, guests from 8" in t for _, t in p.check(step("8 or more guests: ask for the occasion."))))
        found = p.check(GOOD, None, {"project_attributes_faq": "Groups of 10 or more are arranged by the team."})
        self.assertEqual(["LOOK"], [level for level, _ in found])

    def test_settings_of_a_connection(self):
        nouns = GOOD["nouns"]
        self.assertEqual(("10", "9"), (p.fill("{noun:large_party_from}", nouns), p.fill("{noun:large_party_from-1}", nouns)))
        self.assertEqual("{noun:other-1}", p.fill("{noun:other-1}", nouns))

    def test_the_plan_names_what_the_agent_says(self):
        rows = [{"who": "agent", "id": "SDU-01-02", "text": "For 10 or more guests our team arranges it."}, {"who": "caller", "id": "SDU-01-03", "text": "We are 12 people or more."}]
        self.assertEqual([("guests from 10", "10", ["SDU-01-02"])], [(x["says"], x["value"], x["rows"]) for x in p.in_dialogs([{"rows": rows}])])


if __name__ == "__main__":
    unittest.main()

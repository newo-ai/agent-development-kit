import os
import tempfile
import unittest

import book_state

IDN = "C_NE_EXAMPLE"
READY = {"links": {"at": 1, "cases": 3, "open": 0}, "health": {"at": 50, "red": 0, "link": True}}


class BookStateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        before = os.environ.get("NEWO_FLIGHT_BOOK_STATE")
        os.environ["NEWO_FLIGHT_BOOK_STATE"] = folder.name
        self.addCleanup(lambda: os.environ.pop("NEWO_FLIGHT_BOOK_STATE") if before is None else os.environ.update(NEWO_FLIGHT_BOOK_STATE=before))

    def names(self, run=True, **facts):
        return [name for name, _ in book_state.debts({**READY, **facts}, run)]

    def test_nothing_is_tested_before_the_links_and_the_settings_check(self):
        self.assertIn("call links", book_state.gate(IDN, 1))
        self.assertNotIn("log does open", book_state.gate(IDN, 1))
        book_state.save(IDN, **READY)
        self.assertEqual(book_state.gate(IDN, 1), "")

    def test_links_that_are_missing_or_open(self):
        self.assertTrue(self.names(links={}))
        self.assertTrue(self.names(links={"open": 2}))
        self.assertEqual(self.names(links={"open": 0, "cases": 0}), [])

    def test_the_agent_must_hold_the_link_to_this_book(self):
        self.assertIn("the link to this Flight Book in the agent", self.names(health={"at": 50, "link": False}))

    def test_a_check_that_found_a_mistake_is_not_a_passed_one(self):
        self.assertEqual(self.names(health={"at": 50, "red": 1, "link": True}), ["1 RED of the settings check"])
        self.assertEqual(self.names(run=False, health={"at": 50, "red": 1, "link": True}), [])  # the retest of a fix

    def test_after_an_install_a_run_waits_and_a_retest_does_not(self):
        self.assertEqual(len(self.names(installed=60)), 2)
        self.assertEqual(self.names(run=False, installed=60), [])
        self.assertEqual(self.names(installed=60, contract=70, health={"at": 70, "link": True}), [])

    def test_many_small_retests_are_a_run(self):
        book_state.save(IDN, **READY, tested=1, installed=60)
        self.assertEqual([bool(book_state.gate(IDN, 3)) for _ in range(3)], [False, False, True])

    def test_all_tabs_are_checked_between_two_runs(self):
        self.assertEqual(self.names(ran=80), ["the check of all tabs after the last run"])
        self.assertEqual(self.names(ran=80, check={"at": 90, "fix": []}), [])

    def test_it_never_stops_the_work_for_good_and_says_what_is_open(self):
        self.assertEqual([bool(book_state.gate(IDN, 20)) for _ in range(4)], [True, True, True, False])
        self.assertIn("the call links in Test Cases", book_state.still_open(book_state.load(IDN)))

    def test_the_memo_has_the_percent_and_the_links(self):
        state = book_state.save(IDN, **READY, book="b" * 30, tabs={"Test Cases": 7}, step="5.3 Test runs", progress="55%")
        self.assertIn("55%", book_state.memo(state))
        self.assertEqual(book_state.link(state, "Test Cases", "A9"), "https://docs.google.com/spreadsheets/d/%s/edit#gid=7&range=A9" % ("b" * 30))
        self.assertEqual(book_state.of_book("b" * 30)["idn"], IDN)
        self.assertEqual(book_state.memo({}), "")

    def test_a_name_that_is_no_agent_writes_no_file(self):
        book_state.save("../x", links={})
        self.assertEqual(os.listdir(os.environ["NEWO_FLIGHT_BOOK_STATE"]), [])

    def test_an_updated_harness_leaves_the_look_of_the_book_open(self):
        self.assertFalse(any("update of the harness" in n for n in book_state.still_open({"check": {"harness": book_state.harness()}})))
        self.assertTrue(any("from 0.1.0 to" in n for n in book_state.still_open({"check": {"harness": "0.1.0"}})))
        self.assertEqual([], book_state.still_open({}))


if __name__ == "__main__":
    unittest.main()

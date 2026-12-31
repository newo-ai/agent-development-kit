import datetime
import unittest

import tasks

AT = datetime.datetime(2026, 12, 31, 12, 0)
HEAD = "TASK T-01 · to: the next coding agent · from: Release session · until: 2027-01-14\nWhat: Write Contract Design\nWhy: it is empty\nDone when: line 2 names the last install\nAgent changes: no"


def log(*messages):
    return [(3 + i, time, "", "Task", text) for i, (time, text) in enumerate((("2026-12-31 10:00", HEAD), *messages))]


class TasksTest(unittest.TestCase):
    def kind(self, *messages, at=AT):
        return tasks.state(tasks.tasks(log(*messages))["T-01"], at)[0]

    def test_a_task_is_open_until_somebody_answers(self):
        self.assertEqual(self.kind(), "open")
        self.assertEqual(tasks.waiting(log(), AT), ["T-01"])
        for word in tasks.CLOSED:
            self.assertEqual(self.kind(("2026-12-31 11:00", "T-01 %s · the reason" % word)), "closed")

    def test_taken_is_free_again_after_a_day(self):
        taken = ("2026-12-31 11:00", "T-01 TAKEN · Mia's session")
        self.assertEqual(self.kind(taken), "taken")
        self.assertEqual(self.kind(taken, at=AT + datetime.timedelta(days=1)), "open")

    def test_an_old_task_is_not_done_blindly(self):
        self.assertEqual(self.kind(at=AT + datetime.timedelta(days=20)), "late")

    def test_a_talk_goes_back_and_forth_and_ends_with_the_user(self):
        asked = ("2026-12-31 11:00", "T-01 QUESTION · the account is closed to me")
        self.assertEqual(self.kind(asked), "question")
        self.assertEqual(self.kind(asked, ("2026-12-31 11:10", "T-01 ANSWER · ask its owner")), "open")
        twice = tasks.state(tasks.tasks(log(asked, asked))["T-01"], AT)[1]
        self.assertIn("the user decides", twice)
        self.assertEqual(self.kind(("2026-12-31 11:00", "T-01 WAITS · for the owner of the account")), "waits")

    def test_a_request_in_plain_words_is_named(self):
        rows = [(5, "2026-12-31 10:00", "", "Agent", "Note for the next agent: write the greeting again")]
        self.assertEqual(tasks.loose(rows), [5])
        self.assertEqual(tasks.loose(log()), [])

    def test_both_kinds_of_a_saved_read(self):
        self.assertEqual(tasks.rows_of({"content": {"range": "'Implementation Log'!A3:D9", "values": [["2026-12-31 10:00", "", "Task", HEAD]]}})[0][0], 3)
        cells = {"sheets": [{"properties": {"title": "Implementation Log"}, "data": [{"startRow": 2, "rowData": [{"values": [{}, {}, {"formattedValue": "Task"}, {"formattedValue": HEAD}]}]}]}]}
        self.assertEqual(list(tasks.tasks(tasks.rows_of(cells))), ["T-01"])


if __name__ == "__main__":
    unittest.main()

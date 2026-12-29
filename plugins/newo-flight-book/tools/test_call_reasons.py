"""python3 -m unittest test_call_reasons   (in this folder)"""
import json
import unittest

import call_reasons as c


def row(n, reason="Booking", result="Success A", why="", date="2026-12-20"):
    return json.dumps({"id": "call-%d" % n, "date": date, "reason": reason, "result": result, "why": why})


class ReasonsTest(unittest.TestCase):
    def test_shares_and_grades(self):
        rows, wrong = c.read([row(n) for n in range(6)] + [row(6, "booking", "Fail", "asked twice", "2026-12-01"), row(7, "Booking", "Fail", "asked twice"),
                                                           row(8, "Hours"), row(9, "Hours", "Success B", "long wait"), row(10, "", "No request"), ""])
        self.assertEqual(wrong, [])
        text = c.table(rows)
        self.assertIn("11 conversations read (2026-12-01 to 2026-12-20): 10 with a request, 1 without.", text)
        self.assertIn("| Booking | 8 | 80% | 6 (75%) | 0 (0%) | 2 (25%) | asked twice (2) |", text)
        self.assertIn("| Hours | 2 | 20% | 1 | 1 | 0 | long wait (1) |", text)
        self.assertIn("| **All** | 10 | 100% | 7 (70%) | 1 (10%) | 2 (20%) |  |", text)

    def test_what_cannot_be_counted(self):
        for line, reason in ((row(1, result="Good"), "not one of"), (row(1, result="Fail"), "without why"), (row(1, reason=""), "no reason"),
                             ("[]", "not a row"), ("x", "not a row"), (row(1, why="call +1 650 555 0101"), "take it out"),
                             (row(1, why="wrote to sam@example.com"), "take it out")):
            rows, wrong = c.read([line])
            self.assertEqual(rows, [], line)
            self.assertIn(reason, wrong[0])
        self.assertIn("counted before", c.read([row(1), row(1)])[1][0])

    def test_only_calls_without_a_request(self):
        self.assertIn("0 with a request", c.table(c.read([row(1, "", "No request")])[0]))


if __name__ == "__main__":
    unittest.main()

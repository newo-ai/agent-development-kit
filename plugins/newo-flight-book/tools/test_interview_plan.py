"""python3 -m unittest test_interview_plan   (in this folder)"""
import copy
import json
import unittest

import interview_plan as ip

GOOD = {"candidateName": "Alex", "durationMinutes": 30, "aiFollowUpsEnabled": True, "maxAiFollowUps": 2, "maxAiFollowUpsPerAnswer": 1, "totalQuestions": 2,
        "questions": [{"questionNumber": 1, "questionText": "Tell me about yourself.", "questionType": "standard"},
                      {"questionNumber": 2, "questionText": "Why this program?", "questionType": "program_specific"}]}


class Plan(unittest.TestCase):
    def lines(self, types="program_specific", **change):
        return ip.check({**copy.deepcopy(GOOD), **change}, types)

    def test_a_good_plan_in_every_form(self):
        self.assertEqual([], self.lines())
        self.assertEqual([], ip.check(json.dumps(GOOD), "all"))
        self.assertEqual([], ip.check({"default": {"plan": GOOD}, "byCaller": {"16505550141": {"plan": GOOD, "delaySeconds": 6}}}, "all"))
        self.assertEqual([], ip.check({"action": "end_interview"}))

    def test_what_would_end_the_interview_at_once(self):
        for change in ({"totalQuestions": 3}, {"questions": []}, {"questions": [{"questionNumber": 1, "questionText": " "}], "totalQuestions": 1},
                       {"questions": [{"questionText": "Why?"}], "totalQuestions": 1}, {"durationMinutes": "half an hour"}):
            with self.subTest(change):
                self.assertEqual(["RED"], [level for level, _ in self.lines(**change)][:1])
        for value in ("not a plan", "[]", {"byCaller": {}}):
            with self.subTest(value):
                self.assertEqual("RED", ip.check(value)[0][0])

    def test_what_only_the_owner_can_decide(self):
        long = [{"questionNumber": 1, "questionText": "word " * 60, "questionType": "program_specific"}]
        self.assertEqual(["LOOK"], [level for level, _ in self.lines(questions=long, totalQuestions=1)])
        self.assertIn("no question has a type", self.lines("other")[0][1])
        self.assertEqual([], self.lines("other", aiFollowUpsEnabled=False))

    def test_an_open_place_and_a_whole_number(self):
        self.assertIn("not filled in", self.lines(questions=[{"questionNumber": 1, "questionText": "<question 1>"}], totalQuestions=1, aiFollowUpsEnabled=False)[0][1])
        self.assertNotIn("6505550141", str(ip.check({"byCaller": {"16505550141": {"plan": {}}}})))


if __name__ == "__main__":
    unittest.main()

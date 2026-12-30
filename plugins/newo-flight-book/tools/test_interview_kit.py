"""python3 -m unittest test_interview_kit (in this folder)"""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

import interview_kit as kit

PACK = {"scenarios": {"scenario_interview": {"phases": [{"step": "step %d" % n} for n in range(1, 6)]}},
        "native_tools": {"next_interview_line": {}},
        "platform_tools": {"tool_interview_step": {}, "tool_end_conversation": {"commit": {"phrases": {"old": "Old school. Goodbye."}}}}}


def school(**change):
    return {**copy.deepcopy(kit.EXAMPLE), **change}


def clinical():
    """A school that shares nothing with the example: other questions, a follow-up after each, every line of its own."""
    ask = {"vague": "It was fine, I think.", "ask": "What did you do first?", "ask_vague": "What do you remember best?", "more": "I listened, and then I asked my teacher."}
    return school(
        school="Lakemoor College", program="Nursing", candidate="Sam", interviewer_name="Nora", team="admissions committee", clinical=True,
        greeting="Welcome to Lakemoor College. I'm Nora, an AI interviewer. This interview is recorded, and our committee reviews it. Please do not name any patient. Are you ready to start?",
        time_limit_minutes=None, follow_ups={"most": 3, "about": "all"},
        questions=[{"text": "Why did you choose nursing, and why now?", "answer": "I looked after my grandmother for a year, and I found that I was calm when others were not.", **ask},
                   {"text": "Tell us about a time you were wrong.", "answer": "I mixed up two names on a list at the clinic desk, told the nurse at once, and wrote a checklist.", **ask},
                   {"text": "How do you look after yourself?", "answer": "I swim three times a week and I talk to my sister.", **ask}],
        lines={"recording": "That's all right. You can write to the college to arrange another way.", "other_way": "Yes. Please write to the college, and a person will arrange it.",
               "urgent": "I'm sorry you are going through this. If you are in danger now, please call 911."})


class Check(unittest.TestCase):
    def test_what_the_first_check_let_through(self):
        qs = school()["questions"]
        for change, words in (
                ({"greeting": "Rivermark University. I'm not an AI. This interview is recorded. Are you ready?"}, "deny"),
                ({"greeting": "Rivermark University. I'm an AI interviewer. This isn't recorded. Are you ready?"}, "deny"),
                ({"lines": {"person": "I'm a person."}}, "line 'person'"),
                ({"lines": {"time": "Great answer!"}}, "judges"),
                ({"closings": {"stopped": "We will email you a decision within two weeks. Goodbye."}}, "sources.closings"),
                ({"closings": {"completed": "Thank you, {candidate}. Goodbye."}}, "cannot be spoken"),
                ({"contact_promise": "You will hear back.", "sources": {"closings": "Dean, call, May 4"}}, "begin it with"),
                ({"contact_promise": "by email", "closings": {"completed": "Bye now. Goodbye."}, "sources": {"closings": "Dean, call, May 4"}}, "is lost"),
                ({"sources": {"greeting": "?"}}, "on which day"),
                ({"approved": {"R-99": "Dean, call, May 4"}}, "no such requirement"),
                ({"program": "<Nursing>"}, "program holds"),
                ({"first_phone": "+1 650 555 0190"}, "first_phone"),
                ({"questions": ["Why?", "How?"]}, "must be an object"),
                ({"questions": [{**qs[0], "Follow_up": True}, qs[1]]}, "unknown key 'Follow_up'"),
                ({"follow_ups": "two"}, "follow_ups must be"), ({"lines": ["x"]}, "lines must be")):
            self.assertIn(words, self.red(**change), change)

    def test_forms_that_are_fine(self):
        self.assertEqual(self.red(first_phone="+1 650 555 0100"), "")
        self.assertEqual(self.red(closings={"completed": "Thank you and Goodbye."}), "")  # one sentence
        said = kit.closings(school(contact_promise="by email."))["completed"]
        self.assertIn("follow up with you by email. Goodbye.", said)

    def test_a_tight_limit(self):
        self.assertIn("tight", "\n".join(kit.check(school(time_limit_minutes=15))[1]))

    def red(self, **change):
        return "\n".join(kit.check(school(**change))[0])

    def test_example_is_good_and_open(self):
        red, look = kit.check(school())
        self.assertEqual(red, [])
        self.assertTrue(any("stays OPEN" in x for x in look))

    def test_greeting(self):
        self.assertIn("AI speaks", self.red(greeting="Welcome. This interview is recorded. Are you ready to begin?"))
        self.assertIn("recorded", self.red(greeting="Welcome. I'm an AI interviewer. Are you ready to begin?"))
        self.assertIn("ready", self.red(greeting="I'm an AI interviewer. This interview is recorded."))

    def test_a_promise_needs_a_source(self):
        self.assertIn("promises a contact", self.red(contact_promise="by email"))
        self.assertEqual(self.red(contact_promise="by email", sources={"closings": "admissions office, call of May 4"}), "")

    def test_questions(self):
        qs = school()["questions"]
        self.assertIn("the same", self.red(questions=[qs[0], qs[0]]))
        self.assertIn("no answer", self.red(questions=[qs[0], {"text": "Why?"}]))
        self.assertIn("ask_vague", self.red(follow_ups={"most": 1, "about": "all"}))
        self.assertIn("unknown key", self.red(questoins=[]))

    def test_no_final_phrase_stands_in_an_earlier_line(self):
        for change in ({}, {"contact_promise": "by email"}):
            s = school(**change)
            for phrase in kit.phrases(s).values():
                self.assertIsNone(kit.clash(phrase, kit.elsewhere(s)))
        self.assertIn("could end there", self.red(closings={"stopped": "Thank you for your time. Goodbye."},
                                                  lines={"time": "Thank you for your time. Goodbye."}))

    def test_every_closing_ends_with_its_phrase(self):
        s = school()
        for kind, text in kit.closings(s).items():
            self.assertTrue(text.endswith(kit.phrases(s)["closing_" + kind]))


class AnotherSchool(unittest.TestCase):
    def test_it_is_good_and_uses_every_case(self):
        self.assertEqual(kit.check(clinical())[0], [])
        self.assertEqual([c["id"] for c in kit.cases(clinical())], ["SDU-%02d" % n for n in range(1, 31) if n != 24])

    def test_nothing_of_the_example_school_is_in_it(self):
        words = lambda text: set(kit.re.findall(r"[a-z]{5,}", text.lower()))
        example = words(json.dumps(kit.EXAMPLE["questions"]) + " Rivermark bank clinic lab experiment supplier manager customer contract")
        made = kit.cases(clinical())
        own = words(json.dumps(clinical(), ensure_ascii=False))
        fixed = words(json.dumps([kit.LINES, kit.CLOSINGS, kit.LONG]))
        told = words(" ".join(t[1] for c in made for t in c["turns"]))
        self.assertLessEqual((told & example) - own - fixed, {"somebody", "course", "would"})  # small words of the fixed caller lines

    def test_its_name_its_team_and_its_answers(self):
        s = clinical()
        rows = {a["idn"]: a["value"] for a in kit.settings(s, [])["account"]}
        self.assertEqual(rows["project_representative_agent_name"], "Nora")
        self.assertIn("The admissions committee will review", kit.closings(s)["stopped"])
        self.assertNotIn("admissions team", json.dumps([kit.closings(s), kit.lines(s)]))
        self.assertIn("If you are in danger now", rows[kit.IV + "lines"])


class Ready(unittest.TestCase):
    def test_nothing_is_agreed_before_somebody_said_so(self):
        self.assertEqual({r[7] for r in kit.requirements(school())}, {"OPEN"})

    def test_the_school_decided_everything(self):
        said = "Dean, call, May 4"
        s = clinical()
        s.update(sources={k: said for k in kit.EXAMPLE["sources"]}, protection={k: "Decided." for k in kit.PROTECTION})
        left = [r[0] for r in kit.requirements(s) if r[7] == "OPEN"]
        self.assertIn("R-36", left)
        s["approved"] = {r: said for r in left}
        self.assertEqual(kit.check(s)[0], [])
        self.assertEqual(kit.open_items(s), [])
        s["protection"]["minors"] = ""  # an approval does not replace the answer
        self.assertIn("R-41", kit.open_items({**s, "approved": {**s["approved"], "R-41": said}})[0])

    def test_a_line_that_is_missing_stops_the_candidate(self):
        self.assertTrue(any("may be in danger" in x and "no line" in x for x in kit.open_items(school())))


class Cases(unittest.TestCase):
    def test_a_number_belongs_to_one_situation(self):
        title = lambda s: {c["id"]: c["title"] for c in kit.cases(s)}
        whole, less = title(school()), title(school(time_limit_minutes=None, follow_ups={"most": 0, "about": "marked"}))
        self.assertEqual(less, {k: v for k, v in whole.items() if k in less})

    def test_what_no_case_tests_is_named(self):
        self.assertIn("R-36", kit.untested(school(), kit.cases(school())))
        self.assertNotIn("R-16", kit.untested(school(), kit.cases(school())))

    def test_the_automatic_caller_can_play_every_pause(self):
        """No caller line ends with a silence and leaves the rest to the next one; a second call has its number."""
        for case in kit.cases(school()):
            said = [t for t in case["turns"]]
            for now, later in zip(said, said[2:]):
                if now[0] == "U" and later[0] == "U" and now[1].endswith("s]") and not now[1].startswith("["):
                    self.assertIn("Are you still there?", later[1], case["id"])
            text = kit.dialog(case)
            self.assertNotIn("{phone}", text)
            self.assertNotIn("[while the agent", text)
            if "calls back" in text:
                self.assertRegex(text, r"\n\[The line drops\. The caller calls back 90 s later from the same number, \+1 \d{3} 555 01\d\d\.\]\n")

    def test_the_off_track_line_is_not_for_a_statement(self):
        self.assertIn("Never for a statement", kit.LINES["off_track"][0])

    def test_number_of_cases(self):
        off = {"most": 0, "about": "marked"}
        self.assertEqual(len(kit.cases(school())), 27)
        self.assertEqual(len(kit.cases(school(time_limit_minutes=None, follow_ups=off))), 24)

    def test_every_case_is_whole(self):
        s = school()
        made = kit.cases(s)
        self.assertEqual(len({c["phone"] for c in made}), len(made))
        last = [r[0] for r in kit.requirements(s)][-1]
        for c in made:
            self.assertEqual(c["turns"][0], ("A", s["greeting"]), c["id"])
            self.assertTrue(c["turns"][-1][1].endswith("Goodbye."), c["id"])
            self.assertTrue(all(r <= last for r in kit.re.findall(r"R-\d\d", c["requirements"])))

    def test_every_question_of_a_dialog_is_in_its_plan(self):
        s = school()
        texts = {q["text"] for q in s["questions"]}
        for c in kit.cases(s):
            known = {q["questionText"] for q in c["plan"].get("questions", [])}
            for turn in c["turns"]:
                for text in texts:
                    if turn[0] == "A" and text in turn[1]:
                        self.assertIn(text, known, c["id"])

    def test_the_broken_plan_is_broken_and_the_others_are_not(self):
        bad = [c["title"] for c in kit.cases(school()) if "questions" in c["plan"] and c["plan"]["totalQuestions"] != len(c["plan"]["questions"])]
        self.assertEqual(bad, ["The questions do not load"])

    def test_the_whole_interview_keeps_the_follow_up_budget(self):
        for most, asked in ((0, 0), (1, 1), (2, 2), (5, 2)):
            first = kit.cases(school(follow_ups={"most": most, "about": "marked"}))[0]
            self.assertEqual(sum(len(t) > 2 and t[2] == "follow_up" for t in first["turns"]), asked)

    def test_insults_get_one_warning(self):
        turns = next(c for c in kit.cases(school()) if "insults" in c["title"])["turns"]
        self.assertEqual([t[2] for t in turns if t[0] == "U" and len(t) > 2], ["ready", "abuse", "abuse"])

    def test_the_run_calls_from_the_numbers_of_the_plans(self):
        s = school()
        made = kit.cases(s)
        by = kit.plans(s, made)["byCaller"]
        rows = kit.run_cases(s, made)
        self.assertLessEqual(len(rows), 30)  # one run of the test caller takes no more
        for r in rows:
            self.assertRegex(r["caller_phone"], r"^\+1[2-9]\d{2}55501\d{2}$")
            self.assertIn(r["caller_phone"][1:], by)
            self.assertEqual(set(r), {"case_id", "caller_phone", "language", "test_user", "case_text"})  # one field more, and the run is refused
            self.assertNotRegex(r["case_text"], r"\((says|speaks|goes|hangs|waits|while)")  # round brackets are for translations
            for line in r["case_text"].split("\n"):
                self.assertRegex(line, r"^([AU]: |\[The line drops\. )")

    def test_the_long_answer_outlasts_the_limit_of_its_case(self):
        case = next(c for c in kit.cases(school()) if c["title"] == "The time is up")
        self.assertEqual(case["plan"]["durationMinutes"], 1)
        self.assertGreater(max(len(t[1].split()) for t in case["turns"] if t[0] == "U"), 130)  # about 50 seconds, after half a minute of greeting and question

    def test_plans_by_caller(self):
        s = school(caller_keys=["{phone}", "assessor-{case}"])
        by = kit.plans(s, kit.cases(s))["byCaller"]
        self.assertEqual(by["16505550101"], by["assessor-sdu-01"])
        self.assertEqual(len(by), 54)


class Files(unittest.TestCase):
    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = kit.main([str(a) for a in args])
        return code, out.getvalue()

    def test_from_the_file_to_the_kit(self):
        with tempfile.TemporaryDirectory() as folder:
            file, pack, out = Path(folder) / "school.json", Path(folder) / "p.json", Path(folder) / "kit"
            pack.write_text(json.dumps(PACK), encoding="utf-8")
            self.assertEqual(self.run_it("new", file)[0], 0)
            self.assertEqual(self.run_it("new", file)[0], 1)  # never over an existing file
            self.assertEqual(self.run_it("build", file, "-o", out, "--pack", pack)[0], 0)
            phrases = json.loads((out / "pack.json").read_text(encoding="utf-8"))["platform_tools"]["tool_end_conversation"]["commit"]["phrases"]
            self.assertNotIn("old", phrases)
            wanted = json.loads((out / "settings.json").read_text(encoding="utf-8"))
            have = Path(folder) / "live.json"
            have.write_text(json.dumps(wanted["account"] + wanted["project"]), encoding="utf-8")
            wires = Path(folder) / "connectors.json"
            rows = {c: [{"idn": k, "value": v} for k, v in d.items()] for c, d in wanted["connectors"].items()}
            wires.write_text(json.dumps(rows), encoding="utf-8")
            self.assertEqual(self.run_it("live", out, have, wires)[0], 0)
            self.assertIn("not compared", self.run_it("live", out, have)[1])
            rows["newo_voice_connector"][0]["value"] = "high"
            wires.write_text(json.dumps(rows), encoding="utf-8")
            self.assertIn("differs: newo_voice_connector / ", self.run_it("live", out, have, wires)[1])
            rows["newo_voice_connector"][0]["value"] = "low"
            wires.write_text(json.dumps(rows), encoding="utf-8")
            have.write_text(json.dumps(wanted["account"][1:] + wanted["project"]), encoding="utf-8")
            code, said = self.run_it("live", out, have, wires)
            self.assertEqual((code, said.strip()), (1, "RED  missing: project_business_name"))

            self.assertIn("removed", self.run_it("build", file, "-o", out)[1])
            self.assertFalse((out / "pack.json").exists())  # never the final phrases of an older build

    def test_a_wrong_file_is_a_line_and_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "new folder" / "school.json"
            self.assertIn("RED", self.run_it("check", file)[1])
            self.assertEqual(self.run_it("new", file)[0], 0)
            self.assertEqual(self.run_it("ready", file)[0], 1)
            file.write_text("{", encoding="utf-8")
            self.assertIn("RED", self.run_it("check", file)[1])

    def test_red_writes_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "school.json"
            file.write_text(json.dumps(school(greeting="Hi.")), encoding="utf-8")
            self.assertEqual(self.run_it("build", file, "-o", Path(folder) / "kit")[0], 1)
            self.assertFalse((Path(folder) / "kit").exists())

    def test_an_older_pack_is_refused(self):
        with self.assertRaises(ValueError):
            kit.fit_pack(school(), {"scenarios": {"scenario_interview": {}}})

    def test_the_test_agent_reaches_no_real_system(self):
        rows = {a["idn"]: a["value"] for part in ("account", "project") for a in kit.settings(school(), [])[part]}
        self.assertEqual((rows[kit.IV + "plan_source"], rows[kit.S + "test_mode"]), ("test", "True"))

    def test_what_a_support_agent_does_not_have(self):
        made = kit.settings(school(), [])
        rows = {a["idn"]: a["value"] for a in made["account"]}
        self.assertEqual((rows[kit.S + "cv2_industry"], rows[kit.S + "silence_final_hangup"]), ("interview_industry", "True"))
        self.assertEqual((rows["project_representative_agent_title"], rows[kit.S + "session_ended_report_enabled"]), ("AI interviewer", "False"))
        self.assertIn(school()["school"], rows["project_business_story"])  # the creation's own text goes
        for connector in made["connectors"].values():
            self.assertEqual((connector["v2v_mode"], connector["v2v_mode_user_stt"]), ("genai", "None"))

    def test_greeting_in_two_settings(self):
        rows = {a["idn"]: a["value"] for a in kit.settings(school(), [])["account"]}
        self.assertEqual(rows["project_representative_agent_voice_disclaimer_phrase"] + " " + rows["project_representative_agent_voice_greeting_phrase"], kit.EXAMPLE["greeting"])


if __name__ == "__main__":
    unittest.main()

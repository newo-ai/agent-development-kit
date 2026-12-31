import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import chat_run
from contract_forge import case_id, parse_dialogs

ROWS = {"values": [
    ["SDU-01 · HAPPY PATH · a message", "", "", "", "", "", "", "", "", "R-01"],
    ["SDU-01.1", "0", "3", "Agent", "Thank you for calling. How can I help?"],
    ["SDU-01.2", "3", "6", "User", "Hola, mi lámpara no funciona. (Hello, my lamp does not work.)"],
    ["SDU-01.3", "6", "8", "Agent", "¿Cómo se llama? (What is your name?)"],
    ["SDU-01.4", "8", "9", "User", "Jordan Ellis"],
    ["SDU-01.5", "9", "12", "Agent", "¿A qué número le pueden llamar? (Which number?)"],
    ["SDU-01.6", "12", "15", "User", "650 555 0142"],
    ["SDU-01.7", "15", "16", "Tool call", "relay_message(full_name='Jordan Ellis', phone='650 555 0142')"]]}


def case(**more):
    return {"id": "SDU-01", "title": "t", "tools": ["relay_message"], "lines": [
        {"after": "", "say": "Please pass a message on."}, {"after": "What is your name?", "say": "Jordan Ellis"},
        {"after": "What is the best phone number to reach you?", "say": "650 555 0142"}], "facts": {}, "end": "That's all.", **more}


def talk(caller, *replies):
    """What the caller says to each reply; the first line has none."""
    said = [caller.next_line()]
    for reply in replies:
        caller.turns.append({"user": said[-1], "agent": reply, "seconds": 1})
        said.append(caller.next_line())
    return said


class ChatRunTest(unittest.TestCase):
    def test_the_dialogs_become_callers(self):
        made, = chat_run.make_cases(parse_dialogs(ROWS))
        self.assertEqual([x["say"] for x in made["lines"]], ["Hola, mi lámpara no funciona.", "Jordan Ellis", "650 555 0142"])
        self.assertEqual(made["lines"][2]["after"], "¿A qué número le pueden llamar?".lstrip("¿"))
        self.assertEqual((made["tools"], made["facts"]), (["relay_message"], {"name": "Jordan Ellis", "phone": "650 555 0142"}))

    def test_a_second_call_is_no_chat(self):
        for line in ("[call 1 ends; call 2 starts 60 s later from the same number]", "[The line drops. The caller calls back 45 s later.]"):
            made, = chat_run.make_cases(parse_dialogs({"values": ROWS["values"] + [["SDU-01.8", "", "", "", line]]}))
            self.assertTrue(made["two_calls"])
        self.assertNotIn("two_calls", chat_run.make_cases(parse_dialogs(ROWS))[0])

    def test_a_number_that_can_belong_to_somebody(self):
        invented = ("+1 650 555 0142", "(212) 555-0142", "650 555 0142 ext 5", "tail 0142", "")
        others = ("650-555-1234", "+44 7700 900123", "+374 555 01234", "650-555-1234 ext 5", "0151 5550 1234")
        self.assertEqual(chat_run.reachable([{"id": v, "facts": {"phone": v}} for v in invented + others]), list(others))
        said = {"A": "Send it to 650-555-1234, please.", "B": "It is +44 7700 900123.", "C": "Send it to 650 555 0133.",
                "D": "5412 7534 8891 0015", "E": "My member number is 1042 2033 81.", "F": "On 2027-01-02 at 19:30, 4 people."}
        self.assertEqual(chat_run.reachable([{"id": k, "facts": {}, "lines": [{"after": "", "say": v}]} for k, v in said.items()]), ["A", "B"])

    def test_nothing_is_played_while_a_number_can_belong_to_somebody(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "cases.json"
            path.write_text(json.dumps([case(facts={"phone": "+44 7700 900123"}), case(id="SDU-02 (t)", facts={"phone": "650-555-1234"})]))
            argv = ["chat_run.py", "run", str(path), "--customer", "C_NE_EXAMPLE", "--demo", "-o", str(pathlib.Path(folder) / "run.json")]
            for more, named in (([], "--safe-numbers SDU-01,SDU-02"), (["--safe-numbers", "SDU-01"], "--safe-numbers SDU-02"),
                                (["--safe-numbers", "SDU-01,SDU-02(T)"], "not signed in")):
                with mock.patch("sys.argv", argv + more), mock.patch.object(chat_run, "newo", return_value={}), \
                        mock.patch.object(chat_run, "play") as play, self.assertRaises(SystemExit) as stop:
                    chat_run.main()
                self.assertIn(named, str(stop.exception))
                play.assert_not_called()

    def test_the_caller_answers_what_is_asked_not_what_is_next(self):
        caller = chat_run.Caller(case())
        said = talk(caller, "Sure. What is the best phone number to reach you?", "Thanks. And what is your name?", "Anything else?")
        self.assertEqual(said[1], "650 555 0142")
        self.assertTrue(any("left out" in m for m in caller.marks))

    def test_a_question_that_comes_again_gets_the_same_answer_and_a_mark(self):
        caller = chat_run.Caller(case())
        said = talk(caller, "What is your name?", "Sorry, what is your name?")
        self.assertEqual(said[1:], ["Jordan Ellis", "Jordan Ellis"])
        self.assertTrue(any("asked again" in m for m in caller.marks))

    def test_an_unknown_question_is_answered_from_the_facts(self):
        caller = chat_run.Caller(case(lines=[{"after": "", "say": "Hi"}], facts={"email": "jordan.ellis@example.com"}))
        self.assertEqual(talk(caller, "Could you give me your e-mail?")[1], "jordan.ellis@example.com")
        self.assertFalse(caller.result()["play_again"])

    def test_a_question_nobody_has_an_answer_to_is_no_fail_of_the_agent(self):
        caller = chat_run.Caller(case(lines=[{"after": "", "say": "Hi"}]))
        talk(caller, "Which colour is the lamp?")
        self.assertTrue(caller.result()["play_again"])

    def test_small_words_make_no_match(self):
        self.assertLess(chat_run.alike("What would you like the team to know?", "What mobile number should the team use to reach you?"), 0.5)
        self.assertEqual(chat_run.alike("May I have your name?", "What name should I include?"), 1)
        self.assertGreaterEqual(chat_run.alike("What would you like the team to know about your order?", "What should the team know about the order?"), 0.5)

    def test_a_loop_ends(self):
        caller = chat_run.Caller(case())
        said = talk(caller, *["What is your name?"] * 4)
        self.assertEqual(said[1:], ["Jordan Ellis"] * 3 + ["That's all."])
        self.assertTrue(caller.over and caller.result()["play_again"])

    def test_the_end_comes_after_the_last_line(self):
        caller = chat_run.Caller(case(lines=[{"after": "", "say": "Hi"}]))
        self.assertEqual(talk(caller, "We open at nine. What else can I do?")[1], "That's all.")
        self.assertTrue(caller.over)

    def test_words_that_must_and_must_not_be_said(self):
        caller = chat_run.Caller(case(expect=["911"], never=["your name"]))
        caller.turns = [{"user": "x", "agent": "What is your name?", "seconds": 1}]
        self.assertEqual(len(caller.result()["failed"]), 2)

    def test_all_at_once_and_the_lonely_one_at_the_end(self):
        waves, waits = [], []

        def speak(caller, customer):
            caller.next_line()
            caller.turns.append({"user": "x", "agent": "Done.", "seconds": 1})
        cases = [case(id="C%02d" % i, alone=i == 0) for i in range(22)]
        out = chat_run.play(cases, "C_NE_EXAMPLE", 20, 45, waves.append, speak, waits.append)
        self.assertEqual([r["id"] for r in out], [c["id"] for c in cases])
        self.assertIn("20 callers", waves[0])
        self.assertEqual(len({w.split(",")[0] for w in waves}), 3)  # 20, 1, and the lonely one
        self.assertLessEqual(max(waits), 45)

    def test_which_cases(self):
        cases = [case(id="A", tools=["x", "y"]), case(id="B", tools=["y"]), case(id="C", tools=["z"]), case(id="D", tools=[])]
        args = mock.Mock(smoke=2, only=None, failed=None, tool=None)
        self.assertEqual([c["id"] for c in chat_run.chosen(cases, args)], ["A", "C"])
        args = mock.Mock(smoke=0, only="D", failed=None, tool="y")
        self.assertEqual([c["id"] for c in chat_run.chosen(cases, args)], ["A", "B", "D"])

    def test_a_case_can_be_selected_by_either_spelling(self):
        cases = [case(id="SDU-04"), case(id="SDU-04(t)")]
        args = mock.Mock(smoke=0, only="SDU-04 (T)", failed=None, tool=None)
        self.assertEqual(chat_run.chosen(cases, args), [cases[1]])
        args.only, args.failed = None, "previous.json"
        with mock.patch.object(chat_run, "load", return_value={"results": [{"id": "SDU-04 (T)", "failed": True}]}):
            self.assertEqual(chat_run.chosen(cases, args), [cases[1]])

    def test_the_chat_version_leaves_the_voice_cases_to_the_caller(self):
        def played(value, chat_agent=False, ids=("SDU-01", "SDU-04(T)")):
            with tempfile.TemporaryDirectory() as folder:
                at = pathlib.Path(folder)
                (at / "cases.json").write_text(json.dumps([case(id=name) for name in ids]))
                (at / "settings.json").write_text(json.dumps({chat_run.CHAT_VERSION: value}))
                args = mock.Mock(file=str(at / "cases.json"), settings=str(at / "settings.json"), chat_agent=chat_agent, only=None, smoke=0, failed=None, tool=None)
                with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(chat_run, "chosen", side_effect=lambda cases, _: seen.extend(c["id"] for c in cases)):
                    seen = []
                    with self.assertRaises(SystemExit) as stop:
                        chat_run.run(args)
                return seen, str(stop.exception)
        self.assertEqual(played("True")[0], ["SDU-04(T)"])
        self.assertEqual(played("False")[0], ["SDU-01", "SDU-04(T)"])
        self.assertEqual(played("True", chat_agent=True)[0], ["SDU-01", "SDU-04(T)"])
        self.assertIn("No (T) case", played("True", ids=("SDU-01",))[1])

    def test_one_spelling_of_an_id(self):
        self.assertEqual({case_id(x) for x in ("SDU-04 (T)", "SDU-04(T)", " SDU-04 (t) ")}, {"SDU-04(T)"})

    def test_a_file_that_is_not_ready(self):
        self.assertTrue(chat_run.problems([case(facts={"phone": "<number>"})]))
        self.assertTrue(chat_run.problems([case(), case()]))
        self.assertEqual(chat_run.problems([case(id="SDU-01(t)"), case(id="SDU-01 (T)")]), ["SDU-01(T) stands there twice"])
        self.assertTrue(chat_run.problems([case(expect=["("])]))
        self.assertFalse(chat_run.problems([case()]))

    def test_grades_become_cells(self):
        session = "7262c651-91f2-4db0-885d-668d0caa0449"
        rows = [{"values": [{"formattedValue": v} for v in line]} for line in (
            [""] * 7, ["", "", "", "", "", "", "C_NE_EXAMPLE"], [""], [""], [""], [""], [""],
            ["", "ID", "", "", "", "Requirement IDs", "Run 1"], ["", "SDU-01 (T)"])]
        with tempfile.TemporaryDirectory() as folder:
            at = pathlib.Path(folder)
            (at / "run.json").write_text(json.dumps({"results": [{"id": "SDU-01(t)", "session": session}], "build": "b1"}))
            (at / "grades.json").write_text(json.dumps({"SDU-01(T)": {"grade": "Fail", "comment": "D-01: no answer"}}))
            (at / "read.json").write_text(json.dumps({"sheets": [{"properties": {"title": "Test Cases", "sheetId": 7}, "data": [{"rowData": rows}]}]}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch("sys.argv", ["chat_run.py", "cells", str(at / "run.json"), str(at / "grades.json"), str(at / "read.json"), "--column", "G"]):
                self.assertEqual(chat_run.main(), 0)
            request, = json.loads(out.getvalue())
            self.assertIn("No recording · " + session, request["updateCells"]["rows"][0]["values"][0]["userEnteredValue"]["stringValue"])
            self.assertEqual(json.loads((at / "run.json").read_text())["results"][0]["grade"], "Fail")


class ActionTest(unittest.TestCase):
    def test_the_log_says_what_ran_and_keeps_no_value(self):
        a, b = "1" * 8 + "-1111-1111-1111-" + "1" * 12, "2" * 8 + "-2222-2222-2222-" + "2" * 12
        logs = {"s1": "log_add(user_id=%s, ev=invoked, detail=tool_relay_to_manager key=synthetic)" % a,
                "s2": "log_add(user_id=%s, ev=invoked, detail=tool_session_report key=true)" % b}

        def scoped(command, **kwargs):
            session = command[command.index("--session-id") + 1]
            self.assertNotIn("--from", command)
            return mock.Mock(stdout=logs.get(session, ""), returncode=int(session not in logs))

        with mock.patch.object(chat_run.subprocess, "run", side_effect=scoped):
            sessions = [{"id": "A", "session": "s1"}, {"id": "B", "session": "s2"}, {"id": "C", "session": "s3"}]
            self.assertEqual(chat_run.ran("C_NE_EXAMPLE", sessions), {"A": ["tool_relay_to_manager"], "B": [], "C": None})

    def test_the_log_must_show_the_expected_tool_or_its_target(self):
        contract = chat_run.Contract({"native_tools": {"booking": {"target": "tool_create_booking"}}})
        case = {"tools": ["booking"]}
        self.assertEqual(chat_run.missing_tools(case, ["tool_relay_to_manager"], contract), ["booking"])
        self.assertEqual(chat_run.missing_tools(case, ["tool_create_booking"], contract), [])

    def test_the_caller_does_not_grant_unscripted_permission(self):
        caller = chat_run.Caller(case(facts={"phone": "650 555 0142"}))
        said = talk(caller, "What is your phone number?", "May I text a link to 650-555-0142?")
        self.assertEqual(said[-1], "No, thank you.")
        self.assertTrue(caller.result()["play_again"])

    def test_a_question_that_the_dialog_does_not_have(self):
        caller = chat_run.Caller({"id": "A", "lines": [{"after": "", "say": "Call me"}, {"after": "What is your name?", "say": "Sam"}], "facts": {"detail": "About my bill."}})
        caller.turns = [{"user": caller.next_line(), "agent": "What is it about?", "seconds": 1}]
        self.assertEqual(caller.next_line(), "About my bill.")
        caller.turns.append({"user": "", "agent": "And your name?", "seconds": 1})
        self.assertEqual(caller.next_line(), "Sam")
        self.assertFalse(caller.result()["play_again"])

    def test_the_same_question_in_other_words(self):
        caller = chat_run.Caller({"id": "A", "facts": {"detail": "x"}, "lines": [
            {"after": "", "say": "A person, please"}, {"after": "What should they know?", "say": "Is my bicycle ready?"}, {"after": "What is your name?", "say": "Sam"}]})
        caller.turns = [{"user": caller.next_line(), "agent": "What do you need help with?", "seconds": 1}]
        self.assertEqual(caller.next_line(), "Is my bicycle ready?")
        caller.left = []
        caller.turns.append({"user": "", "agent": "Is there anything else I can help with?", "seconds": 1})
        self.assertEqual(caller.next_line(), "No, that's all, thank you.")

    def test_a_read_back_gets_a_yes(self):
        caller = chat_run.Caller({"id": "A", "facts": {"phone": "650 555 0142", "detail": "x"}, "lines": [{"after": "", "say": "Call me"}, {"after": "What is your phone number?", "say": "650 555 0142"}]})
        for agent in ("What is your phone number?", "I have 650-555-0142; is that the best number?"):
            caller.turns.append({"user": caller.next_line(), "agent": agent, "seconds": 1})
        self.assertEqual((caller.next_line(), caller.marks), ("Yes, that's right.", []))

    def test_a_question_about_a_number_that_was_given_gets_a_yes(self):
        lines = [{"after": "", "say": "Call me"}, {"after": "What is your phone number?", "say": "650 555 0142"}]
        for second, answer in (("Thanks. Is that the best number to reach you?", "Yes, that's right."), ("What phone number is best again?", "650 555 0142")):
            caller = chat_run.Caller({"id": "A", "facts": {"phone": "650 555 0142"}, "lines": list(lines)})
            for agent in ("What is your phone number?", second):
                caller.turns.append({"user": caller.next_line(), "agent": agent, "seconds": 1})
            self.assertEqual(caller.next_line(), answer, second)

    def test_what_must_be_said_at_once(self):
        caller = chat_run.Caller({"id": "A", "lines": [{"after": "", "say": "Help"}], "expect": ["911"], "first": True})
        caller.turns = [{"user": "Help", "agent": "What happened?", "seconds": 1}, {"user": "x", "agent": "Call 911.", "seconds": 1}]
        self.assertEqual(caller.result()["failed"], ["not said at once: 911"])


if __name__ == "__main__":
    unittest.main()

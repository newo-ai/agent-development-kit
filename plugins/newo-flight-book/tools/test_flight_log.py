"""python3 -m unittest test_flight_log   (in the folder tools)

The hook of the Implementation Log, run the way Claude Code runs it: one event on stdin, JSON or nothing on stdout."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HOOKS = pathlib.Path(__file__).resolve().parent.parent / "hooks"
sys.path.insert(0, str(HOOKS))
import flight_log

BOOK = "sheet-1"
OFFERED = "offer the user two things in one question"
ROW = [["2026-12-28 10:00", "sam@example.com", "User", "Change the greeting"]]


@unittest.skipUnless(shutil.which("sh"), "no sh on this computer")
class Session(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.agent("Z_NE_BOOKED", book=BOOK)

    def agent(self, idn, **facts):
        """What is known about an agent on this computer: a fresh health check, unless the test says otherwise."""
        (self.root / "state").mkdir(exist_ok=True)
        fresh = {"at": int(time.time()), "red": 0, "link": True, "harness": flight_log.tools().harness()}
        (self.root / "state" / (idn + ".json")).write_text(json.dumps(dict({"idn": idn, "health": fresh}, **facts)))

    def reason(self, reply):
        return reply["hookSpecificOutput"]["permissionDecisionReason"] if self.refused(reply) else ""

    def test_an_agent_that_exists_gets_the_offer_of_a_health_check_first(self):
        old = {"at": int(time.time()), "red": 0, "link": True, "harness": "3.1.0"}
        for facts, words in (({"health": {}}, "no health check"), ({"health": old}, "made by 3.1.0"), ({"health": dict(old, harness=flight_log.tools().harness(), at=5)}, "older than a month"), ({}, "")):
            with self.subTest(words=words):
                shutil.rmtree(self.root / "data", ignore_errors=True)
                self.agent("Z_NE_BOOKED", book=BOOK, **facts)
                self.load("nfb-harness")
                self.read_log()
                told = [OFFERED in self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"] for _ in range(2)]
                self.assertEqual([bool(words), False], told)
                first, second = self.change("PreToolUse"), self.change("PreToolUse")
                self.assertIn(words, self.reason(first))
                self.assertEqual(bool(words), self.refused(first))
                self.assertFalse(self.refused(second))

    def test_without_a_book_the_harness_alone_offers_it_too(self):
        self.load("nfb-harness")
        self.assertIn(OFFERED, self.reason(self.change("PreToolUse")))
        self.assertIsNone(self.change("PreToolUse"))

    def test_an_agent_of_this_session_a_demo_and_a_build_hear_no_offer(self):
        self.load("nfb-harness")
        self.send("PostToolUse", "mcp__newo-knowledge__create_agent", {"business_name": "x"})
        self.assertIsNone(self.change("PreToolUse"))
        shutil.rmtree(self.root / "data")
        self.load("nfb-demo")
        self.assertIsNone(self.change("PreToolUse"))
        shutil.rmtree(self.root / "data")
        self.load("nfb-harness")
        self.build()
        self.assertIsNone(self.change("PreToolUse"))

    def send(self, kind, tool="", data=None, off="", **more):
        event = dict({"session_id": "s-1", "cwd": str(self.project), "hook_event_name": kind, "tool_name": tool, "tool_input": data or {}}, **more)
        env = dict(os.environ, CLAUDE_PLUGIN_DATA=str(self.root / "data"), NEWO_FLIGHT_BOOK_HOOKS=off, NEWO_FLIGHT_BOOK_STATE=str(self.root / "state"), NEWO_FLIGHT_BOOK_UPDATES="off",
                   NEWO_FLIGHT_BOOK_COMMANDS=str(self.root / "commands.txt"))
        done = subprocess.run(["sh", str(HOOKS / "flight_log.sh")], input=json.dumps(event, ensure_ascii=False).encode("utf-8"),
                              stdout=subprocess.PIPE, cwd=str(self.project), env=env)
        self.assertEqual(done.returncode, 0)
        return json.loads(done.stdout) if done.stdout.strip() else None

    def load(self, skill):
        self.send("PostToolUse", "Skill", {"skill": "newo-flight-book:" + skill})

    def read_log(self):
        self.send("PostToolUse", "mcp__sheets__get_values", {"spreadsheetId": BOOK, "range": "'Implementation Log'!A1:D"})

    def write_log(self):
        self.send("PostToolUse", "mcp__sheets__append_values", {"spreadsheetId": BOOK, "range": "'Implementation Log'!A:D", "values": ROW})

    def change(self, kind="PostToolUse"):
        return self.send(kind, "mcp__newo-knowledge__update_attribute", {"idn": "greeting", "value": "Hello"}, tool_response={"session_id": "s-2"})

    def refused(self, reply):
        return bool(reply) and reply["hookSpecificOutput"].get("permissionDecision") == "deny"

    def build(self, **state):
        folder = self.project / "projects" / "spa"
        folder.mkdir(parents=True)
        (folder / "build.json").write_text(json.dumps(dict({"idn": "C_NE_EXAMPLE", "org": "o-1", "name": "Mia", "channel": "chat", "language": "English"}, **state)))

    def test_a_newer_harness_is_said_once_a_day(self):
        self.load("nfb-build")
        (self.root / "state" / "harness-version.txt").write_text("%d 99.0.0" % time.time())
        said = [self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"] for _ in range(2)]
        self.assertEqual([True, False], ["Harness 99.0.0 is published" in text for text in said])

    def test_after_a_break_the_log_is_read_again(self):
        self.load("nfb-build")
        self.read_log()
        self.assertNotIn("was not read", self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"])
        path = next((self.root / "data" / "flight-log").glob("*.txt"))
        os.utime(path, (time.time() - 7 * 3600,) * 2)
        self.assertIn("was not read", self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"])
        self.assertTrue(self.refused(self.change("PreToolUse")))
        self.read_log()
        self.assertNotIn("was not read", self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"])

    def test_a_closed_gate_refuses_an_install_and_a_run(self):
        self.build(yes={"words": "yes"})
        run = "python3 x/tools/chat_run.py run cases.json --customer %s -o runs/a.json"
        for tool, data in (("mcp__studio__reinstall_agent", {"organization_id": "o-1"}), ("mcp__studio__update_attribute", {
                "organization_id": "o-1", "idn": "project_attributes_setting_cv2_contract_org_layer", "value": "{}"}),
                           ("mcp__studio__start_assessor_run", {"target_organization_id": "o-1", "cases": [{}]}), ("Bash", {"command": run % "C_NE_EXAMPLE"})):
            reply = self.send("PreToolUse", tool, data)
            self.assertTrue(self.refused(reply), tool)
            self.assertIn("contract/dialogs.json", reply["hookSpecificOutput"]["permissionDecisionReason"])
        for tool, data in (("mcp__studio__reinstall_agent", {"organization_id": "o-2"}), ("Bash", {"command": run % "C_NE_OTHER"}),
                           ("mcp__studio__start_assessor_run", {"target_organization_id": "o-1", "cases": [{}], "check_only": True})):
            self.assertIsNone(self.send("PreToolUse", tool, data), tool)

    def test_an_opened_gate_lets_the_install_through(self):
        import datetime
        self.build(opened=[{"what": "install", "why": "x", "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}])
        self.assertIsNone(self.send("PreToolUse", "mcp__studio__reinstall_agent", {"organization_id": "o-1"}))

    def test_a_new_session_hears_where_the_build_stands(self):
        self.assertIsNone(self.send("SessionStart", source="startup"))
        self.build(yes={"words": "yes"})
        reply = self.send("SessionStart", source="startup")
        self.assertIn("step 2 of 9, Dialogs", reply["hookSpecificOutput"]["additionalContext"])

    def test_a_broken_state_file_stops_nothing(self):
        self.build()
        (self.project / "projects" / "spa" / "build.json").write_text("{")
        self.assertIsNone(self.send("PreToolUse", "mcp__studio__reinstall_agent", {"organization_id": "o-1"}))

    def test_another_project_hears_nothing_and_leaves_no_file(self):
        for reply in (self.send("UserPromptSubmit"), self.change("PreToolUse"), self.change(), self.send("Stop")):
            self.assertIsNone(reply)
        self.assertFalse((self.root / "data").exists())

    def test_a_session_without_a_book_stays_silent_next_to_one_with_a_book(self):
        self.load("nfb-harness")
        self.load("nfb-demo")
        self.change()
        self.assertIsNone(self.send("UserPromptSubmit"))
        self.assertIsNone(self.send("Stop"))

    def test_the_reminder_names_what_is_missing(self):
        self.load("nfb-sheet")
        text = self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Load the skill nfb-harness first", text)
        self.assertIn("was not read in this session", text)
        self.load("nfb-harness")
        self.read_log()
        text = self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("Load the skill", text)
        self.assertNotIn("was not read", text)
        self.assertIn("always in English", text)

    def test_the_line_in_the_project_folder_is_enough(self):
        (self.project / "AGENTS.md").write_text(flight_log.MARK + ": load the skill `nfb-harness` first.\n", encoding="utf-8")
        self.assertIn("nfb-harness", self.send("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"])
        self.assertTrue(self.refused(self.change("PreToolUse")))

    def test_a_change_before_the_log_was_read_is_refused_once(self):
        self.load("nfb-change")
        self.assertTrue(self.refused(self.change("PreToolUse")))
        self.assertIsNone(self.change("PreToolUse"))

    def test_after_the_log_was_read_a_change_goes_through_until_the_compaction(self):
        self.load("nfb-change")
        self.read_log()
        self.assertIsNone(self.change("PreToolUse"))
        self.send("SessionStart", source="compact")
        self.assertTrue(self.refused(self.change("PreToolUse")))

    def test_reading_and_test_events_are_no_change(self):
        self.load("nfb-test")
        for method, path in (("GET", "/api/v1/bff/customer/attributes"), ("POST", "/api/v1/events/connector")):
            self.assertIsNone(self.send("PreToolUse", "mcp__newo-knowledge__newo_request", {"method": method, "path": path}))
        self.assertTrue(self.refused(self.send("PreToolUse", "mcp__newo-knowledge__newo_request", {"method": "PUT", "path": "/api/v1/x"})))

    def test_the_command_line_counts_too(self):
        self.load("nfb-build")
        self.assertIsNone(self.send("PreToolUse", "Bash", {"command": "newo diff --only attributes"}))
        self.assertTrue(self.refused(self.send("PreToolUse", "Bash", {"command": "cd work && newo push --only attributes"})))

    def test_scripts_of_the_team_count_when_they_are_listed(self):
        self.load("nfb-build")
        self.read_log()
        run = {"command": "python3 tools/install.py agent \\\n  --apply"}
        self.send("PostToolUse", "Bash", run)
        self.assertIsNone(self.send("Stop"))
        (self.root / "commands.txt").write_text("# ours\n\n(broken\ninstall\\.py\\b[\\s\\S]*--apply\n", encoding="utf-8")
        self.send("PostToolUse", "Bash", {"command": "python3 tools/install.py agent"})
        self.assertIsNone(self.send("Stop"))
        self.send("PostToolUse", "Bash", run)
        self.assertEqual(self.send("Stop")["decision"], "block")

    def test_a_turn_with_a_change_does_not_end_without_a_row_after_it(self):
        self.load("nfb-build")
        self.read_log()
        self.send("UserPromptSubmit")
        self.write_log()
        self.change()
        reply = self.send("Stop")
        self.assertEqual(reply["decision"], "block")
        self.assertIn("The agent was changed", reply["reason"])
        self.assertIsNone(self.send("Stop", stop_hook_active=True))
        self.assertIsNone(self.send("Stop"))  # asked once for one set of changes
        self.change()
        self.write_log()
        self.assertIsNone(self.send("Stop"))

    def test_a_date_that_is_kept_as_text_in_the_sheet_is_a_row_too(self):
        self.load("nfb-build")
        self.read_log()
        self.change()
        self.send("PostToolUse", "mcp__sheets__append_values", {"spreadsheetId": BOOK, "range": "'Implementation Log'!A:D", "values": [["'" + ROW[0][0]] + ROW[0][1:]]})
        self.assertIsNone(self.send("Stop"))

    def install(self, kind="PostToolUse"):
        return self.send(kind, "mcp__newo-knowledge__reinstall_agent", {"organization_id": "o-1"})

    def write_contract(self, response=None, **data):
        stamp = "Read back on 2026-12-29 from the contract installed on the agent at 2026-12-29 10:00 UTC"
        args = {"spreadsheetId": BOOK, "range": "'Contract Design'!A2", "values": [[stamp]], **data}
        result = {"updatedRange": args["range"], "updatedRows": 1} if response is None else response
        self.send("PostToolUse", "mcp__sheets__update_values", args, tool_response=result)

    def test_an_install_needs_the_contract_tab_in_the_same_turn(self):
        self.load("nfb-change")
        self.read_log()
        self.install()
        self.assertIsNone(self.install("PreToolUse"))  # several fixes in one turn: the tab once, at the end
        self.install()
        reason = self.send("Stop")["reason"]
        self.assertIn("Contract Design", reason)
        self.assertIn("Implementation Log too", reason)
        self.assertIsNone(self.send("Stop"))
        self.assertIn("Contract Design", self.install("PreToolUse")["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertIsNone(self.install("PreToolUse"))  # refused once: the sheet may be out of reach
        self.install()
        self.write_contract()
        self.write_log()
        self.assertIsNone(self.send("Stop"))
        self.assertIsNone(self.install("PreToolUse"))

    def test_the_tab_is_known_by_its_second_line_and_a_layer_alone_is_no_install(self):
        self.load("nfb-build")
        self.read_log()
        self.send("PostToolUse", "mcp__newo-knowledge__update_attribute", {"idn": "project_attributes_setting_cv2_contract_org_layer", "value": "{}"})
        self.write_log()
        self.assertIsNone(self.send("Stop"))
        self.send("PostToolUse", "mcp__newo-knowledge__newo_request", {"method": "POST", "path": "/api/v1/events/connector", "body": {"event_idn": "cv2_install"}})
        self.write_contract(range="Contract Design!A2", values=[["Read back on 2026-12-29 from the contract installed on the agent at 2026-12-29 10:00 UTC"]])
        self.write_log()
        self.assertIsNone(self.send("Stop"))

    def test_only_a_successful_write_to_the_installed_agents_book_counts(self):
        self.load("nfb-change")
        self.read_log()
        self.install()
        self.send("PostToolUse", "mcp__sheets__append_values", {
            "spreadsheetId": BOOK, "range": "Implementation Log!A:D",
            "values": [["2026-12-29 10:00", "", "", "Contract Design still needs updating."]]})
        self.write_contract(spreadsheetId="another-book")
        self.write_contract(response={"isError": True})
        self.assertIn("Contract Design", self.send("Stop")["reason"])

    def test_a_successful_numeric_sheet_write_uses_metadata_for_that_book(self):
        self.load("nfb-build")
        self.read_log()
        self.install()
        sheets = {"sheets": [{"properties": {"title": "Contract Design", "sheetId": 2}}]}
        self.send("PostToolUse", "mcp__sheets__get_spreadsheet", {"spreadsheetId": BOOK},
                  tool_response={"content": [{"type": "text", "text": json.dumps(sheets)}]})
        stamp = "Read back on 2026-12-29 from the contract installed on the agent at 2026-12-29 10:00 UTC"
        request = {"updateCells": {"start": {"sheetId": 2, "rowIndex": 1, "columnIndex": 0},
                                   "rows": [{"values": [{"userEnteredValue": {"stringValue": stamp}}]}],
                                   "fields": "userEnteredValue"}}
        self.send("PostToolUse", "mcp__sheets__update_spreadsheet", {"spreadsheetId": BOOK, "requests": [request]},
                  tool_response={"replies": [{}]})
        self.write_log()
        self.assertIsNone(self.send("Stop"))

    def test_a_demo_has_no_contract_tab(self):
        self.load("nfb-demo")
        self.read_log()
        self.install()
        self.write_log()
        self.assertIsNone(self.send("Stop"))

    def test_a_write_to_the_book_needs_a_row_in_the_same_turn(self):
        self.read_log()
        self.write_log()
        self.send("UserPromptSubmit")
        self.send("PostToolUse", "mcp__sheets__update_values", {"spreadsheetId": "another", "range": "A1", "values": [["x"]]})
        self.assertIsNone(self.send("Stop"))
        self.send("PostToolUse", "mcp__sheets__update_values", {"spreadsheetId": BOOK, "range": "Requirements!A5", "values": [["x"]]})
        self.assertIn("The Flight Book was changed", self.send("Stop")["reason"])

    def test_three_messages_without_a_row_are_asked_for_once(self):
        self.read_log()
        for _ in range(2):
            self.send("UserPromptSubmit")
            self.assertIsNone(self.send("Stop"))
        self.send("UserPromptSubmit")
        self.assertIn("The last 3 messages", self.send("Stop")["reason"])
        self.send("UserPromptSubmit")
        self.assertIsNone(self.send("Stop"))
        self.write_log()
        for _ in range(2):
            self.send("UserPromptSubmit")
            self.assertIsNone(self.send("Stop"))

    def test_without_a_sheet_nobody_asks_for_rows(self):
        (self.project / "AGENTS.md").write_text(flight_log.MARK + "\n", encoding="utf-8")
        self.load("nfb-harness")
        self.load("nfb-discovery")  # the interview: the rows go into session-log.md
        for _ in range(7):
            self.assertTrue(self.send("UserPromptSubmit"))
            self.assertIsNone(self.send("Stop"))

    def test_the_question_for_quiet_messages_comes_back_only_after_a_row(self):
        def asked(turns):
            replies = []
            for _ in range(turns):
                self.send("UserPromptSubmit")
                replies.append(bool(self.send("Stop")))
            return replies
        self.read_log()
        self.assertEqual(asked(9), [False, False, True] + 6 * [False])
        self.write_log()
        self.assertEqual(asked(4), [False, False, True, False])

    def test_a_change_of_the_book_is_named_before_the_quiet_messages(self):
        self.read_log()
        for _ in range(2):
            self.send("UserPromptSubmit")
            self.send("Stop")
        self.send("UserPromptSubmit")
        self.send("PostToolUse", "mcp__sheets__update_values", {"spreadsheetId": BOOK, "range": "Requirements!A5", "values": [["x"]]})
        self.assertIn("The Flight Book was changed", self.send("Stop")["reason"])

    def test_a_row_written_with_its_format_counts(self):
        self.read_log()
        self.change()
        cell = {"userEnteredValue": {"stringValue": ROW[0][0]}}
        self.send("PostToolUse", "mcp__sheets__update_spreadsheet", {"spreadsheetId": BOOK, "requests": [{"appendCells": {"sheetId": 7, "rows": [{"values": [cell]}]}}]})
        self.assertIsNone(self.send("Stop"))

    def test_the_file_holds_no_text_of_the_work(self):
        self.load("nfb-build")
        self.read_log()
        self.write_log()
        self.change()
        kept = "".join(p.read_text(encoding="utf-8") for p in (self.root / "data").rglob("*.txt"))
        self.assertEqual(set(kept.split()), {"skill", "nfb-build", "read", "book", BOOK, "row", "change"})

    def book(self, **facts):
        """The proofs that the tools wrote for the book of this session."""
        self.build()
        (self.root / "state").mkdir(exist_ok=True)
        (self.root / "state" / "C_NE_EXAMPLE.json").write_text(json.dumps(dict({"idn": "C_NE_EXAMPLE", "book": BOOK, "step": "5.3 Test runs", "progress": "55%",
                                                                               "tabs": {"Test Cases": 7}}, **facts)))
        self.load("nfb-harness")
        self.read_log()

    def test_every_message_gets_its_form_also_after_a_compaction(self):
        self.book()
        for reply in (self.send("UserPromptSubmit", prompt="go on"), self.send("SessionStart", source="compact")):
            text = reply["hookSpecificOutput"]["additionalContext"]
            for word in ("55%", "/d/%s/" % BOOK, "emoji", "how long"):
                self.assertIn(word, text)

    def test_an_answer_without_percent_and_links_is_asked_for_them_once(self):
        self.book()
        self.send("UserPromptSubmit", prompt="go on")
        self.write_log()
        reply = self.send("Stop", last_assistant_message="All good.")
        self.assertIn("no memo", reply["reason"])
        self.assertIsNone(self.send("Stop", last_assistant_message="All good."))
        self.send("UserPromptSubmit", prompt="go on")
        self.write_log()
        self.assertIsNone(self.send("Stop", last_assistant_message="Stage 60%% done, https://docs.google.com/spreadsheets/d/%s/edit#gid=0" % BOOK))

    def test_the_test_caller_waits_for_the_book(self):
        run = "mcp__studio__start_assessor_run", {"customer_idn": "C_NE_EXAMPLE", "cases": [{}] * 5}
        self.book(links={"at": 1, "open": 2})
        with_gate = self.root / "project" / "projects" / "spa" / "build.json"
        with_gate.unlink()  # the gate of the book needs no project file
        self.assertIn("call links", self.send("PreToolUse", *run)["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertIsNone(self.send("PreToolUse", run[0], dict(run[1], check_only=True)))
        shutil.rmtree(str(with_gate.parent))
        self.book(links={"at": 1, "open": 0}, health={"at": 5, "red": 0, "link": True})
        with_gate.unlink()
        self.assertIsNone(self.send("PreToolUse", *run))

    def test_off_means_off_and_a_broken_event_is_no_error(self):
        self.load("nfb-build")
        self.assertIsNone(self.send("UserPromptSubmit", off="off"))
        done = subprocess.run([sys.executable, str(HOOKS / "flight_log.py")], input=b"not json", stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stdout), (0, b""))


class Settings(unittest.TestCase):
    def test_hooks_json_listens_to_every_tool_the_script_knows(self):
        hooks = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        heard = lambda kind, tool: any(re.search(h["matcher"], tool) for h in hooks[kind])
        for tool in flight_log.CHANGES | {"newo_request"}:
            for kind in ("PreToolUse", "PostToolUse"):
                self.assertTrue(heard(kind, "mcp__plugin_x_newo-knowledge__" + tool), tool)
        self.assertTrue(heard("PreToolUse", "Bash") and heard("PostToolUse", "Bash"))
        for tool in flight_log.SHEET_READS | flight_log.SHEET_WRITES:
            self.assertTrue(heard("PostToolUse", "mcp__sheets__" + tool), tool)
        self.assertFalse(heard("PreToolUse", "mcp__newo-knowledge__create_agent"))


if __name__ == "__main__":
    unittest.main()

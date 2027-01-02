"""python3 -m unittest test_samples   (in this folder)"""
import contextlib
import copy
import io
import json
import os
import pathlib
import re
import tempfile
import unittest

import samples as s

LINK, SYSTEM, PHONE = "restaurant/tables-by-link", "restaurant/tables-in-system", "ivr-support/routing-with-answers"
PAGE, INTERVIEW = "restaurant/tables-with-fallbacks", "interview/fixed-questions"


def quiet(work, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = work(*args)
    return code, out.getvalue()


class SamplesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = pathlib.Path(temp.name)
        self.contract = self.folder / "contract"

    def edit(self, name, work):
        data = s.load(self.contract / name)
        work(data)
        s.save(self.contract / name, data)

    def started(self, name=LINK):
        quiet(s.start, name, "it texts the link", self.folder)

    def finished(self, name=LINK):
        """Every fact filled in, no fictional name left."""
        self.started(name)
        card = s.load(s.LIBRARY / name / "sample.json")
        for file in s.FILES:
            path = self.contract / file
            if path.exists():
                text = path.read_text(encoding="utf-8")
                for left in card["sample_names"]:
                    text = text.replace(left, "Olive Bistro")
                path.write_text(s.re.sub(r"<[^<>\n]{2,80}>", "a fact", text), encoding="utf-8")
        self.edit("base.json", lambda b: [f.update(value_from="the website") for f in b["facts"].values()])

    def red(self):
        return s.findings(self.folder)[0]

    # ---------- the library itself

    def test_every_sample_of_the_library_is_right(self):
        self.assertEqual((0, True), (lambda r: (r[0], LINK in r[1]))(quiet(s.test)))

    def test_no_sample_holds_a_tool_that_only_notes_a_value(self):
        for folder, card in s.cards():
            tools = s.load(folder / "contract" / "layer.json").get("native_tools", {})
            self.assertEqual([], [n for n, t in tools.items() if n.startswith("record_") and t is not None and not s.WORDS_FIRST.search(json.dumps(t))], card["id"])

    # ---------- the choice

    def choose(self, industry="restaurant", **functions):
        _, card, fit, differs = s.choose({"industry": industry, "functions": functions})
        return card["id"], round(fit, 2), [d[0] for d in differs]

    def test_the_main_function_decides(self):
        self.assertEqual((LINK, 1.0, []), self.choose(table_booking="link"))
        self.assertEqual((SYSTEM, 1.0, []), self.choose(table_booking="system"))
        self.assertEqual(SYSTEM, self.choose(table_booking="system", food_order="where_to_order", large_party="message")[0])
        self.assertEqual(PHONE, self.choose("ivr-support", routing="table")[0])

    def test_there_is_always_one_base_and_it_says_what_differs(self):
        name, fit, differs = self.choose(table_booking="link", food_order="takes_order")
        self.assertEqual((LINK, ["food_order"]), (name, differs))
        self.assertLess(fit, 1)

    def test_an_unknown_industry_function_or_value_is_refused(self):
        for needs in ({"industry": "bakery", "functions": {"x": "y"}}, {"industry": "restaurant", "functions": {"x": "y"}},
                      {"industry": "restaurant", "functions": {"table_booking": "fax"}}, {"industry": "restaurant", "functions": {}}):
            with self.assertRaises(SystemExit):
                s.choose(needs)

    # ---------- the project

    def test_start_copies_the_base_once_and_names_it_in_the_contract(self):
        self.started()
        self.assertTrue(s.load(self.contract / "layer.json")["_sample"].startswith(LINK + " "))
        self.assertEqual([], s.changed(self.contract))
        with self.assertRaises(SystemExit):
            quiet(s.start, SYSTEM, "x", self.folder)

    def test_the_base_brings_the_sound_of_its_industry(self):
        for name, track in ((SYSTEM, "restaurant"), (PHONE, "call_center")):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                quiet(s.start, name, "x", folder)
                self.assertEqual(s.sound.settings(track)[s.sound.TRACK], s.load(pathlib.Path(folder) / "contract" / "voice.json")[s.sound.TRACK])

    def test_a_connection_comes_with_its_settings_and_starts_on_the_simulator(self):
        self.started(SYSTEM)
        self.edit("settings.json", lambda mine: mine.update(sevenrooms_mode="mine"))
        quiet(s.connect, "sevenrooms", self.folder)
        card, mine = s.load(self.folder / "connection" / "connection.json"), s.load(self.contract / "settings.json")
        self.assertEqual("mine", mine["sevenrooms_mode"])  # what the project has already stays
        self.assertEqual(set(), set(card["settings"]) - set(mine))
        self.assertEqual("simulator", card["settings"][card["mode"]["setting"]])
        self.assertTrue(card["settings"]["sevenrooms_venue_id"])  # an empty one makes the simulator refuse too
        with s.zipfile.ZipFile(str(self.folder / "connection" / "sevenrooms.zip")) as z:
            self.assertTrue(z.namelist() and not any(n.startswith(("/", "project/")) for n in z.namelist()))

    def test_a_connection_gets_the_limit_of_the_contract(self):
        self.started(SYSTEM)
        quiet(s.connect, "sevenrooms", self.folder)
        self.edit("layer.json", lambda layer: layer["nouns"].update(large_party_from="13"))
        got = s.account_settings(self.contract)
        self.assertEqual(("13", "12"), (got["sevenrooms_large_party_from"], got["sevenrooms_sim_max_party"]))
        self.edit("layer.json", lambda layer: layer["nouns"].pop("large_party_from"))
        self.assertTrue(any("sevenrooms_sim_max_party" in r for r in self.red()))

    def test_the_reservation_page_has_a_base_and_a_connection_of_its_own(self):
        self.assertEqual((PAGE, 1.0, []), self.choose(table_booking="page", existing_reservation="link", large_party="transfer", person="transfer"))
        self.assertIn("Do not shorten", quiet(s.start, PAGE, "the page", self.folder)[1])
        quiet(s.connect, "restaurant-booking-ways", self.folder)
        mine = s.load(self.contract / "settings.json")
        self.assertEqual(("google_maps", "simulator"), (mine["project_attributes_setting_booking_path"], mine["google_booking_mode"]))
        self.assertTrue(any("googlemaps_reservation_url" in r for r in self.red()))  # the page of this restaurant is a fact
        # the booking ways read the values of the restaurant from the contract; none of them is written out in the code
        code = "".join(p.read_text(encoding="utf-8") for p in (s.LIBRARY / "connections" / "restaurant-booking-ways").rglob("*.nsl"))
        read = set(re.findall(r'_own\(noun="(\w+)"\)', code))
        self.assertEqual({"manager_from", "manager_to", "table_system"}, read & set(s.load(self.contract / "layer.json")["nouns"]))

    def interview(self):
        """A finished project of the interview: the facts, the questions, and the ZIP that carries them."""
        self.finished(INTERVIEW)
        quiet(s.connect, "interview-plan", self.folder)
        number = iter("123")
        self.edit("project_settings.json", lambda mine: mine.update(json.loads(re.sub(r"<question \d[^<>]*>", lambda _: "What did you learn in year %s?" % next(number), re.sub(
            r"<(?!question)[^<>]{2,80}>", "our team", json.dumps(mine))))))

    def test_the_questions_of_an_interview_travel_in_the_zip(self):
        self.assertEqual((INTERVIEW, 1.0, []), self.choose("interview", plan="fixed", report="account"))
        self.interview()
        packed = self.folder / "connection" / "interview-plan.zip"
        os.utime(str(packed), (1, 1))
        self.assertTrue(any("samples.py connect interview-plan" in r for r in self.red()))  # the ZIP is older than the questions
        quiet(s.connect, "interview-plan", self.folder)
        self.assertEqual([], self.red())
        with s.zipfile.ZipFile(str(packed)) as z:
            self.assertIn("What did you learn in year 2?", z.read("attributes.yaml").decode("utf-8"))
        settings = s.account_settings(self.contract)
        self.assertIn("next_interview_line", json.loads(settings[s.INDUSTRY])["native_tools"])

    def test_an_interview_without_its_connection_or_its_questions_is_red(self):
        self.finished(INTERVIEW)
        self.assertTrue(any("interview-plan" in r for r in self.red()))
        quiet(s.connect, "interview-plan", self.folder)
        self.assertTrue(any("question" in r for r in self.red()))

    def test_only_a_tool_that_waits_on_purpose_may_be_silent(self):
        self.interview()
        quiet(s.connect, "interview-plan", self.folder)
        self.edit("base.json", lambda b: b["changes"].append({"path": "industry.native_tools", "because": "SDU-01", "what": "x"}))
        self.assertEqual([], self.red())
        self.edit("industry.json", lambda c: c["native_tools"]["check_pause"]["commit"].update(silent=True))  # no reason
        self.assertTrue(any("check_pause" in r for r in self.red()))

    def test_a_connection_needs_the_base_it_was_made_for(self):
        self.started(LINK)
        with self.assertRaises(SystemExit):
            quiet(s.connect, "sevenrooms", self.folder)

    def test_an_untouched_base_cannot_be_installed(self):
        self.started()
        red = "\n".join(self.red())
        for part in ("fact not filled in", "still names the fictional business", "still has <"):
            self.assertIn(part, red)

    def test_a_finished_project_is_green(self):
        for name in (LINK, SYSTEM, PHONE):
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                self.folder, self.contract = pathlib.Path(folder), pathlib.Path(folder) / "contract"
                self.finished(name)
                left = [r for r in self.red() if not r.endswith("no dialog or requirement asks for it")]
                self.assertEqual([], left)

    def test_a_change_needs_its_dialog(self):
        self.finished()
        before = len(self.red())
        self.edit("layer.json", lambda d: d["native_tools"]["send_link"]["schema"].update(extra="x"))
        self.assertEqual(before + 1, len(self.red()))
        line = {"path": "native_tools.send_link", "because": "it is better", "what": "x"}
        self.edit("base.json", lambda b: b["changes"].append(line))
        self.assertIn("names no dialog", "\n".join(self.red()))
        self.edit("base.json", lambda b: b["changes"][-1].update(because="SDU-04"))
        self.assertEqual(before, len(self.red()))

    def test_words_before_every_tool(self):
        layer = {"native_tools": {"book": {"schema": {"description": "FIRST say its phrase, THEN call it."}}}}
        self.assertEqual([], s.wordless(layer))
        for tool in ({"book": {"schema": {"description": "Books the table."}}}, {"note_day": {"schema": {"description": "Notes the day."}}},
                     {"book": {"schema": {"description": "FIRST say its phrase, THEN call it. Call it silently for a child."}}}):
            self.assertEqual(1, len(s.wordless({"native_tools": tool})), tool)
        self.assertEqual([], s.wordless({"native_tools": {"book": {"schema": {"description": "FIRST say its phrase, THEN call it. Never call it silently."}}}}))
        self.assertEqual(1, len(s.wordless({"scenarios": {"main": {"phases": [{"step": "Note the day without a word."}]}}})))

    def test_a_dialog_with_a_silent_tool(self):
        rows = [["SDU-01 · HOURS"], ["SDU-01.1", "", "", "User", "Until when?"], ["SDU-01.2", "", "", "Tool call", "lookup()"]]
        self.assertEqual(1, len(s.sheet_calls(rows)))
        self.assertEqual([], s.sheet_calls(rows[:2] + [["SDU-01.2", "", "", "Agent", "Let me look."]] + rows[2:]))

    def test_a_newer_sample_is_only_offered(self):
        self.started()
        self.assertIn("up to date", quiet(s.update, self.folder)[1])
        self.edit("base.json", lambda b: b.update(version="0.1.0"))
        self.assertIn("LOOK the base", quiet(s.update, self.folder)[1])

    # ---------- a routing table

    def test_the_table_is_read_like_the_platform_reads_it(self):
        table = {"intents": [{"id": "billing"}, {"id": "hours", "policy": "resolve_only"}], "slots": [{"id": "kind", "values": {"new": "", "old": ""}}],
                 "destinations": [{"id": "a"}, {"id": "b"}], "hold_lines": ["One moment."],
                 "rules": [{"when": {"intent": "billing", "kind": "new"}, "to": "a"}, {"when": {"intent": "*"}, "to": "b"}]}
        self.assertEqual([], s.table_errors(table))
        self.assertEqual(("ask", "intent"), s.route(table, {}))
        self.assertEqual(("ask", "kind"), s.route(table, {"intent": "billing"}))
        self.assertEqual(("to", "a"), s.route(table, {"intent": "billing", "kind": "new"}))
        self.assertEqual(("to", "b"), s.route(table, {"intent": "billing", "kind": "old"}))
        self.assertEqual(("resolve", "hours"), s.route(table, {"intent": "hours"}))
        bad = copy.deepcopy(table)
        bad["rules"] = [{"when": {"intent": "billing", "kind": "blue"}, "to": "c"}]
        del bad["hold_lines"]
        self.assertEqual(6, len(s.table_errors(bad)))  # no such place, no such value, no catch-all, two places nobody reaches, no words

    def test_the_account_gets_the_settings_and_the_table_as_one_string(self):
        self.started(PHONE)
        settings = s.account_settings(self.contract)
        self.assertIn("rules", json.loads(settings[s.ROUTING]))
        self.assertFalse([k for k in settings if k.startswith("_")])


if __name__ == "__main__":
    unittest.main()

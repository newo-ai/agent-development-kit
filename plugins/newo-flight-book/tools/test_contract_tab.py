"""python3 -m unittest test_contract_tab   (in the folder tools)"""
import contextlib
import io
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import contract_tab as ct

CONTRACT = {
    "version": "7", "initial_scenario": "booking", "default_layout": "standard",
    "scenarios": {
        "_note": {"title": "not a scenario"},
        "booking": {"title": "Book a table", "applies_when": "the caller wants a table", "exit_gate": "booked", "collects": ["guest_name"],
                    "phases": [{"step": "1", "say": "For how many?"}]},
        "faq": {"title": "Questions", "requires_customer_flag": "project_attributes_setting_faq"}},
    "fields": {
        "guest_name": {"type": "string", "requirement": "required", "ask": ["Your name?"], "description": "=who books"},
        "party_size": {"type": "integer", "requirement": "desired", "default": 2},
        "booking_id": {"type": "string", "requirement": "required"}},
    "gates": {
        "ready": {"reqs": ["has_name", "!cancelled", "party_size"]},
        "has_name": {"reqs": ["guest_name", "ready"]},  # points back: the walk must end
        "booked": {"reqs": ["booking_id"]}, "lost": {}},
    "platform_tools": {"create_booking": {"title": "Creates the booking", "entry_gate": "ready", "consumes_required": ["guest_name"],
                                          "produces": ["booking_id"], "commit": {"phrases": {"en": "I book it now"}}}},
    "native_tools": {"book": {"target": "create_booking", "fields": ["party_size"],
                              "schema": {"description": "Book", "parameters": {"properties": {"size": {}, "note": {}}, "required": ["size"]}}}},
    "voice_tools": {"booking": ["book"], "always": []},
    "blocks": {"rules": {"text": "Be kind."}, "hours": {"attr": "project_attributes_business_hours", "max_chars": 900}},
    "layouts": {"standard": {"blocks": ["rules", "hours"], "max_chars": 9000}, "spare": {"blocks": []}},
}


def saved(value, folder, name="file.json"):
    path = pathlib.Path(folder) / name
    path.write_text(json.dumps(value), encoding="utf-8")
    return str(path)


def run(contract, *options, texts=None, report=None, connectors=None):
    """(answer or the message it stopped with)"""
    with tempfile.TemporaryDirectory() as folder:
        argv = ["contract_tab.py", saved(contract, folder), "--business", "Olive Bistro", "--sheet-id", "2005", "--date", "2026-12-24", *options]
        for name, value in (("--texts", texts), ("--report", report), ("--connectors", connectors)):
            if value is not None:
                argv += [name, saved(value, folder, name[2:] + ".json")]
        out = io.StringIO()
        with mock.patch("sys.argv", argv), contextlib.redirect_stdout(out):
            try:
                ct.main()
            except SystemExit as stop:
                return stop.code
    return json.loads(out.getvalue())


def rows_of(answer):
    return [row for part in answer["parts"] for row in part["values"]]


class Load(unittest.TestCase):
    def test_reads_the_value_in_every_form_it_is_saved_in(self):
        value = json.dumps(CONTRACT)
        attribute = {"idn": "project_attributes_private_dynamic_cv2_contract", "value": value}
        with tempfile.TemporaryDirectory() as folder:
            for form in (CONTRACT, value, attribute, {"data": attribute}, [{"type": "text", "text": json.dumps(attribute)}]):
                with self.subTest(form=str(form)[:30]):
                    self.assertEqual(ct.load(saved(form, folder)), CONTRACT)

    def test_an_answer_of_get_agent_contract_is_read(self):
        with tempfile.TemporaryDirectory() as folder:
            answer = {"part": "contract", "body": json.dumps(CONTRACT), "offset": 0, "total_chars": 9, "next_offset": None, "organization_id": "o"}
            self.assertEqual(ct.load(saved(answer, folder)), CONTRACT)
            with self.assertRaises(SystemExit):
                ct.load(saved(dict(answer, next_offset=5), folder))

    def test_a_hidden_value_is_refused_with_the_way_out(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(SystemExit) as stop:
            ct.load(saved({"idn": "x", "value": "***"}, folder))
        self.assertIn("get_agent_contract", str(stop.exception))


class Cell(unittest.TestCase):
    def test_a_text_that_starts_like_a_formula_stays_a_text(self):
        for text in ("=IMPORTXML(1)", "+1 650 555 0100", "-5 minutes", "@home"):
            self.assertEqual(ct.cell(text), "'" + text)
        self.assertEqual([ct.cell("-"), ct.cell("  "), ct.cell("plain")], ["-", "-", "plain"])

    def test_a_text_too_long_for_a_cell_stops_the_tool(self):
        with self.assertRaises(SystemExit):
            ct.cell("x" * (ct.LIMIT + 1))


class Tab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answer = run(CONTRACT, texts={"booking": {"title": "Booking", "body": "Ask for the name."}},
                         report={"ran": "2026-12-23T10:15:00Z", "industry": "restaurant"})
        cls.rows = rows_of(cls.answer)
        cls.by_id = {row[0]: row for row in cls.rows}
        cls.named = {row[1]: row for row in cls.rows if re.match(r"[A-Z]{2}-\d", row[0])}

    def test_every_section_is_there_in_order(self):
        self.assertEqual([r[0][0] for r in self.rows if re.match(r"\d · ", r[0])], list("012345678"))

    def test_line_2_names_the_install_that_book_check_looks_for(self):
        self.assertIn("2026-12-23 10:15 UTC (industry pack restaurant)", self.rows[1][0])

    def test_the_scenario_text_comes_from_the_texts_else_from_the_phases(self):
        self.assertEqual(self.by_id["SC-01"][3], "Booking\nAsk for the name.")
        self.assertIn("For how many?", rows_of(run(CONTRACT))[[r[0] for r in rows_of(run(CONTRACT))].index("SC-01")][3])
        self.assertEqual(self.by_id["SC-02"][3], "No text in the contract")

    def test_a_scenario_gets_the_fields_of_its_tools_and_through_its_gates(self):
        self.assertEqual(set(self.by_id["SC-01"][4].split(", ")), {"guest_name", "party_size", "booking_id"})
        self.assertEqual(self.by_id["SC-01"][5], "book, create_booking")
        self.assertEqual(self.by_id["SC-02"][4], "-")

    def test_notes_in_the_contract_are_not_items(self):
        self.assertNotIn("SC-03", self.by_id)

    def test_tools(self):
        self.assertIn('Commit phrase: "I book it now"', self.named["create_booking"][2])
        self.assertIn("Runs when: ready\nOpens: booked", self.named["create_booking"][5])
        self.assertEqual(self.named["book"][3], "size*, note\n* = required")
        self.assertIn("Calls: create_booking", self.named["book"][5])

    def test_gates(self):
        self.assertEqual(self.named["ready"][3], "all of: has_name, not cancelled, party_size")
        self.assertEqual(self.named["booked"][2], "scenario gate")
        self.assertEqual(self.named["lost"][2:4], ["nothing uses it", "always open"])

    def test_settings_are_listed_by_name_with_their_reader(self):
        self.assertEqual(self.named["project_attributes_setting_faq"][5], "faq")
        self.assertEqual(self.named["project_attributes_business_hours"][5], "block hours")

    def test_the_web_chat_stands_with_its_colour_and_no_other_setting(self):
        chat = {"chat": {"color": "#A01020", "client_website_url": "https://bistro.example", "client_secret": "k-3"}}
        answer = run(CONTRACT, connectors={"voice": {}, "all": [], "chat": chat})
        named = {row[1]: row for row in rows_of(answer) if re.match(r"AT-\d", row[0])}
        self.assertEqual(named["chat: color"][3], "#A01020")
        self.assertEqual(named["chat: client_website_url"][3], "https://bistro.example")
        self.assertEqual(named["chat: agent_name"][3], "EMPTY")
        self.assertNotIn("k-3", json.dumps(answer))
        self.assertFalse(any(name.startswith("chat: ") for name in self.named))

    def test_a_field_text_is_no_formula(self):
        self.assertEqual(self.named["guest_name"][2], "'=who books")

    def test_the_summary_counts_with_formulas(self):
        self.assertIn(["Fields", '=COUNTIF(A:A,"FD-*")', "Required: 2 · Desired: 1"] + [""] * 5, self.rows)

    def test_the_self_check_stays_open_for_the_assistant(self):
        for i in (1, 2, 3):
            self.assertRegex(self.by_id["CK-%d" % i][2], r"^<.*>$")


class Write(unittest.TestCase):
    def test_the_parts_follow_each_other_and_are_eight_columns_wide(self):
        big = json.loads(json.dumps(CONTRACT))
        for i in range(30):
            big["scenarios"]["s%d" % i] = {"title": "S", "phases": [{"text": "word " * 500}]}
        answer, following = run(big), 1
        self.assertGreater(len(answer["parts"]), 3)
        for part in answer["parts"]:
            first, last = map(int, re.fullmatch(r"Contract Design!A(\d+):H(\d+)", part["range"]).groups())
            self.assertEqual((first, last - first + 1), (following, len(part["values"])))
            self.assertLessEqual(sum(len(c) for row in part["values"] for c in row), ct.PART)
            following = last + 1
        self.assertEqual(following - 1, answer["rows"])
        self.assertEqual({len(row) for row in rows_of(answer)}, {8})

    def test_a_tab_that_is_too_short_gets_its_rows_first(self):
        answer = run(CONTRACT, "--row-count", "20")
        self.assertEqual(answer["requests"][0]["appendDimension"]["length"], answer["rows"] - 20)
        self.assertNotIn("appendDimension", json.dumps(run(CONTRACT)["requests"]))

    def test_every_section_title_gets_its_size(self):
        answer = run(CONTRACT)
        rows = rows_of(answer)
        titles = [r["repeatCell"]["range"]["startRowIndex"] for r in answer["requests"][1:]]
        self.assertEqual([rows[i][0][:4] for i in titles], ["%d · " % i for i in range(9)])

    def test_a_file_without_scenarios_is_refused(self):
        self.assertIn("not the installed contract", run({"fields": {}}))
        self.assertIn("not the installed contract", run([]))

    def test_a_contract_with_scenarios_only_is_written(self):
        self.assertIn("LY-", json.dumps(run(CONTRACT)))
        self.assertIn("This contract declares no blocks", json.dumps(run({"scenarios": {"a": {"title": "A"}}})))


if __name__ == "__main__":
    unittest.main()

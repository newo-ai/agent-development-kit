#!/usr/bin/env python3
"""Write the Contract Design tab of a Flight Book from the contract installed on the agent.

Read three attributes of the agent (get_agent_contract of Knowledge Studio: part contract, scenario_texts, install_report) and save each answer to a file:
  project_attributes_private_dynamic_cv2_contract         the contract
  project_attributes_private_dynamic_cv2_scenario_texts   the full text of each scenario
  project_attributes_private_dynamic_cv2_install_report   when it was installed

  python3 contract_tab.py contract.json --texts texts.json --report report.json --connectors connectors.json --settings settings.json --business "Name" --sheet-id 2005 > tab.json

--connectors, --settings: the files of health_check.py. Section 5 then shows with their values: the voice model and its temperature, top-p and hearing
settings (VOICE_SETTINGS; phone and web side by side), the languages, timeouts and switches (ACCOUNT), the web chat: the colour, the website, the name. Write the source of the colour
(the page, the brand guide) into the Notes; the tool keeps it.

--sheet-id: the sheetId of the Contract Design tab (get_spreadsheet, sheets.properties). Give tab.json to
  python3 sheet_sync.py whole read.json tab.json
as it is: it writes the whole tab in one batch, clears the old rows and keeps what people wrote into the Notes.
Its first lines show the read. tab.json holds "parts" (values, "'" in front of a text that looks like a formula)
and "requests" (font sizes, more rows). The colours come from the tab's own conditional formatting rules. It fills sections 0 to 7 from the contract. Section 8, the self-check, is your own reading: the
script writes its three rows with <...> in them, and book_check.py fails until you replace those.
Of every other setting only the name is copied, not the value: it may hold a secret.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import re
import sys

from contract_forge import values

# The settings of the voice connectors that belong to the contract: {name: (what it holds, the value of the template)}. MODE: genai, grok, openai
VOICE_SETTINGS = {
    "v2v_mode": ("The family of the voice model", "genai"), "MODE_v2v_model": ("The voice model", ""), "MODE_v2v_voice": ("The voice", ""),
    "MODE_v2v_temperature": ("Temperature: how freely the model chooses its words", {"genai": "0.9", "openai": "0.8"}),
    "MODE_v2v_top_p": ("Top-p: how many of the likely words it chooses from", {"genai": "0.9"}),
    "MODE_v2v_speed": ("Speed of the speech", {"openai": "1.15"}), "MODE_v2v_reasoning_effort": ("How long the model thinks", {"grok": "high"}),
    "MODE_v2v_speech_language_code": ("The language it speaks; empty = the model decides", ""),
    "MODE_v2v_input_transcription_language_codes": ("The languages it hears", ""),
    "MODE_v2v_speech_activity_start_sensitivity": ("How easily a sound counts as the caller's voice", {"genai": "low"}),
    "MODE_v2v_speech_activity_stop_sensitivity": ("How fast a pause counts as the end of the turn", {"genai": "high"}),
    "MODE_v2v_turn_coverage": ("What of the sound belongs to a turn", {"genai": "only_activity"}),
    "MODE_v2v_proactive_audio": ("May the model leave a sound without an answer", {"genai": "False"}),
    "MODE_v2v_affective_dialog": ("Does it follow the caller's mood", {"genai": "True"}),
    "MODE_v2v_tokens_sliding_window": ("How much of the call it remembers, in tokens", {"genai": "65536"}),
    "v2v_mode_user_stt": ("A separate transcript of the caller", "None"),
    "voice_filter_krisp_noise_suppression_level": ("Noise suppression, 0 to 100", "100"),
    "background_sound_enabled": ("A quiet sound behind the voice", "True"),
    "background_sound_track": ("Which sound: that of the industry (sound.py)", "restaurant, reception or call_center"),
    "background_sound_volume": ("How loud the sound is", "low"),
    "followup_enabled": ("The connector itself speaks into a silence", "False")}
ACCOUNT = {  # settings without a secret in them, shown with their value
    "project_representative_agent_primary_language": "The main language", "project_representative_agent_secondary_languages": "Further languages",
    "project_attributes_setting_test_mode": "Test mode: texts, e-mails and transfers are only simulated",
    "project_attributes_setting_transfer_call_enabled": "Transfer to a person",
    "project_attributes_setting_voice_session_close_after_call_s": "Seconds until a finished call is closed",
    "project_attributes_setting_voice_session_close_after_goodbye_s": "Seconds until a call is closed after the goodbye",
    "project_attributes_setting_conversation_session_timeout_unfinished_chat": "Seconds until a silent chat is closed",
    "project_attributes_setting_session_ended_full_processing_enabled": "Analysis after each conversation: summary, category, reports",
    "project_attributes_setting_contract_queue_per_caller_enabled": "Callers do not wait for each other"}

PART = 20000  # characters in one write
LIMIT = 49000  # a Google Sheets cell takes 50,000 characters
OWN_NOTES = re.compile(r"-?|Part of: .*|No scenario of this agent uses it")  # in a Notes column: every other line is a person's


def load(path):
    """The attribute's value, whether the file holds the value, the attribute or an API answer."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    for _ in range(8):
        if isinstance(data, str) and data.strip() == "***":
            sys.exit("%s holds ***: this value is hidden. Read it with get_agent_contract of Knowledge Studio (part contract, scenario_texts or install_report)." % path)
        if isinstance(data, str):
            data = json.loads(data)
        elif isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict) and data[0].get("type") == "text":
            data = data[0].get("text", "")  # an answer of a connector, as the app saves it
        elif isinstance(data, dict) and "part" in data and "body" in data:  # get_agent_contract of Knowledge Studio
            if data.get("next_offset") or data.get("offset"):
                sys.exit("%s holds only a part of the answer. Read it again with max_chars 200000." % path)
            data = data["body"]
        elif isinstance(data, dict) and "value" in data and "idn" in data:
            data = data["value"]
        elif isinstance(data, dict) and len(data) <= 4 and any(k in data for k in ("data", "result", "body", "response")):
            data = next(data[k] for k in ("data", "result", "body", "response") if k in data)
        else:
            return data
    return data


def cell(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    text = text.strip() or "-"
    if len(text) > LIMIT:
        sys.exit("A text of %d characters does not fit one cell: split it over two rows by hand." % len(text))
    return "'" + text if text[0] in "=+-@" and len(text) > 1 else text


def names(items):
    return ", ".join(dict.fromkeys(str(i) for i in items if i)) or "-"


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def objects(contract, key):
    return {k: v for k, v in (contract.get(key) or {}).items() if isinstance(v, dict) and not k.startswith("_")}


def scenario_text(name, scenario, texts):
    text = texts.get(name) if isinstance(texts, dict) else None
    if isinstance(text, dict):
        text = "\n".join(str(text[k]) for k in ("title", "body", "text") if text.get(k))
    if text:
        return text
    parts = []
    for phase in scenario.get("phases") or []:
        parts += [str(phase[k]) for k in ("step", "text", "say") if isinstance(phase, dict) and phase.get(k)]
    return "\n\n".join(parts) or "No text in the contract"


def build(contract, texts, report, business, today, chat=None, voice=None, settings=None):
    scenarios, fields, gates = (objects(contract, k) for k in ("scenarios", "fields", "gates"))
    platform = objects(contract, "platform_tools") or objects(contract, "tools")
    native, blocks, layouts = (objects(contract, k) for k in ("native_tools", "blocks", "layouts"))
    voice = contract.get("voice_tools") or {}
    by_scenario = contract.get("scenario_layouts") or {}
    texts = texts or {}

    def reqs(gate):
        return [r.lstrip("!") for r in as_list((gates.get(gate) or {}).get("reqs")) if isinstance(r, str)]

    def closure(gate, seen=()):
        """Every field a gate needs, through the gates it is made of."""
        out = []
        for item in reqs(gate):
            if item in gates:
                out += closure(item, seen + (gate,)) if item not in seen else []
            else:
                out.append(item)
        return out

    def native_fields(tool):
        found = []
        def walk(x):
            for v in x.values() if isinstance(x, dict) else x if isinstance(x, list) else [x]:
                if isinstance(v, (dict, list)):
                    walk(v)
                elif v in fields:
                    found.append(v)
        for key in ("fields", "field", "fields_by_intent", "intents", "implies"):
            value = tool.get(key)
            if isinstance(value, dict) and key in ("intents", "implies"):
                found.extend(k for inner in value.values() if isinstance(inner, dict) for k in inner if k in fields)
            walk([value] if isinstance(value, str) else value or [])
        return found

    def scenarios_of(tool):
        if tool in as_list(voice.get("always")):
            return list(scenarios)
        return [s for s in scenarios if tool in as_list(voice.get(s))]

    target_of = {t: d.get("target") for t, d in native.items()}

    def tools_of(scenario):
        tools = as_list(voice.get(scenario)) + as_list(voice.get("always"))
        return tools + [target_of[t] for t in tools if target_of.get(t)]

    def gates_of(scenario):
        data = scenarios[scenario]
        out = [data.get("entry_gate"), data.get("exit_gate")]
        out += [g for g in as_list(data.get("auto_start")) if g in gates]
        out += [g.get("gate") for g in as_list(data.get("guards")) if isinstance(g, dict)]
        return out + [platform[t].get("entry_gate") for t in tools_of(scenario) if t in platform]

    def fields_of(scenario):
        data = scenarios[scenario]
        out = [f for f in as_list(data.get("collects")) if f in fields]
        for tool in tools_of(scenario):
            out += native_fields(native.get(tool, {}))
            out += as_list(platform.get(tool, {}).get("consumes_required")) + as_list(platform.get(tool, {}).get("consumes_optional"))
        for gate in gates_of(scenario):
            out += closure(gate) if gate else []
        return [f for f in dict.fromkeys(out) if f in fields]

    ids = {}
    for prefix, group in (("SC", scenarios), ("TL", list(platform) + list(native)), ("FD", fields), ("GT", gates),
                          ("BL", blocks), ("LY", layouts)):
        ids.update({(prefix, n): "%s-%02d" % (prefix, i) for i, n in enumerate(group, 1)})

    rows, section_rows = [], []

    def section(title, header, body):
        rows.append([])
        rows.append([title])
        section_rows.append(len(rows))
        rows.append(header)
        rows.extend(body)

    installed = str(report.get("ran") or "")[:16].replace("T", " ") if report else ""
    source = "industry pack %s" % report.get("industry") if report and report.get("industry") else "contract version %s" % contract.get("version", "?")
    rows.append(["Contract Design · %s" % business])
    rows.append(["Read back on %s from the contract installed on the agent at %s UTC (%s). Written by contract_tab.py; "
                 "the texts the model reads per layout are in the Scenario Blocks tab."
                 % (today, installed or "<time of the install report>", source)])

    required = sum(1 for f in fields.values() if f.get("requirement") in ("required", "hard"))
    count = '=COUNTIF(A:A,"%s-*")'
    rows += [["0 · Summary"], ["Section", "Count", "Notes"],
             ["Scenarios", count % "SC", "Starts with %s" % contract.get("initial_scenario", "-")], ["Tools", count % "TL", "Platform: %d · native: %d" % (len(platform), len(native))],
             ["Fields", count % "FD", "Required: %d · Desired: %d" % (required, len(fields) - required)], ["Gates", count % "GT"],
             ["Attributes", count % "AT"], ["Context blocks", count % "BL"], ["Layouts", count % "LY"]]
    section_rows.append(3)

    body = []
    for name, data in scenarios.items():
        enters = [str(x) for x in as_list(data.get("applies_when"))]
        for key, label in (("auto_start", "Starts by itself on: "), ("entry_gate", "Entry gate: "), ("exit_gate", "Ends when: "),
                           ("requires_customer_flag", "Needs the setting: ")):
            if data.get(key):
                enters.append(label + names(as_list(data[key])))
        body.append([ids["SC", name], cell("%s (%s)" % (data.get("title", name), name)), cell("\n".join(enters)),
                     cell(scenario_text(name, data, texts)), names(fields_of(name)), names(tools_of(name)),
                     names(gates_of(name)), cell(str(by_scenario.get(name) or contract.get("default_layout") or "standard"))])
    section("1 · Scenarios", ["ID", "Scenario", "Enters when (and leaves to)", "Full text (never cut)", "Fields", "Tools", "Gates", "Layout"], body)

    body = []
    def commit(tool):
        phrases = (tool.get("commit") or {}).get("phrases") if isinstance(tool.get("commit"), dict) else None
        values = phrases.values() if isinstance(phrases, dict) else as_list(phrases)
        return "\nCommit phrase: " + " / ".join('"%s"' % p for p in values) if phrases else ""
    for name, data in platform.items():
        gate = data.get("entry_gate")
        cues = [g for g, d in gates.items() if name in as_list(d.get("cue_tools"))]
        opens = [g for g in gates if set(as_list(data.get("produces"))) & set(reqs(g))]
        used = [s for s in scenarios if name in tools_of(s)]
        body.append([ids["TL", name], name, cell(str(data.get("title", "-")) + commit(data) + ("\nOff on this agent" if data.get("enabled") is False else "")),
                     cell(names(as_list(data.get("consumes_required"))) + ("\nOptional: " + names(as_list(data["consumes_optional"])) if data.get("consumes_optional") else "")),
                     names(as_list(data.get("produces"))), cell("Runs when: %s\nOpens: %s" % (names([gate] + cues), names(opens))),
                     names(used) if used else "any (started by the platform)", "platform"])
    for name, data in native.items():
        schema = data.get("schema") if isinstance(data.get("schema"), dict) else data.get("default_schema") or {}
        params = schema.get("parameters") if isinstance(schema.get("parameters"), dict) else {}
        must = as_list(params.get("required"))
        inputs = [p + ("*" if p in must else "") for p in (params.get("properties") or {})]
        target = data.get("target")
        gate = (platform.get(target) or {}).get("entry_gate")
        body.append([ids["TL", name], name, cell(str(schema.get("description") or "Defined by the core") + commit(data)),
                     names(inputs) + ("\n* = required" if must else ""), names(native_fields(data)),
                     cell("Runs when: %s" % (gate or "-") + ("\nCalls: %s" % target if target else "")), names(scenarios_of(name)), "native"])
    section("2 · Tools", ["ID", "Tool", "What it does (commit phrases)", "Input fields", "Output fields", "Gates (required to run / opened by it)", "Scenarios", "Kind (native, platform, back end)"], body)

    body = []
    for name, data in fields.items():
        kind = [str(data.get("type", "-")), "%s, kept for the %s" % (data.get("kind", "-"), data.get("scope", "-"))]
        if data.get("default") not in (None, ""):
            kind.append("Default: %s" % data["default"])
        if data.get("ask"):
            kind.append("Asked: " + " / ".join(str(a) for a in as_list(data["ask"])))
        takes = [t for t, d in platform.items() if name in as_list(d.get("consumes_required")) + as_list(d.get("consumes_optional"))]
        makes = [t for t, d in platform.items() if name in as_list(d.get("produces"))] + [t for t, d in native.items() if name in native_fields(d)]
        body.append([ids["FD", name], name, cell(str(data.get("description", "-"))), cell("\n".join(kind)), str(data.get("requirement", "-")),
                     names(s for s in scenarios if name in fields_of(s)), names(takes), names(makes)])
    section("3 · Fields", ["ID", "Field", "Description", "Type, format, values (enum)", "Required / desired", "Scenarios", "Tools that take it", "Tools that produce it"], body)

    body = []
    for name, data in gates.items():
        entry = [t for t, d in platform.items() if d.get("entry_gate") == name]
        cues = as_list(data.get("cue_tools"))
        exits = [s for s, d in scenarios.items() if name == d.get("exit_gate")]
        starts = [s for s, d in scenarios.items() if name == d.get("entry_gate") or name in as_list(d.get("auto_start"))]
        parts = [g for g in gates if name in reqs(g)]
        kinds = ["scenario gate"] * bool(exits or starts) + ["tool input gate"] * bool(entry or cues)
        holds = ["%s waits for it" % names(entry)] * bool(entry) + ["%s starts by it" % names(cues)] * bool(cues)
        holds += ["%s stays open until it opens" % names(exits)] * bool(exits) + ["%s starts by it" % names(starts)] * bool(starts)
        conditions = [("not " if str(r).startswith("!") else "") + str(r).lstrip("!") for r in as_list(data.get("reqs"))]
        when = ("any of: " if data.get("open_when") == "any" else "all of: ") if len(conditions) > 1 else ""
        body.append([ids["GT", name], name, " · ".join(kinds) or ("part of another gate" if parts else "nothing uses it"),
                     cell(when + ", ".join(conditions) if conditions else "always open"), "\n".join(holds) or "-", names(exits + starts),
                     names(entry + cues), "Part of: " + names(parts) if parts else "-"])
    section("4 · Gates", ["ID", "Gate", "Kind (scenario gate, tool input gate, tool output gate)", "Opens when", "Holds back", "Scenarios", "Tools", "Notes"], body)

    private = "project_attributes_private_dynamic_cv2_"
    known = [(private + "contract", "The installed contract", "the install", "every section of this tab"),
             (private + "scenario_texts", "The full text of each scenario", "the install", "section 1"),
             (private + "install_report", "When and how it was installed", "the install", "line 2 of this tab"),
             ("project_attributes_setting_cv2_contract_org_layer", "The account's own layer of the contract", "this project", "the install")]
    readers = {}
    for group, items in (("", scenarios), ("", platform), ("", native), ("block ", blocks), ("", {"prompt": contract.get("prompt_lean") or {}, "tools_when": contract.get("tools_when") or {}})):
        for name, data in items.items():
            clean = json.dumps({k: v for k, v in data.items() if not str(k).startswith("_")} if isinstance(data, dict) else data)
            for idn in re.findall(r"\bproject_[a-z0-9_]+\b", clean):
                readers.setdefault(idn, []).append(group + name)
    body = [[name, what, "read back from the agent", by, reader, "-"] for name, what, by, reader in known]
    done = {k[0] for k in known}
    body += [[idn, "A setting the contract reads", "a setting of the account", "the setup of the agent", names(who), "-"]
             for idn, who in sorted(readers.items()) if idn not in done]
    body += [["%s: %s" % (connector, key), what, str(got.get(key) or "").strip() or "EMPTY", "this project", "the chat on the website", "-"]
             for connector, got in sorted((chat or {}).items()) if isinstance(got, dict)
             for key, what in (("color", "Chat widget: the brand colour of the business"), ("client_website_url", "Chat widget: the website it stands on"),
                               ("agent_name", "Chat widget: the name at its top"))]
    body += voice_rows(voice or {}) + [[idn, what, str(settings[idn]).strip() or "EMPTY", "this project", "the platform", "-"] for idn, what in ACCOUNT.items() if idn in (settings or {})]
    body = [["AT-%02d" % i] + row for i, row in enumerate(body, 1)]
    section("5 · Attributes", ["ID", "Attribute", "What it holds", "Value or where it is set", "Written by", "Read by", "Notes"], body)

    used_layouts = {n: as_list(d.get("blocks")) for n, d in layouts.items()}
    body = [[ids["BL", n], n, cell(str(d.get("title") or n.replace("_", " "))),
             "text in the contract" if d.get("text") else "attribute %s" % d["attr"] if d.get("attr") else "built by the platform (%s)" % d.get("module", "-"),
             str(len(d["text"])) if d.get("text") else "up to %s" % d["max_chars"] if d.get("max_chars") else "-",
             names(l for l, b in used_layouts.items() if n in b)] for n, d in blocks.items()]
    section("6 · Context blocks", ["ID", "Block", "What it holds", "Source in the contract", "Chars", "Layouts"], body or [["-", "none", "This contract declares no blocks: the platform's standard prompt is used", "-", "-", "-"]])

    default = contract.get("default_layout") or "standard"
    body = [[ids["LY", n], n, names(s for s in scenarios if (by_scenario.get(s) or default) == n), names(b),
             "up to %s" % layouts[n].get("max_chars", "-"), "-" if any((by_scenario.get(s) or default) == n for s in scenarios) else "No scenario of this agent uses it"] for n, b in used_layouts.items()]
    section("7 · Layouts", ["ID", "Layout", "Scenarios", "Blocks in order", "Chars in all", "Notes"], body or [["-", "none", "all", "the platform's standard prompt", "-", "-"]])

    section("8 · Self-check (§5A.3c, before every deploy)", ["ID", "Angle", "Answer", "Findings", "Date"],
            [["CK-%d" % i, angle, "<your answer, one short paragraph>", "<findings, or none>", today]
             for i, angle in enumerate(("Required fields", "Desired fields", "Rigidity"), 1)])
    return rows, section_rows


def voice_rows(voice):
    """The settings of the voice model, one row each: the phone, and the web calls when they differ."""
    phone, web = (voice.get("newo_voice_connector" + end) or {} for end in ("", "_web"))
    plain = lambda value: re.sub(r"\.0$", "", str(value).strip())
    modes, out = [str(c.get("v2v_mode") or "").strip() for c in (phone, web)], []
    for name, (what, standard) in VOICE_SETTINGS.items():
        for mode in dict.fromkeys(modes) if "MODE" in name else modes[:1]:
            idn = name.replace("MODE", mode)
            there = [(where, plain(c[idn]) or "EMPTY") for where, c in (("phone", phone), ("web", web)) if idn in c]
            if not there:
                continue
            usual = standard.get(mode, "") if isinstance(standard, dict) else standard
            same = len({value for _, value in there}) == 1
            out.append(["voice: " + idn, what + (" (template: %s)" % usual if usual else ""),
                        there[0][1] if same and len(there) == 2 else " · ".join("%s: %s" % pair for pair in there) + ("" if same else " · DIFFERENT"),
                        "this project", "the voice model of phone and web calls", "-"])
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows writes a file with ">" in another encoding
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("contract")
    parser.add_argument("--texts")
    parser.add_argument("--report")
    parser.add_argument("--connectors")
    parser.add_argument("--settings")
    parser.add_argument("--business", required=True)
    parser.add_argument("--sheet-id", type=int, required=True)
    parser.add_argument("--row-count", type=int, default=300, help="rows the tab has now (gridProperties.rowCount)")
    parser.add_argument("--date", default=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"))
    args = parser.parse_args()
    contract = load(args.contract)
    if not isinstance(contract, dict) or not contract.get("scenarios"):
        sys.exit("No scenarios in this file: it is not the installed contract. Read the attribute again.")
    connectors = (load(args.connectors) or {}) if args.connectors else {}
    rows, sections = build(contract, load(args.texts) if args.texts else {}, load(args.report) if args.report else {}, args.business, args.date,
                           connectors.get("chat"), connectors.get("voice"), values(load(args.settings)) if args.settings else {})
    rows = [row + [""] * (8 - len(row)) for row in rows]
    parts, size = [], PART
    for number, row in enumerate(rows, 1):
        length = sum(map(len, row))
        if size + length > PART:
            parts.append([number, []])
            size = 0
        parts[-1][1].append(row)
        size += length
    def size_of(first, last, columns, points):
        return {"repeatCell": {"range": {"sheetId": args.sheet_id, "startRowIndex": first - 1, "endRowIndex": last, "startColumnIndex": 0, "endColumnIndex": columns},
                               "cell": {"userEnteredFormat": {"textFormat": {"fontSize": points}}}, "fields": "userEnteredFormat.textFormat.fontSize"}}
    requests = [size_of(3, max(len(rows), args.row_count), 8, 9)] + [size_of(row, row, 1, 12) for row in sections]
    if len(rows) > args.row_count:
        requests.insert(0, {"appendDimension": {"sheetId": args.sheet_id, "dimension": "ROWS", "length": len(rows) - args.row_count}})
    print(json.dumps({"rows": len(rows), "requests": requests, "parts": [
        {"range": "Contract Design!A%d:H%d" % (first, first + len(values) - 1), "values": values} for first, values in parts]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""From sample dialogs to a contract layer, and back: the mechanical half of the skill nfb-contract-forge.

Input files (each may hold the bare value or a whole API answer):
  dialogs.json    get_values of the tab Sample Dialogs, range A1:J (the answer as it is)
  contract.json   project_attributes_private_dynamic_cv2_contract          what is installed now
  texts.json      project_attributes_private_dynamic_cv2_scenario_texts    what the model reads
  report.json     project_attributes_private_dynamic_cv2_install_report
  layer.json      project_attributes_setting_cv2_contract_org_layer        the account's own layer
  settings.json   project_attributes_setting_calendar_injection_is_enabled when a caller names a day or a time of day

1. read    every tool call, field, question, gate and scenario of all dialogs, as a draft plan
     python3 contract_forge.py read dialogs.json --contract contract.json [--layer live_layer.json] -o plan.json
2. Think. Replace every <...> in plan.json (the skill says how) and set "decided": true.
3. layer   the account layer from the plan; it adds to the template and never replaces its steps
     python3 contract_forge.py layer plan.json --contract contract.json --layer live_layer.json -o layer.json
4. check   the plan and the dialogs against a contract; after the install, with --texts, --report and --layer
     python3 contract_forge.py check plan.json --contract contract.json --dialogs dialogs.json ...
5. walk    one dialog line by line: what the agent remembers after each line, and which gate is closed
     python3 contract_forge.py walk plan.json --contract contract.json --dialogs dialogs.json --dialog SDU-02

check and walk print RED (must be fixed before a test run) and LOOK (decide, and say why). The exit code is
0 only without a RED line. The script compares; it does not judge whether a dialog or a rule is good.
Standard library only. Python 3.8 or newer.
"""
import argparse
import difflib
import json
import re
import sys

import caller_number
import parameters
import speech_words

SWITCH_S = 3.0  # seconds a scenario change costs, measured 2.5 to 3.8
STEP_MAX, SCENARIO_MAX = 1200, 6000  # characters
# required: no action without it. asked: asked every time, a refusal is an answer. optional: never holds anything back.
# template: the field and its place are the template's; nothing is added.
LEVELS = {"required": "hard", "asked": "soft", "optional": "desired"}
REQUIREMENTS = {v: k for k, v in LEVELS.items()}
RECORDER = re.compile(r"^(note_|record_|\[)", re.I)
NOTED = ("%s only notes a value, and the caller can wait for it in silence (%s). Take the value as an argument of the action and the tool out of the "
         "dialog, or let the agent say back first what it heard (step-text.md, \"Words before every tool\")")
# whole words only: "checkout_order", "waitlist_add" and "update_status" are actions
LOOKUP = re.compile(r"^(?!update_|set_|change_|cancel_)(.*_)?(check|search|find|lookup|look_up|get|list|status|verify)(_|$)|availab", re.I)
WHEN = re.compile(r"slot|time|start|weekday|(?<!birth_)(?<!birth)da(y|te)$", re.I)  # tells when, not for whom
FAILED = re.compile(r"\s*(fail|error|not |no |reject|refus|unavailable|unsuccess|declin|time[d ]*out)", re.I)
QUESTION = re.compile(r"[^.!?？؟]*[?？؟]")
MUST_ASK, OFFER = "**CRITICAL STEP** ", "ONLY WHEN IT FITS what the caller has just said"  # how the steps of this script begin
SMALL_TALK = re.compile(r"(anything else|something else|can i help|is that (right|correct)|did i get that right|does that work)", re.I)
CHAT_VERSION = "project_attributes_setting_scenario_channel_versions_enabled"  # on: the sandbox reads the words of a chat
CALENDAR = "project_attributes_setting_calendar_injection_is_enabled"
# A day or a part of the day that somebody has to turn into a date; other languages: the translation in brackets says it.
DAY = re.compile(
    r"\b((?:mon|tues|wednes|thurs|fri|satur|sun)days?|week-?ends?|today|tonight|tomorrow|"
    r"(?:this|next|coming|later (?:this|that|in the)|end of (?:the|this|next)) (?:week|month)|"
    r"(?:in|this|early|late) (?:the )?(?:morning|noon|afternoon|evening)|"
    r"in (?:an?|a few|two|three|\d+) (?:hours?|days?|weeks?))\b", re.I)
DAY_RULE = re.compile(r"weekday|calend[aá]r|kalender|calendrier|calendario|calendário|календар", re.I)
UNSAID = re.compile(r"\b(say so|tell (?:them|the caller|the guest|the customer) so|explain that you can(?:not|'t))\b", re.I)
EMPTY = re.compile(r"\b(?:write|give|put|record|use|say)\s+[\"'“«](none|unknown|null|undefined|n/a|na|tbd|-)[\"'”»]", re.I)  # the platform drops these words
SILENCE = re.compile(
    r"(stay|remain|keep|be) (silent|quiet)|say nothing(?!\s+(?:of|about)\b)|do not (say anything|respond|reply)|"
    r"wait (silently|in silence|for the (transition|switch|next scenario))", re.I)
NEGATED = re.compile(r"\b(never|not|don['’]t|mustn['’]t)( just| simply| ever)?\s+$", re.I)  # "never stay silent" orders the opposite
SAME_AS = {"phone": "user_phone", "phone_number": "user_phone", "contact_phone": "user_phone",
           "email": "user_email", "user_email": "user_email", "name": "user_name", "full_name": "user_name",
           "first_name": "user_name", "last_name": "user_name", "caller_name": "user_name"}
# What the install reads in the parts of a layer where a wrong key was really lost. A newer template version reports
# all of them itself (install report, ignored_layer_keys); this list is for the agents that run an older one.
READ = {
    "scenario": """applies_when auto_start channels chat_when canvas_idn collects enabled_when entry_gate exit_allow exit_gate exit_gate_strict
        global guards handles_first_request idempotency key_field layout no_finish_step number on_enter_line outcomes phases procedures
        render repeat_once requires_customer_flag router_hint sensitive speak_on_enter start text title transfer_consent transfer_to""",
    "phases": "by_fact channels chat_when enabled_when native note ready slot step then tool",
    "guards": "channels chat_when gate role say scenario when",
    "top": """fields gates platform_tools tools native_tools scenarios blocks layouts nouns slots tools_when prompt_lean
        disabled_tools standing_rules standing_rules_lean gates_order""",
}


# ---------------------------------------------------------------- input

def load(path):
    """The value itself, whether the file holds the value, the attribute or an API answer."""
    if not path:
        return None
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return unwrap(json.load(handle), path)
    except OSError as error:
        sys.exit("%s cannot be read: %s" % (path, error.strerror))
    except ValueError as error:
        sys.exit("%s is not complete JSON (%s). Save the answer again as it came." % (path, error))


def unwrap(data, path):
    for _ in range(8):
        if isinstance(data, str) and data.strip() == "***":
            sys.exit("%s holds ***: this value is hidden. Read it with get_agent_contract of Knowledge Studio (part contract, scenario_texts or install_report)." % path)
        if isinstance(data, str):
            data = json.loads(data) if data.strip()[:1] in ("{", "[") else data
            if isinstance(data, str):
                return data
        elif isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict) and data[0].get("type") == "text":
            data = data[0].get("text", "")  # an answer of a connector, as the app saves it
        elif isinstance(data, dict) and "part" in data and "body" in data:  # get_agent_contract of Knowledge Studio
            if data.get("next_offset") or data.get("offset"):
                sys.exit("%s holds only a part of the answer. Read it again with max_chars 200000." % path)
            data = data["body"]
        elif isinstance(data, dict) and {"http", "status", "body"} <= data.keys():  # newo_request of Knowledge Studio
            status = data["status"]
            if not isinstance(status, int) or not 200 <= status < 300:
                sys.exit("%s holds an unsuccessful Newo request. Read the values again." % path)
            if data.get("next_offset") is not None or data.get("offset"):
                sys.exit("%s holds only one page. Read all pages and save the combined JSON body." % path)
            if not isinstance(data["body"], str):
                sys.exit("%s has no JSON response body. Read the values again." % path)
            route = str(data["http"]).partition("?")[0]
            data = json.loads(data["body"])
            if route.endswith("/api/v1/bff/customer/attributes"):
                payload = data.get("data", data) if isinstance(data, dict) else None
                if not isinstance(payload, dict) or not isinstance(payload.get("attributes"), list):
                    sys.exit("%s holds no attribute list. Read the settings again." % path)
                data = payload
        elif isinstance(data, dict) and "value" in data and "idn" in data:
            data = data["value"]
        elif isinstance(data, dict) and len(data) <= 4 and any(k in data for k in ("data", "result", "body", "response")):
            data = next(data[k] for k in ("data", "result", "body", "response") if k in data)
        else:
            break
    return data


def stored(answer):
    """The value of a hidden setting in an answer of get_agent_contract; "" when the agent has none (not_found)."""
    error = answer.get("error") if isinstance(answer, dict) else None
    if isinstance(error, dict):
        return "" if error.get("code") == "not_found" else "***"
    if isinstance(answer, dict) and set(answer) == {"text"}:  # part greeting
        return answer["text"]
    return answer


def values(data):
    """Settings by name, from an answer of the platform or from a file of ours."""
    if isinstance(data, dict) and isinstance(data.get("attributes"), list):
        data = data["attributes"]
    if isinstance(data, list):
        data = {r["idn"]: r.get("value") for r in data if isinstance(r, dict) and "idn" in r}
    return data if isinstance(data, dict) else {}


def load_settings(path):
    """Settings by name. The answer to a read of one setting comes out of load() as its bare value: it gets its name back."""
    data = load(path)
    if not path or isinstance(data, (dict, list)):
        return data
    with open(path, encoding="utf-8-sig") as handle:
        name = re.search(r'\bidn\W+(\w+)', handle.read())
    return {name.group(1) if name else CALENDAR: data}


def load_object(path, what, *keys):
    """An object with at least one of the keys. Anything else would be compared with nothing and look fine."""
    data = load(path)
    if path and not (isinstance(data, dict) and any(k in data for k in keys)):
        sys.exit("%s does not hold %s (none of: %s). Read the attribute again." % (path, what, ", ".join(keys)))
    return data


def silences(text):
    """The orders of silence in a text, without those that a "never" or a "not" turns round."""
    return [m for m in SILENCE.finditer(text) if not NEGATED.search(text[max(0, m.start() - 20):m.start()])]


def objects(source, key):
    value = (source or {}).get(key)
    return {k: v for k, v in value.items() if isinstance(v, dict) and not k.startswith("_")} if isinstance(value, dict) else {}


def listed(value):
    return value if isinstance(value, list) else [value] if value else []


def gate_lines(findings):
    """The refusals of a walk, one line for each tool and field instead of one for each dialog."""
    rest = [(level, text) for level, text in findings if level != "GATE"]
    for (tool, name), rows in grouped(((t, n), row) for level, item in findings if level == "GATE" for t, n, row in [item]):
        rest.append(("RED", "%s would be refused: %s is missing (%s). Get it in the dialog, or free the gate of it, or say in the plan "
                            "who gives it (\"given\": {\"%s\": \"...\"})" % (tool, name, rows, name)))
    return rest


def plain(text):
    return re.sub(r"[^\w]+", " ", re.sub(r"\([^)]*\)", " ", str(text)).lower()).strip()


def parse_call(text):
    """'tool(a='x', b=2); c=true' -> ('tool', {'a': 'x', 'b': '2', 'c': 'true'})"""
    match = re.match(r"\s*(\[[^\]]+\]|[\w.\-]+)", text)
    args = {}
    pattern = r"(\w+)\s*=\s*('(?:[^'\\]|\\.)*'|\"[^\"]*\"|\[[^\]]*\]|[^,);\n]+)"
    for name, value in re.findall(pattern, text[match.end():] if match else text):
        args[name] = value.strip().strip("'\"")
    return (match.group(1) if match else text.strip()[:40]), args


def case_id(name):
    """One spelling of an ID: SDU-04 (t) is SDU-04(T)."""
    return re.sub(r"\s+(?=\()", "", name.strip()).replace("(t)", "(T)")


def chat_only(name):
    return case_id(name).endswith("(T)")


def parse_dialogs(data):
    rows = data.get("values", data) if isinstance(data, dict) else data
    if not isinstance(rows, list) or not all(isinstance(raw, list) for raw in rows):
        sys.exit("The dialogs file is not an answer of get_values: no list of rows in it.")
    dialogs, current = [], None
    for number, raw in enumerate(rows, 1):
        row = ["" if c is None else str(c) for c in raw] + [""] * (10 - len(raw))
        title = re.match(r"\s*(SD[UA]?-\d+)\s*(\((?:out|T|t)\))?\s*·\s*(.+)", row[0])
        if title:
            current = {"id": case_id(title.group(1) + (title.group(2) or "")), "title": title.group(3).strip(), "reqs": row[9], "rows": []}
            dialogs.append(current)
        elif re.match(r"\s*SD[UA]?-\d+\s*(?:\((?:out|T|t)\))?\.\d+", row[0]):
            name = row[0].strip().rsplit(".", 1)[0]
            if not current or current["id"].partition("(")[0] != name.partition("(")[0].strip():
                sys.exit("Row %d (%s) has no title row above it. A dialog starts with '%s · <title>' in column A." % (number, row[0].strip(), name))
            current["rows"].append({"id": row[0].strip(), "row": number, "who": row[3].strip().lower(), "text": row[4], "hidden": row[5],
                                    "fields": row[6], "gates": row[7], "scenario": row[8].strip()})
    if not dialogs:
        sys.exit("No dialog found: a dialog starts with a title row like 'SDU-01 · HAPPY PATH · ...' in column A.")
    for dialog in dialogs:
        calls, rows = [], dialog["rows"]
        for i, row in enumerate(rows):
            if row["who"] == "tool call":
                name, args = parse_call(row["text"] or row["hidden"])
                result = next((r["text"] or r["hidden"] for r in rows[i + 1:i + 4] if r["who"] == "tool result"), "")
                calls.append({"at": i, "row": row["id"], "tool": name, "args": args, "result": result,
                              "failed": bool(FAILED.match(result))})
        dialog["calls"] = calls
    return dialogs


def tokens(value):
    """What a person would really say of a value: clock times and words."""
    found = set(re.findall(r"\d{1,2}:\d\d", value))
    return {t.lstrip("0") for t in found} or {w.lower() for w in re.findall(r"[^\W\d_]{3,}", value)}


def grouped(pairs):
    """(name, place) pairs -> (name, 'place, place, and N more')"""
    found = {}
    for name, place in pairs:
        if place not in found.setdefault(name, []):
            found[name].append(place)
    return [(n, ", ".join(p[:3]) + (", and %d more" % (len(p) - 3) if len(p) > 3 else "")) for n, p in found.items()]


def scenario_at(dialog, index):
    return next((r["scenario"] for r in reversed(dialog["rows"][:index + 1]) if r["scenario"]), "")


def said_at(dialog, value, before=None):
    want = tokens(value)
    for i, row in enumerate(dialog["rows"][:before]):
        if row["who"] == "caller" and want and all(t in row["text"].lower() for t in want):
            return i
    return None


def wordless(dialogs, kinds=None, notes=False):
    """Calls without an agent line before them, or with notes=True the tools that only note a value. A chat lookup can run before the answer."""
    kinds = kinds or {}
    pairs = []
    for dialog in dialogs or []:
        for call in dialog["calls"]:
            tool = call["tool"]
            if chat_only(dialog["id"]) and kinds.get(tool) == "lookup":
                continue
            spoken = next((r["who"] for r in reversed(dialog["rows"][:call["at"]]) if r["who"] in ("agent", "caller")), "")
            if spoken == "caller" and not tool.startswith(("(", "[")) and bool(RECORDER.match(tool)) == notes:
                pairs.append((tool, call["row"]))
    return grouped(pairs)


def question_before(dialog, index):
    for row in reversed(dialog["rows"][:index]):
        if row["who"] == "agent":
            asked = QUESTION.findall(re.sub(r"\([^)]*\)", " ", row["text"]))  # without the translation in brackets
            return asked[-1].strip() if asked and not SMALL_TALK.search(asked[-1]) else ""
    return ""


def bad_phones(row):
    """Phone numbers no caller can have; the agent refuses them. Area code and exchange start with 2 to 9."""
    text = row["text"] + " " + row["hidden"]
    out = [m.group(0) for m in re.finditer(r"\+1[\s.\-(]*555[\s.\-)]*01(\d\d|xx)(?!\d)", text, re.I)]
    phone = r"(?:\+?1[\s.\-]*)?\(?(\d{3})\)?[\s.\-]*(\d{3})[\s.\-]*(\d{4})(?!\d)"
    for match in re.finditer(r"(?<![\w.:/])" + phone, text):
        before = text[:match.start()]
        if re.search(r"\+(?!1)\d{0,3}[\s.\-]*$", before):
            continue  # another country's number
        if re.match(r"\d+$", match.group(0)) and not re.search(r"phone\w*\s*[=:]\s*['\"]?$", before, re.I):
            continue  # ten digits in a row may be an order number
        if not re.match(r"[2-9]\d\d[2-9]\d{6}$", "".join(match.groups())):
            out.append(match.group(0).strip())
    return out


def is_lookup(tool, kinds):
    """The kind that the plan gives, else a guess from the name."""
    return kinds[tool] != "action" if tool in (kinds or {}) else bool(LOOKUP.search(tool))


def repeats_of(dialog, kinds=None):
    """An action called again in one dialog with other data after it worked once. A retry with the same data does not count."""
    by_tool = {}
    for call in dialog["calls"]:
        if not RECORDER.match(call["tool"]) and not is_lookup(call["tool"], kinds):
            by_tool.setdefault(call["tool"], []).append(call)
    for tool, calls in by_tool.items():
        first = next((c for c in calls if not c["failed"]), None)
        second = next((c for c in calls if first and c["at"] > first["at"] and c["args"] != first["args"]), None)
        if not second:
            continue
        names = set(first["args"]) | set(second["args"])
        differ = sorted(n for n in names if first["args"].get(n) != second["args"].get(n))
        early = [n for n in differ if second["args"].get(n) and (said_at(dialog, second["args"][n], first["at"]) is not None)]
        clash = [n for n in differ if first["args"].get(n) and second["args"].get(n)]  # two values, not one value and a gap
        yield {"tool": tool, "calls": len(calls), "differ": differ, "clash": clash, "same": sorted(names - set(differ)), "early": early,
               "done": len({json.dumps(c["args"], sort_keys=True) for c in calls if not c["failed"]}),
               "second_failed": second["failed"], "line": next((r["text"] for r in dialog["rows"][first["at"] + 1:]
                                                               if r["who"] == "agent"), "")}


# ---------------------------------------------------------------- contract

class Contract:
    def __init__(self, data):
        self.data = data or {}
        self.fields, self.gates = objects(data, "fields"), objects(data, "gates")
        self.platform = objects(data, "platform_tools") or objects(data, "tools")
        self.native, self.scenarios = objects(data, "native_tools"), objects(data, "scenarios")
        voice = (data or {}).get("voice_tools") or {}
        if isinstance(voice, list):  # conditional form: the last entry without conditions is the default
            voice = next((v.get("value") or {} for v in reversed(voice) if isinstance(v, dict)), {})
        self.voice = voice
        self.real = {}  # name in the dialogs -> name in the contract, from the plan

    def action(self, name):
        """(native tool, platform tool) of an action of a dialog; the names of the dialog may be the platform's or the model's."""
        name = self.real.get(name, name)
        native = self.native.get(name)
        if native is None:
            name = next((n for n, d in self.native.items() if (d.get("schema") or {}).get("name") == name), name)
            native = self.native.get(name)
        if native is None and name in self.platform:
            name = next((n for n, d in self.native.items() if d.get("target") == name), name)
            native = self.native.get(name)
        native = native or {}
        return native, self.platform.get(native.get("target") or name) or {}

    def second(self, name):
        """The second record the install built for an action (`repeat_once`), or {}."""
        native, platform = self.action(name)
        tool = native.get("target") or next((n for n, d in self.platform.items() if d is platform), "")
        return next((r for r in listed(self.data.get("second_records")) if isinstance(r, dict)
                     and tool in objects_or_plain(r.get("tools"))), {})

    def closure(self, gate, seen=()):
        """Names a gate needs, through the gates it is made of; '!' names are left out."""
        out = []
        for req in listed((self.gates.get(gate) or {}).get("reqs")):
            name = str(req)
            if name.startswith("!"):
                continue
            if name in self.gates:
                out += [] if name in seen else self.closure(name, seen + (gate,))
            else:
                out.append(name)
        return out

    def needs(self, tool):
        gates = [tool.get("entry_gate")] + [g for g, d in self.gates.items() if tool and any(
            self.platform.get(t) is tool for t in listed(d.get("cue_tools")))]
        out = [str(f) for f in listed(tool.get("consumes_required"))]
        for gate in filter(None, gates):
            out += self.closure(gate)
        return list(dict.fromkeys(out))

    def missing(self, gate, known, seen=()):
        """What keeps a gate closed when only `known` is known. Facts and signals of the platform count as true."""
        data = self.gates.get(gate) or {}
        lacks, reqs = [], listed(data.get("reqs"))
        for req in reqs:
            name = str(req).lstrip("!")
            if str(req).startswith("!"):
                lack = [str(req)] if name in known and known[name] not in ("", "false") else []
            elif name in self.gates:
                lack = [] if name in seen else self.missing(name, known, seen + (gate,))
            elif (self.fields.get(name) or {}).get("kind") == "collected":
                lack = [] if known.get(name) else [name]
            else:
                lack = []
            lacks.append(lack)
        if data.get("open_when") == "any":
            return [] if any(not x for x in lacks) else [n for x in lacks for n in x]
        return [n for x in lacks for n in x]

    def tools_of(self, scenario):
        phases = [p.get("native") for p in listed((self.scenarios.get(scenario) or {}).get("phases")) if isinstance(p, dict)]
        return listed(self.voice.get("always")) + listed(self.voice.get(scenario)) + [p for p in phases if p]

    def blocks_of(self, scenario):
        """The blocks of the instruction of a scenario, or None: this contract has no layout for it."""
        given = self.scenarios.get(scenario) or {}
        layout = given.get("layout") or objects_or_plain(self.data.get("scenario_layouts")).get(scenario) or self.data.get("default_layout")
        found = objects(self.data, "layouts").get(layout) if isinstance(layout, str) else None
        if found is None:
            return None
        phases = [p for p in listed(given.get("phases")) if isinstance(p, dict)]
        out = [str(b) for b in listed(found.get("blocks"))]
        for name in self.tools_of(scenario) + [p["tool"] for p in phases if p.get("tool")]:  # a tool brings the blocks it needs
            tool = self.native.get(name) or next((d for d in self.native.values() if (d.get("schema") or {}).get("name") == name), None) or \
                self.platform.get(name) or {}
            out += [str(b) for b in listed(tool.get("needs_context"))]
        return out

    def runs_without(self, tool, name, signal=None):
        """Can the action run while everything else is known and only this value is missing?"""
        known = {n: "x" for n, d in self.fields.items() if d.get("kind") == "collected" and n != name}
        if signal:
            known[signal] = "true"
        return name not in map(str, listed(tool.get("consumes_required"))) and name not in self.missing(tool.get("entry_gate"), known)


def field_map(plan, contract, tool):
    """argument of a dialog -> field of the contract"""
    out = {}
    native, _ = contract.action(tool)
    for param, field in objects_or_plain(native.get("fields")).items():
        out[param] = field
    if native.get("param") and native.get("field"):
        out[native["param"]] = native["field"]
    for field in plan.get("fields", []):
        for arg in field.get("args", []):
            out[arg] = field["name"]
    return out


def objects_or_plain(value):
    return {k: v for k, v in value.items() if isinstance(v, str)} if isinstance(value, dict) else {}


# ---------------------------------------------------------------- read

def read(dialogs, contract, layer=None):
    plan = {"decided": False, "start": "<the scenario of the first real request, or empty to keep the template's>",
            "actions": [], "fields": [], "repeats": [], "given": {}, "scenarios": [], "dialogs": [d["id"] for d in dialogs]}
    notes, actions, fields, placeholders, unknown, repeats = [], {}, {}, [], [], {}
    has, own = bool(contract.data), objects(layer, "fields")  # own: fields this account added before
    for dialog in dialogs:
        reached = set()
        for call in dialog["calls"]:
            tool, kind = call["tool"], "action"
            if tool.startswith("("):  # "(platform) ...": an event, not a call of the model
                continue
            if tool.startswith("["):
                placeholders.append((tool, call["row"]))
                kind = "recorder"
            elif RECORDER.match(tool):
                kind = "recorder"
            elif LOOKUP.search(tool):
                kind = "lookup"
            if has and not tool.startswith("[") and not contract.action(tool)[0] and not contract.action(tool)[1]:
                unknown.append((tool, call["row"]))
            if kind != "recorder":
                entry = actions.setdefault(tool, {
                    "tool": tool, "real": tool, "kind": kind, "dialogs": [], "scenario": "<id>", "slot": "<slot or empty>"})
                if dialog["id"] not in entry["dialogs"]:
                    entry["dialogs"].append(dialog["id"])
                reached.add(tool)
            mapped = field_map({}, contract, tool)
            for arg, value in call["args"].items():
                name = mapped.get(arg, SAME_AS.get(arg, arg))
                if tool.startswith("note_") and arg == "intent":
                    continue
                entry = fields.setdefault(name, {"args": set(), "dialogs": set(), "marks": set(), "question": "", "values": []})
                entry["args"].add(arg)
                entry["dialogs"].add(dialog["id"])
                entry["values"].append(value)
                level = re.search(r"\b(?:%s|%s)\b[^()]*\((required|desired|optional)" % (re.escape(arg), re.escape(name)),
                                  dialog["rows"][call["at"]]["fields"])
                if level:
                    entry["marks"].add(level.group(1))
                spoken = said_at(dialog, value, call["at"])
                if not entry["question"] and spoken is not None:
                    entry["question"] = question_before(dialog, spoken)
        for repeat in repeats_of(dialog):
            notes.append("RED  %s: %s runs %d times with other data (%s). One place for each value is not enough: decide "
                         "\"repeats\" in the plan." % (dialog["id"], repeat["tool"], repeat["calls"], ", ".join(repeat["differ"])))
            if repeat["early"]:
                notes.append("RED  %s: the second %s is said before the first %s ran. Ask for it after the first one, or give the "
                             "waiting value a field of its own." % (dialog["id"], ", ".join(repeat["early"]), repeat["tool"]))
            if repeat["done"] > 2:
                notes.append("RED  %s: %s succeeds %d times. A second record takes two in one call. More: one action with "
                             "a list, or the rest goes to the team as a message."
                             % (dialog["id"], repeat["tool"], repeat["done"]))
            seen = repeats.setdefault(repeat["tool"], {"dialogs": [], "clash": set(), "differ": set(), "same": set()})
            seen["dialogs"].append(dialog["id"])
            for key in ("clash", "differ", "same"):
                seen[key] |= set(repeat[key])
        names = [r["scenario"] for r in dialog["rows"] if r["scenario"]]
        names = [n for i, n in enumerate(names) if i == 0 or n != names[i - 1]]
        plan["scenarios"].append({"dialog": dialog["id"], "path": names, "switches": max(0, len(names) - 1),
                                  "seconds": round(SWITCH_S * max(0, len(names) - 1), 1)})
        close = next((i for i, r in enumerate(dialog["rows"]) if re.search(r"clos\w*\s*:?\s*OPEN", r["gates"], re.I)), None)
        late = [r["id"] for r in dialog["rows"][close + 1:] if r["who"] == "agent" and "?" in r["text"]
                and not SMALL_TALK.search(r["text"])] if close is not None else []
        if late:
            notes.append("RED  %s: the closing gate opens before the questions %s." % (dialog["id"], ", ".join(late)))
    for tool, seen in repeats.items():  # all dialogs together: two people in one of them are enough
        mapped = field_map({}, contract, tool)
        clash, differ, same = (list(dict.fromkeys(mapped.get(a, SAME_AS.get(a, a)) for a in sorted(seen[key])))
                               for key in ("clash", "differ", "same"))
        shared = [n for n in same if n not in clash]
        differ = [n for n in differ if n not in shared]
        plan["repeats"].append({
            "action": tool, "seen_in": seen["dialogs"], "handling": "<second, list or message>", "unit": "<visit, order, ...>",
            "differs": differ, "subject": [n for n in differ if not WHEN.search(n)], "shared": shared,
            "applies_when": "<one is done and the caller wants another one: for whom, in the caller's words>",
            "step": "<the first step of the second one: what stays, what is asked anew>",
            "third_say": "<what the agent says to a third request; it goes to the team>"})
    for name, entry in fields.items():
        users = [a for a in actions.values() if a["kind"] == "action" and any(
            x in entry["args"] for d in dialogs for c in d["calls"] if c["tool"] == a["tool"] for x in c["args"])]
        lookups = [a for a in actions.values() if a["kind"] == "lookup" and any(
            c["tool"] == a["tool"] and entry["args"] & set(c["args"]) for d in dialogs for c in d["calls"])]
        action = (users or lookups or [None])[0] or next((a for a in actions.values() if a["kind"] == "action" and set(a["dialogs"]) & entry["dialogs"]), None)
        everywhere = bool(action) and set(action["dialogs"]) <= entry["dialogs"]
        for ask in listed(own.get(name, {}).get("ask")):
            asked = re.match(ask_text("(.+)") + "$", str(ask.get("text", "")) if isinstance(ask, dict) else "")
            entry["question"] = entry["question"] or (asked.group(1) if asked else "")
        mark = REQUIREMENTS.get(own[name].get("requirement"), "optional") if name in own else "template" if name in contract.fields else "required" if "required" in entry["marks"] else "asked" if everywhere and entry["question"] else "optional"
        plan["fields"].append({
            "name": name, "level": mark, "action": action["tool"] if action else "<tool>", "args": sorted(entry["args"]),
            "question": entry["question"] or "<the question, word for word, or empty: never asked>",
            "meaning": "<what the value is, what does not count, what to write for a refusal>",
            "seen_in": sorted(entry["dialogs"])})
    plan["actions"] = list(actions.values())
    for number, rows in grouped((n, r["id"]) for d in dialogs for r in d["rows"] for n in bad_phones(r)):
        notes.append("RED  %s is not a possible number, the agent will refuse it (%s). Test numbers: +1 650 555 01xx." % (number, rows))
    for name, rows in wordless(dialogs, kinds_of(plan)):
        notes.append("RED  %s is called without a word to the caller (%s). Add an agent line before the call: \"Got it, <their need>.\" "
                     "Silent on purpose: \"silent\": \"<why>\" at this action in the plan." % (name, rows))
    for name, rows in wordless(dialogs, kinds_of(plan), True):
        notes.append("LOOK " + NOTED % (name, rows))
    for name, rows in grouped(placeholders):
        notes.append("RED  %s is not a tool (%s). Create the agent first, then write the real names." % (name, rows))
    for name, rows in grouped(unknown):
        near = difflib.get_close_matches(name, list(contract.native) + list(contract.platform), 3, 0.45)
        notes.append("RED  no tool %s in the installed contract (%s). Close names there: %s" % (name, rows, ", ".join(near) or "none"))
    for name, rows in grouped((r["scenario"], d["id"]) for d in dialogs for r in d["rows"] if r["scenario"]):
        own = {c["tool"] for d in dialogs for c in d["calls"] if scenario_at(d, c["at"]) == name and not RECORDER.match(c["tool"])}
        if not own and len([d for d in dialogs if d["calls"]]) > 1:
            notes.append("LOOK scenario \"%s\" (%s) runs no action of its own: is it a step of another scenario?" % (name, rows))
    known = {plain(f["question"]) for f in plan["fields"]}
    open_questions = {}
    for dialog in dialogs:
        for row in dialog["rows"]:
            if row["who"] == "agent":
                for question in QUESTION.findall(re.sub(r"\([^)]*\)", " ", row["text"])):
                    if not SMALL_TALK.search(question) and plain(question) not in known:
                        open_questions.setdefault(plain(question), (question.strip(), row["id"]))
    plan["questions_without_field"] = [{"question": q, "row": r, "decision": "<field, choice, or not a value>"}
                                       for q, r in open_questions.values()]
    plan["parameters"] = parameters.in_dialogs(dialogs)
    plan["no_caller_id"] = ""  # the requirement that says why no call of this agent ever brings a number
    notes += ["%s: %s" % found for found in caller_number.in_dialogs(dialogs)]
    return plan, list(dict.fromkeys(notes))


def worksheet(plan, notes):
    print("%d dialogs" % len(plan["dialogs"]))
    for title, key, show in (
            ("Actions and lookups", "actions", lambda a: "%-28s %-8s in %s" % (a["tool"], a["kind"], ", ".join(a["dialogs"]))),
            ("Fields", "fields", lambda f: "%-24s %-9s %-24s %s" % (f["name"], f["level"], f["action"], f["question"][:80])),
            ("Repeated actions", "repeats", lambda r: "%s in %s: differs %s; shared %s" % (
                r["action"], ", ".join(r["seen_in"]), ", ".join(r["differs"]), ", ".join(r["shared"]))),
            ("Scenarios", "scenarios", lambda s: "%s: %d switches, about %s s | %s" % (
                s["dialog"], s["switches"], s["seconds"], " > ".join(s["path"])))):
        print("\n%s" % title)
        for item in plan[key]:
            print("  " + show(item))
    print("\nValues of the business that the agent says: %s" % (", ".join("%s (%s)" % (p["says"], ", ".join(p["rows"])) for p in plan["parameters"]) or "none"))
    print("\nQuestions with no field: %d (in the plan file)" % len(plan["questions_without_field"]))
    print("\nFindings")
    print("\n".join("  " + n for n in notes) or "  none")


# ---------------------------------------------------------------- layer

def undecided(plan):
    found = []

    def walk(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                walk(item, path + "." + key)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                walk(item, "%s[%d]" % (path, i))
        elif isinstance(value, str) and re.match(r"<.*>$", value.strip()):
            found.append(path.lstrip("."))
    walk(plan, "")
    if plan.get("decided") is not True:
        found.append("decided")
    return found


SECOND_NEEDS = ("subject", "shared", "applies_when", "step", "third_say")


def plan_errors(plan):
    """A slip of the hand in the plan would leave a field or an action out without a word."""
    out = []
    if any(isinstance(r, dict) and r.get("handling") == "loop" for r in listed(plan.get("repeats"))):
        out.append("repeats: \"loop\" (forget the first values, start again) failed on live calls and is gone. Decide \"second\", \"list\" or "
                   "\"message\"; run read again for the new form of the entry")
    for key, needed, choices in (
            ("actions", ("tool", "kind"), {"kind": ("action", "lookup", "recorder")}),
            ("fields", ("name", "level", "action"), {"level": (*LEVELS, "template")}),
            ("repeats", ("action", "handling", "unit"), {"handling": ("second", "list", "message")})):
        for i, item in enumerate(listed(plan.get(key))):
            if not isinstance(item, dict):
                out.append("%s[%d] is not an object" % (key, i))
                continue
            out += ["%s[%d] has no \"%s\"" % (key, i, k) for k in needed if k not in item]
            for k, allowed in choices.items():
                value = str(item.get(k, allowed[0]))
                if value not in allowed and not value.startswith("<"):
                    out.append("%s[%d]: %s is \"%s\", allowed: %s" % (key, i, k, value, ", ".join(allowed)))
            if key == "fields":
                item.setdefault("question", "")
                item.setdefault("meaning", "")
                only = item.get("only_when")
                if only and not (isinstance(only, dict) and only.get("signal") and only.get("says")):
                    out.append("fields[%d]: only_when needs \"signal\" and \"says\"" % i)
            elif key == "repeats" and item.get("handling") == "second":
                out += ["repeats[%d] has no \"%s\"" % (i, k) for k in SECOND_NEEDS
                        if not item.get(k) and not (k == "shared" and item.get(k) == [])]  # nothing in common is an answer too
            elif key == "actions":
                if item.get("kind") == "action" and not item.get("scenario"):
                    out.append("actions[%d] (%s) names no scenario" % (i, item.get("tool")))
                if "silent" in item and not (isinstance(item["silent"], str) and len(item["silent"].split()) > 2):
                    out.append("actions[%d] (%s): \"silent\" holds the reason in words" % (i, item.get("tool")))
    for i, item in enumerate(listed(plan.get("parameters"))):
        name = str(item.get("name", "")) if isinstance(item, dict) else ""
        if not name.startswith("<") and not (parameters.NAME.match(name) and str(item.get("value") or "").strip()):
            out.append("parameters[%d] needs \"name\" (small letters and _, or fact) and \"value\"" % i)
    if not out:
        tools = {a["tool"] for a in listed(plan.get("actions"))}
        out += ["field %s: its action %s is not in the plan" % (f["name"], f["action"]) for f in listed(plan.get("fields"))
                if f["action"] not in tools and not f["action"].startswith("<")]
        out += ["repeats: the action %s is not in the plan" % r["action"] for r in listed(plan.get("repeats")) if r["action"] not in tools]
    return out


def ask_text(question):
    return 'Ask once, word for word: "%s"' % question


def named(plan):
    """{name: value} of the parameters of the plan; "fact" is only told, from the knowledge."""
    return {p["name"]: str(p["value"]) for p in listed(plan.get("parameters")) if p["name"] != "fact"}


def build_layer(plan, contract, live):
    left = undecided(plan)
    if left:
        sys.exit("Not decided yet: %s" % ", ".join(left[:20]))
    layer = json.loads(json.dumps(live or {}))
    problems, filled = [], set()

    def part(key):
        return layer.setdefault(key, {})

    if plan.get("start"):
        if plan["start"] not in contract.scenarios:
            problems.append("start: no scenario %s in the contract" % plan["start"])
        layer["initial_scenario"] = plan["start"]
    for name, value in named(plan).items():
        old = part("nouns").get(name)
        if old not in (None, value):
            problems.append("BY HAND nouns.%s: the layer says \"%s\", the plan \"%s\". Which one is right today?" % (name, old, value))
        else:
            part("nouns")[name] = value
    for action in plan["actions"]:
        if action["kind"] != "action":
            continue
        name = action["tool"]
        native, platform = contract.action(name)
        name = next((n for n, d in contract.native.items() if d is native), name)
        if not native or not platform:
            problems.append("%s: no native tool with a target in the contract. A new tool needs its own definition "
                            "(nfb-contract-forge, references/worksheet.md, step 4)" % name)
            continue
        mine = [f for f in plan["fields"] if f["action"] == action["tool"]]
        own = objects(layer, "fields")  # fields of an earlier layer follow the plan too
        new = [f for f in mine if (f["name"] not in contract.fields or f["name"] in own) and f["level"] != "template"]
        for field in new:
            part("fields")[field["name"]] = {
                "type": field.get("type", "string"), "trust": "", "scope": "session", "kind": "collected",
                **own.get(field["name"], {}),
                "requirement": LEVELS[field["level"]], "visible_to_agent": True, "display_max": 200,
                "description": field["meaning"],
                **({"ask": [{"text": ask_text(field["question"]), "voice": True}]} if field["question"] else {}),
                **({"values": field["values"]} if field.get("values") else {})}
        gate = platform.get("entry_gate")
        wanted = []
        for field in [f for f in mine if f["level"] in ("required", "asked")]:
            only = field.get("only_when")
            if not only:
                wanted.append(field["name"])
                continue
            if only["signal"] not in contract.fields and only["signal"] not in part("fields"):
                problems.append("%s: only_when names %s, which is no field or signal of the contract" % (field["name"], only["signal"]))
            settled = "gate_%s_settled" % field["name"]  # the value is there, or this is not the case that needs it
            part("gates")[settled] = {"reqs": [field["name"], "!" + only["signal"]], "open_when": "any"}
            wanted.append(settled)
        add = [n for n in wanted if n not in contract.needs(platform) + listed((contract.gates.get(gate) or {}).get("reqs"))]
        if add and gate and (contract.gates.get(gate) or {}).get("open_when") != "any":
            before = part("gates").get(gate)  # without _merge it replaces the template's on purpose: keep it so
            old = listed((before or {}).get("reqs")) or listed((contract.gates.get(gate) or {}).get("reqs"))
            layer["gates"][gate] = {**(before or {"_merge": True}), "reqs": list(dict.fromkeys(old + add))}
        elif add:
            problems.append("%s: its gate %s cannot take more requirements; add them by hand" % (name, gate))
        mapped = objects_or_plain(native.get("fields"))
        extra = [f for f in new if f["name"] not in mapped.values()]
        if extra:
            schema = native.get("schema") or {}
            params = json.loads(json.dumps(schema.get("parameters") or {"type": "object", "properties": {}}))
            for field in extra:
                params.setdefault("properties", {})[field["name"]] = {
                    "type": "string", "description": field["meaning"].rstrip(". ") + "." + (
                        ' Asked and not answered: "not given".' if field["level"] == "asked" else " Only what the caller said, never a guess."),
                    **({"enum": field["values"]} if field.get("values") else {})}
            old = part("native_tools").get(name) or {"_merge": True}
            layer["native_tools"][name] = {**old, "fields": {**mapped, **{f["name"]: f["name"] for f in extra}},
                                           "schema": {**(old.get("schema") or {}), "parameters": params}}
        asked = [f for f in mine if f["question"] and f["level"] in ("required", "asked")]
        offered = [f for f in mine if f["question"] and f["level"] == "optional"]
        if asked or offered:
            steps = []
            for says in dict.fromkeys((f.get("only_when") or {}).get("says", "") for f in asked):
                steps.append({"step": MUST_ASK + "%sBEFORE %s, ask each of these, in this order, ONE question per turn, word for "
                                      "word. Skip only what the caller has already said. A refusal or \"I don't know\" is an answer: accept "
                                      "it, never ask it again, go on with the next one.\n%s"
                                      % ("ONLY WHEN %s: " % says if says else "", name, "\n".join(
                                          '- "%s"%s' % (f["question"], " (needed: if they hesitate, say in a few words why)" if
                                                        f["level"] == "required" else "") for f in asked if (f.get("only_when") or {}).get("says", "") == says))})
            if offered:
                steps.append({"step": OFFER + ", and never more than once: %s"
                                      % " ".join('"%s"' % f["question"] for f in offered)})
            scenario, slot = action["scenario"], action["slot"]
            phases = [p for p in listed((contract.scenarios.get(scenario) or {}).get("phases")) if isinstance(p, dict)]
            template = next((p for p in phases if p.get("slot") == slot), None) if slot else None
            key = "%s.%s" % (scenario, slot)
            before = [p for p in objects_lists(layer.get("slots")).get(key, []) if isinstance(p, dict)]
            if before:  # filled by an earlier layer: its last step is the template's
                template = before.pop()
            if key in filled:
                problems.append("%s: another action of the plan already fills the slot %s; write its questions by hand" % (name, key))
            elif len([p for p in phases if slot and p.get("slot") == slot]) > 1:
                problems.append("%s: the template has several steps in the slot %s; fill it by hand" % (name, key))
            elif template is None:
                problems.append("%s: scenario %s has no step with the slot %r. Slots there: %s"
                                % (name, scenario, slot, ", ".join(str(p["slot"]) for p in phases if p.get("slot")) or "none"))
            else:
                keep = {k: v for k, v in template.items() if k not in ("slot", "enabled_when")}
                made = [str(p.get("step", "")) for p in before if str(p.get("step", "")).startswith((MUST_ASK, OFFER))]
                gone = [q for text in made for q in re.findall(r'"([^"]+)"', text)
                        if q[-1] in "?？؟" and not any('"%s"' % q in p["step"] for p in steps)]
                if gone:
                    problems.append("BY HAND %s: the layer asked %s and the plan no longer does. Take the field out of the gate and the tool "
                                    "too, or put it back into the plan" % (name, ", ".join('"%s"' % q for q in gone)))
                filled.add(key)
                steps += [p for p in before if str(p.get("step", "")) not in made]  # written by hand: stays
                part("slots")[key] = steps + [keep]  # the template's own step stays: its tool and commit phrase live there
    for repeat in plan.get("repeats", []):
        scenario = next((a.get("scenario") for a in plan.get("actions", []) if a["tool"] == repeat["action"]), "")
        if repeat["handling"] != "second":
            marked = objects(layer, "scenarios").get(scenario) or {}
            if marked.pop("repeat_once", None) and not set(marked) - {"_merge"}:
                del layer["scenarios"][scenario]  # an earlier plan said "second": nothing else of it is left
            if not layer.get("scenarios", True):
                del layer["scenarios"]
            continue
        native, platform = contract.action(repeat["action"])
        after = repeat.get("after") or next((str(f) for f in listed(platform.get("produces"))), "")
        before = objects(layer, "scenarios").get(scenario) or {}
        if contract.second(repeat["action"]) and not before.get("repeat_once"):
            continue  # the template brings it; check compares it with the plan
        why = second_blocked(contract, scenario, native, platform, after)
        if why:
            problems.append("%s cannot run a second time: %s. Choose list or message" % (repeat["action"], why))
            continue
        old = before.get("repeat_once") or {}
        part("scenarios")[scenario] = {**(before or {"_merge": True}), "repeat_once": {
            **old, "after": after, "shared": repeat["shared"], "subject": repeat["subject"], "applies_when": repeat["applies_when"],
            "step": repeat["step"], "third": {"role": "relay", **objects_or_plain(old.get("third")), "say": repeat["third_say"]}}}
    return layer, problems


def second_blocked(contract, scenario, native, platform, after):
    """Why the install would leave `repeat_once` out without a word. "" when it builds the second record."""
    tool = native.get("target") or next((n for n, d in contract.platform.items() if d is platform), "")
    phases = [p for p in listed((contract.scenarios.get(scenario) or {}).get("phases")) if isinstance(p, dict)]
    if scenario not in contract.scenarios:
        return "the scenario %s is not in the contract" % scenario
    if not platform or platform.get("enabled") is False:
        return "the action is off in this agent (requests go to the team instead)"
    if after not in map(str, listed(platform.get("produces"))):
        return "the action brings no fact that says it is done"
    if tool not in [p.get("tool") for p in phases]:
        return "no step of %s names %s in \"tool\"" % (scenario, tool)
    return ""


def objects_lists(value):
    return {k: v for k, v in value.items() if isinstance(v, list)} if isinstance(value, dict) else {}


# ---------------------------------------------------------------- walk

def kinds_of(plan):
    return {a["tool"]: a.get("kind", "action") for a in plan.get("actions", [])}


def walk(dialog, plan, contract, show=False):
    """The dialog through the contract: what is remembered after each line. Returns findings."""
    out, known, done = [], dict.fromkeys(plan.get("given", {}), "given"), {}
    kinds = kinds_of(plan)
    signals = {n: d for n, d in contract.fields.items() if d.get("clears")}
    for i, row in enumerate(dialog["rows"]):
        before = dict(known)
        note = []
        call = next((c for c in dialog["calls"] if c["at"] == i), None)
        if call:
            mapping = field_map(plan, contract, call["tool"])
            native, platform = contract.action(call["tool"])
            facts = [str(p) for p in listed(platform.get("produces"))]
            values = {}
            for arg, value in call["args"].items():
                name = mapping.get(arg, SAME_AS.get(arg, arg))
                values[name] = (values[name] + " " + value) if name in values and arg.startswith("last") else value
            record = contract.second(call["tool"])
            if record and known.get(record.get("after")):  # the first one is closed: the platform files this call under the second
                if known.get(record.get("after_second")) and any(known.get(record["fields"].get(n, n)) not in (None, v)
                                                                 for n, v in values.items()):
                    out.append(("RED", "%s: a third %s. One call takes two; the third request goes to the team" % (call["row"], call["tool"])))
                    note.append("THIRD REQUEST")
                    values = {}
                values = {record["fields"].get(n, n): v for n, v in values.items()}
                facts = [record["fields"].get(f, f) for f in facts]
                tool = next((n for n, d in contract.platform.items() if d is platform), "")
                platform = contract.platform.get(record["tools"].get(tool)) or platform
            again = done.get(call["tool"]) and not is_lookup(call["tool"], kinds)
            if again and any(before.get(n) not in (None, v) for n, v in values.items()):
                stale = [f for f in facts if known.get(f)]
                if stale and not record:
                    out.append(("RED", "%s: %s runs again while %s is still true from the first time: the agent gets the first "
                                       "result as the answer to the second request" % (call["row"], call["tool"], ", ".join(stale[:1]))))
                    note.append("STALE RESULT")
                elif not facts and platform.get("idempotency") == "once":
                    out.append(("RED", "%s: %s is sent once in a call and gives no result to clear: the second request is dropped"
                                % (call["row"], call["tool"])))
                    note.append("DROPPED")
            for name, value in values.items():
                if before.get(name) and before[name] != value and name in contract.fields and not RECORDER.match(call["tool"]):
                    note.append("%s: %s -> %s" % (name, before[name], value))
            known.update(values)
            if platform and not RECORDER.match(call["tool"]):
                gate = platform.get("entry_gate")
                collected = [n for n in listed(platform.get("consumes_required"))
                             if (contract.fields.get(str(n)) or {}).get("kind") == "collected" and not known.get(str(n))]
                lack = list(dict.fromkeys(collected + (contract.missing(gate, known) if gate else [])))
                if lack:
                    out += [("GATE", (call["tool"], name, call["row"])) for name in lack]
                    note.append("GATE CLOSED")
                if facts and not call["failed"]:
                    known[facts[0]] = "true"
                done[call["tool"]] = done.get(call["tool"], 0) + 1
        elif row["who"] == "agent" and any(done.values()):
            for name, data in signals.items():
                quoted = re.search(r"\"(.+?)\"", data.get("description", ""))
                if quoted and plain(quoted.group(1))[:40] == plain(row["text"])[:40]:
                    for field in data["clears"]:
                        known.pop(field, None)
                    note.append("%s clears %s" % (name, ", ".join(data["clears"])))
        if show:
            now = ", ".join("%s=%s" % (k, v) for k, v in known.items() if before.get(k) != v)
            print("%-10s %-11s %-58s %s%s" % (row["id"], row["who"], (row["text"] or row["hidden"])[:58].replace("\n", " "),
                                              ("+ " + now) if now else "", (" | " + "; ".join(note)) if note else ""))
    return out


# ---------------------------------------------------------------- check

def unread_keys(layer):
    """Keys of the layer that the install does not read: the account believes in a rule that is not there."""
    out, top = [], READ["top"].split()
    for key, value in (layer or {}).items():
        if key.startswith("_") or key in top or not isinstance(value, (dict, list)) or not value:
            continue
        first = value[0] if isinstance(value, list) else value
        if not (isinstance(first, dict) and isinstance(first.get("enabled_when"), dict)):
            out.append('%s (an object here is read only as [{"enabled_when": {}, "value": ...}])' % key)
    for name, scenario in objects(layer, "scenarios").items():
        out += ["scenarios.%s.%s" % (name, k) for k in scenario if not k.startswith("_") and k not in READ["scenario"].split()]
        for part in ("phases", "guards"):
            for i, item in enumerate(listed(scenario.get(part))):
                if isinstance(item, dict):
                    out += ["scenarios.%s.%s[%d].%s" % (name, part, i, k) for k in item
                            if not k.startswith("_") and k not in READ[part].split()]
    return out


def texts_of(texts, scenario):
    """The text of a scenario. The platform files it under its canvas name, with the ID of the contract in "key"."""
    value = (texts or {}).get(scenario) or next(
        (v for v in (texts or {}).values() if isinstance(v, dict) and v.get("key") == scenario), None)
    if isinstance(value, dict):
        return "\n".join(str(v) for v in value.values() if isinstance(v, str))
    return str(value or "")


def setting(settings, name):
    """The value of a setting in any answer that holds it: {name: value}, an attribute, a list of attributes. None: not there."""
    if isinstance(settings, dict):
        if name in settings:
            return settings[name]
        if settings.get("idn") == name:
            return settings.get("value")
    for item in settings.values() if isinstance(settings, dict) else settings if isinstance(settings, list) else []:
        found = setting(item, name)
        if found is not None:
            return found
    return None


def days_in(dialogs, plan, contract):
    """[(scenario, caller lines that name a day, is it used there)]. It is used where the next action takes it; said in another
    scenario before, it only passes through. No action after it: where it is said. "": no scenario of the contract fits."""
    pairs, home = [], {a["tool"]: a.get("scenario") for a in plan.get("actions", []) if a.get("kind") == "action"}
    for dialog in dialogs or []:
        for i, row in enumerate(dialog["rows"]):
            word = DAY.search(row["text"]) if row["who"] == "caller" else None
            if word:
                here = [n for n in (scenario_at(dialog, i),) if n in contract.scenarios]
                then = [n for n in (home.get(c["tool"]) for c in dialog["calls"] if c["at"] > i) if n in contract.scenarios][:1]
                place = "%s \"%s\"" % (row["id"], word.group(1))
                pairs += [((then or here or [""])[0], place, True)] + [(n, place, False) for n in here if then and n not in then]
    used = grouped((n, place) for n, place, yes in pairs if yes)
    passed = grouped((n, place) for n, place, yes in pairs if not yes and n not in dict(used))
    return [(n, rows, True) for n, rows in used] + [(n, rows, False) for n, rows in passed]


def settings_of(settings):
    """{name: value}, whatever form the settings were saved in; what was not given stays out."""
    return {caller_number.SWITCH: setting(settings, caller_number.SWITCH)} if settings else {}


def check_days(dialogs, plan, contract, texts, settings, red, look):
    """A caller names a day: is the calendar computed, does it reach the model, does a rule say what to do with it?"""
    days = days_in(dialogs, plan, contract)
    if not days:
        return
    how = "known-steps.md, \"A day or a time\""
    value = None if settings is None else setting(settings, CALENDAR)
    if settings is None:
        look("callers name a day (%s): read %s and give it with --settings" % (days[0][1], CALENDAR))
    elif str(value).strip().lower() != "true":
        red("callers name a day (%s) and the calendar is not computed: %s is %s. The model has no dates and asks for them (%s)"
            % (days[0][1], CALENDAR, "missing or empty" if value in (None, "") else value, how))
    for name, rows, used in days:
        if not name:
            look("a day is named in %s, and no scenario of the contract belongs to that line: check the calendar there by hand" % rows)
            continue
        blocks = contract.blocks_of(name)
        if not used:
            if blocks is not None and "calendar" not in blocks:
                look("%s: a day is said there (%s) and its layout has no block \"calendar\". Right only when the agent goes on to the "
                     "next scenario without a question about the day" % (name, rows))
            continue
        if blocks is not None and "calendar" not in blocks:
            red("%s: callers name a day there (%s) and its layout has no block \"calendar\" (%s)" % (name, rows, how))
        steps = json.dumps(contract.scenarios[name].get("phases") or [], ensure_ascii=False)
        rules = json.dumps([contract.data.get(k) for k in ("standing_rules", "standing_rules_lean")], ensure_ascii=False)
        if not DAY_RULE.search(steps + rules + texts_of(texts, name)):
            red("%s: callers name a day there (%s) and no step says what to do with a weekday or a rough day (%s)" % (name, rows, how))


# an order to speak first, as it stands in the description of a tool or in a general rule
SPEAK_FIRST = re.compile(r"\bFIRST say\b|\bsay (?:its|your|the) commit phrase\b|\btogether with (?:its|the) commit phrase\b|NO SILENCE BEFORE A TOOL|"
                         r"\bsay\b(?:\"[^\"]{0,300}\"|[^.\"]){0,160}\b(?:(?:and|then) call|in the same turn)\b", re.I)
QUIET = re.compile(r"^(record_|note_|tool_)", re.I)  # the agent goes on speaking: nobody waits for these
GENERAL_RULES = ("standing_rules", "global_rules", "turn_rules")


def waits_on_purpose(tool):
    """A tool that holds the agent's turn while the caller is silent: BLOCKING, and the contract says why no words come before it.
    The pause belongs to the caller, and the words come with the result. Every other tool needs words first."""
    tool = tool if isinstance(tool, dict) else {}
    commit = tool.get("commit") if isinstance(tool.get("commit"), dict) else {}
    return (tool.get("schema") or tool.get("default_schema") or {}).get("behavior") == "BLOCKING" and len(str(commit.get("silent") or "").split()) > 3


def without_words(contract, silent=()):
    """Tools that the model may call without a word: [(tool, scenarios)].

    A commit phrase in the contract is not enough: the model has to read the order to say it. It stands in the tool's own
    description, or in a general rule that the layout of the scenario really shows. A layout without the block of the rules, or a
    layer that took the rule out to save room, leaves the tool silent, although its phrase is still in the contract.
    """
    rules = json.dumps([contract.data.get(k) for k in ("standing_rules", "standing_rules_lean", "prompt_lean")], ensure_ascii=False)
    general = bool(re.search(r"NO SILENCE BEFORE A TOOL", rules))
    found = {}
    for scenario, data in contract.scenarios.items():
        blocks = contract.blocks_of(scenario)
        if general and (blocks is None or any(b in blocks for b in GENERAL_RULES[:2])):
            continue
        for name in dict.fromkeys(str(t) for t in contract.tools_of(scenario)):
            tool = contract.native.get(name) or {}
            if QUIET.match(name) or name in silent or not tool or waits_on_purpose(tool):
                continue
            target = contract.platform.get(tool.get("target") or "", {})
            if tool.get("target") and target.get("enabled") is not True:
                continue
            read = (tool.get("schema") or tool.get("default_schema") or {}).get("description")
            if not read:
                continue  # these files do not show what the model reads: the missing phrase is reported on its own
            read = read if isinstance(read, str) else json.dumps(read, ensure_ascii=False)  # one text per condition
            steps = " ".join(str(p.get("step", "")) for p in listed(data.get("phases")) if isinstance(p, dict) and p.get("native") == name)
            if not SPEAK_FIRST.search(read) and not SPEAK_FIRST.search(steps):
                found.setdefault(name, []).append(scenario)
    return list(found.items())


def check(plan, contract, dialogs, texts, report, layer, settings=None):
    out = []

    def red(text):
        out.append(("RED", text))

    def look(text):
        out.append(("LOOK", text))

    silent = [contract.real.get(a["tool"], a["tool"]) for a in plan.get("actions", []) if a.get("silent")]
    for name, places in without_words(contract, silent):
        red("%s may be called without a word (%s): neither its description nor a general rule that this layout shows orders the line first. "
            "A commit phrase alone is not read as an order (step-text.md, \"Words before every tool\")" % (name, ", ".join(places)))
    left = undecided(plan)
    if left:
        red("the plan is not decided: %s" % ", ".join(left[:8]))
    start = plan.get("start", "")
    if start and not start.startswith("<") and contract.data.get("initial_scenario") != start:
        red("the agent starts in %s, the plan says %s" % (contract.data.get("initial_scenario"), start))
    disabled = [str(t) for t in listed(contract.data.get("disabled_tools"))]
    for action in plan.get("actions", []):
        native, platform = contract.action(action["tool"])
        name = next((n for n, d in contract.native.items() if d is native), action["tool"])
        if not native and not platform:
            red("%s: in the dialogs, not in the contract" % action["tool"])
            continue
        if name in disabled or native.get("target") in disabled:
            red("%s: disabled in this contract" % name)
        elif native.get("target") and not platform:
            red("%s: its target %s is not in the contract, so nothing runs" % (name, native["target"]))
        elif platform and platform.get("enabled") is not True:
            red("%s: not enabled in this contract, the platform never starts it" % name)
        if native and not action.get("silent"):
            for place, data in contract.scenarios.items():
                for order in [m.group(0) for p in listed(data.get("phases")) if isinstance(p, dict) and p.get("native") == name
                              for m in silences(str(p.get("step", "")))][:1]:
                    look("%s: the step of %s orders silence (\"%s\"). Fill its slot with the words before the call (step-text.md, "
                         "\"Words before every tool\")" % (name, place, order))
        if action["kind"] != "action":
            if native and not action.get("silent") and not (native.get("commit") or platform.get("commit") or {}).get("phrases"):
                look("%s: no commit phrase. Which step gives the words before the call? (step-text.md, \"Words before every tool\")" % name)
            continue
        scenario = action.get("scenario", "")
        if not native:
            red("%s: no native tool, so on a voice line the model cannot call it" % name)
        elif scenario in contract.scenarios and name not in contract.tools_of(scenario):
            red("%s: not offered in %s" % (name, scenario))
        elif scenario and not scenario.startswith("<") and scenario not in contract.scenarios:
            red("%s: no scenario %s in the contract" % (name, scenario))
        phrases = ((native.get("commit") or platform.get("commit") or {}).get("phrases")) or {}
        if native and not phrases and not action.get("silent"):
            red("%s: no commit phrase" % name)
        elif platform and platform.get("scope") != "global" and scenario in contract.scenarios and scenario not in listed(platform.get("scope")):
            red("%s: its scope does not hold %s, so the platform does not start it there" % (name, scenario))
        body = texts_of(texts, scenario)
        spoken = re.sub(r"[^\w]+", " ", body.lower())  # with what stands in brackets
        rendered = (contract.scenarios.get(scenario) or {}).get("render", "contract") in ("contract", "preview")
        if texts is not None and not body and scenario in contract.scenarios and rendered:
            red("%s: no text of %s in the texts file" % (name, scenario))
        parts = [max((plain(part) for part in re.split(r"\{.*?\}", str(p))), key=len) for p in phrases.values()]
        if body and any(parts) and not any(p and p[:25] in spoken for p in parts):
            red("%s: its commit phrase is not in the text of %s, so nothing tells the model when to call it" % (name, scenario))
        needs, gated = contract.needs(platform), set()
        for gate in contract.gates:
            gated.update(contract.closure(gate))
        for field in [f for f in plan.get("fields", []) if f["action"] == action["tool"]]:
            data = contract.fields.get(field["name"])
            label = "%s (%s)" % (field["name"], field["level"])
            if data is None:
                red("%s: not a field of the contract" % label)
                continue
            signal = (field.get("only_when") or {}).get("signal")
            if field["level"] == "required" and contract.runs_without(platform, field["name"], signal):
                red("%s: %s can run without it, no gate needs it" % (label, name))
            elif field["level"] == "required" and data.get("requirement") == "soft":
                red("%s: a refusal opens the gate of %s (requirement: soft, needed: hard)" % (label, name))
            if field["level"] == "asked" and field["name"] not in gated:
                red("%s: in no gate, so nothing reminds the model to ask and it will be skipped" % label)
            if field["level"] == "asked" and field["name"] in map(str, listed(platform.get("consumes_required"))):
                red("%s: it stands in consumes_required of %s, which takes no refusal; leave it to the gate" % (label, name))
            elif field["level"] == "asked" and field["name"] in needs and data.get("requirement") not in ("soft",):
                red("%s: %s waits for it, and a refusal does not open the gate (requirement: %s, needed: soft)"
                    % (label, name, data.get("requirement")))
            if field["level"] == "optional" and field["name"] in needs:
                red("%s: blocks %s" % (label, name))
            ways = [t for t, d in contract.native.items() if field["name"] in objects_or_plain(d.get("fields")).values()
                    or d.get("field") == field["name"]]
            if data.get("kind") != "collected":
                red("%s: kind is %s; a value the caller says is \"collected\"" % (label, data.get("kind")))
            elif not ways:
                red("%s: no tool takes it, so a value said on the phone does not reach the contract" % label)
            question = plain(field.get("question", ""))
            if body and question and field["level"] != "template" and question[:60] not in spoken:
                red("%s: its question is not in the text of %s" % (label, scenario))
        wall = [f["name"] for f in plan.get("fields", []) if f["action"] == action["tool"] and f["level"] == "required"]
        if len(wall) > 4:
            look("%s: %d required fields (%s). Each one costs callers" % (name, len(wall), ", ".join(wall)))
    decided, kinds = {r["action"]: r for r in plan.get("repeats", [])}, kinds_of(plan)
    calls = [(d, c) for d in dialogs or [] for c in d["calls"] if not c["tool"].startswith("(")]
    if dialogs and not calls:
        red("no dialog has a Tool call row, so nothing was compared")
    for tool, rows in grouped((c["tool"], c["row"]) for _, c in calls):
        if tool.startswith("["):
            red("%s is not a tool (%s): write the real name" % (tool, rows))
        elif tool in kinds:
            continue  # looked at above
        elif not any(contract.action(tool)):
            red("no tool %s in the contract (%s)" % (tool, rows))
        elif not RECORDER.match(tool):
            red("%s is called in the dialogs (%s) and not in the plan: the plan is older than the dialogs" % (tool, rows))
    names = {f["name"] for f in plan.get("fields", [])} | set(contract.fields)
    for (tool, name), rows in grouped(((c["tool"], n), c["row"]) for _, c in calls if kinds.get(c["tool"]) == "action"
                                      for n in (field_map(plan, contract, c["tool"]).get(a, SAME_AS.get(a, a)) for a in c["args"])):
        if name not in names:
            red("%s gives %s in the dialogs (%s) and the plan has no such field" % (tool, name, rows))
    for field in [f for f in plan.get("fields", []) if f.get("only_when") and f["level"] in ("required", "asked")]:
        without = [(field["name"], c["row"]) for _, c in calls if c["tool"] == field["action"] and field["name"] not in {
            field_map(plan, contract, c["tool"]).get(a, SAME_AS.get(a, a)) for a in c["args"]}]
        for name, rows in grouped(without):
            look("%s is not given in %s: right only if %s is not true there" % (name, rows, field["only_when"]["signal"]))
    clashes = {}  # action -> the fields that get two values in some dialog, whatever the plan says
    for dialog in dialogs or []:
        for repeat in repeats_of(dialog, kinds):
            mapped = field_map(plan, contract, repeat["tool"])
            clashes.setdefault(repeat["tool"], []).extend(mapped.get(a, SAME_AS.get(a, a)) for a in repeat["clash"])
            if repeat["tool"] not in decided:
                red("%s: %s runs twice with other data and the plan has no decision for it" % (dialog["id"], repeat["tool"]))
    for repeat in decided.values():
        record = contract.second(repeat["action"])
        scenario = next((a.get("scenario") for a in plan.get("actions", []) if a["tool"] == repeat["action"]), "")
        if repeat.get("handling") != "second":
            if (objects(layer, "scenarios").get(scenario) or {}).get("repeat_once"):
                red("%s: the plan says \"%s\" and the layer still marks %s with repeat_once, so the agent does it twice. Build the layer "
                    "again" % (repeat["action"], repeat.get("handling"), scenario))
            elif record:
                look("%s: the contract can already do a second one in the same call; \"%s\" gives the caller less"
                     % (repeat["action"], repeat.get("handling")))
            continue
        native, platform = contract.action(repeat["action"])
        if not record:
            after = repeat.get("after") or next((str(f) for f in listed(platform.get("produces"))), "")
            red("%s: the installed contract holds no second %s: %s" % (repeat["action"], repeat["unit"], second_blocked(
                contract, scenario, native, platform, after) or "repeat_once is not in the layer, or the agent's version is older than it"))
            continue
        own = objects_or_plain(record.get("fields"))
        differs = list(dict.fromkeys([*(repeat.get("differs") or repeat["subject"]), *clashes.get(repeat["action"], [])]))
        lack = [n for n in differs if n in contract.fields and n not in own]
        if lack:
            red("%s: %s of the second %s goes into the first one's place. Take it out of \"shared\", or name it in the \"collects\" "
                "of the scenario" % (repeat["action"], ", ".join(lack), repeat["unit"]))
        asked = [n for n in repeat["shared"] if n in own]
        if asked:
            look("%s: %s is asked again for the second %s, although the plan shares it" % (repeat["action"], ", ".join(asked), repeat["unit"]))
        anew = [n for n in own if n not in {*asked, *differs, *repeat["subject"], str(platform.get("consent_field"))}
                and (contract.fields.get(n) or {}).get("kind", "collected") == "collected"
                and not (contract.fields.get(n) or {}).get("compute") and not WHEN.search(n)]
        if anew:
            look("%s: the second %s takes %s anew. What belongs to the call (a confirmed phone number, the location) goes into \"shared\", "
                 "or the caller is asked twice" % (repeat["action"], repeat["unit"], ", ".join(anew)))
        if not set(repeat["subject"]) & set(map(str, listed(record.get("subject")))):
            red("%s: nothing says whose data it is (\"subject\"), so two %ss at the same time look like one" % (repeat["action"], repeat["unit"]))
    repeated = {str(f) for r in decided.values() for f in listed(contract.action(r["action"])[1].get("produces"))}
    for name, data in objects(layer, "fields").items():
        if repeated & set(map(str, listed(data.get("clears")))):
            red("the layer's signal %s forgets the result of a finished action. This reset failed on live calls: take it out and use "
                "\"second\" (repeating-actions.md)" % name)
    out += gate_lines([f for d in dialogs or [] for f in walk(d, plan, contract)])
    check_days(dialogs, plan, contract, texts, settings, red, look)
    silent = {a["tool"] for a in plan.get("actions", []) if a.get("silent")}
    for name, rows in wordless(dialogs, kinds):
        if name not in silent:
            red("%s is called without a word to the caller (%s): add an agent line before it (step-text.md, \"Words before every "
                "tool\")" % (name, rows))
    for name, rows in wordless(dialogs, kinds, True):
        look(NOTED % (name, rows))
    no_number = str(plan.get("no_caller_id") or "")
    out += caller_number.in_dialogs(dialogs, no_number)
    out += caller_number.in_contract({**contract.data, "_texts": None, "texts": texts, "layer": layer}, settings_of(settings), no_number)
    for number, rows in grouped((n, r["id"]) for d in dialogs or [] for r in d["rows"] for n in bad_phones(r)):
        red("%s is not a possible number (%s); use +1 650 555 01xx" % (number, rows))
    if report:
        texts_state = report.get("scenario_texts") or {}
        if report.get("installed") is not True:
            red("the install report does not say installed: true")
        for key, items in (("conflicts", texts_state.get("conflicts")), ("reference_conflicts", report.get("reference_conflicts")),
                           ("ignored_layer_keys", report.get("ignored_layer_keys"))):
            for item in listed(items):
                red("install report, %s: %s" % (key, item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)))
    for key in unread_keys(layer):
        red("the layer key %s is not read: its text never reaches the model" % key)
    if layer:
        out += parameters.check(layer, {**contract.data, "_texts": texts})
        out += speech_words.in_layer(layer)
        for name, value in named(plan).items():
            if objects_or_plain(layer.get("nouns")).get(name) != value:
                red("the parameter %s of the plan (%s) does not stand in \"nouns\" of the layer with this value" % (name, value))
    for name, scenario in objects(layer, "scenarios").items():
        if scenario.get("phases") and not name.startswith("_"):
            look("the layer replaces ALL steps of %s. Every template step you did not write again is gone; use \"slots\"" % name)
    own = json.dumps(layer, ensure_ascii=False) if layer else ""
    for name, field in objects(layer, "fields").items():
        for match in list(EMPTY.finditer(str(field.get("description", ""))))[:1]:
            red("%s: the description orders the value \"%s\". The platform takes this word for an empty answer and drops it, so a gate that waits "
                "for the field never opens. Write words that say it (\"has no insurance\"), or make it a yes/no field of its own" % (name, match.group(1)))
    for match in silences(own)[:5]:
        red("the layer orders silence (\"%s\"): a voice model says it aloud. Write what to say instead" % match.group(0))
    for said in dict.fromkeys(m.group(0).lower() for m in UNSAID.finditer(own)):
        look("the layer says \"%s\": what the caller must hear stands in the step word for word, or it is left out (step-text.md)" % said)
    marks = list(dict.fromkeys(re.findall(r"\[\[\s*([\w.]+)\s*\]\]", own)))
    if marks:
        look("placeholders in the layer (%s): search the finished instruction of the first call for \"[[\"; one that is still there "
             "reaches the model as it stands" % ", ".join(marks[:6]))
    for name, data in objects(layer, "fields").items():
        if re.search(r"\d(?:[\s.\-]*\d){5,}", json.dumps([data.get("ask"), data.get("description")])):
            red("%s: digits of an example in its text; a model reads them out or stores them" % name)
    used = {a.get("scenario") for a in plan.get("actions", [])}
    for name in contract.scenarios:
        body = texts_of(texts, name)
        if len(body) > SCENARIO_MAX and name in used:
            look("%s: %d characters; above %d the tail gets lost" % (name, len(body), SCENARIO_MAX))
        for phase in listed(contract.scenarios[name].get("phases")):
            step = str(phase.get("step", "")) if isinstance(phase, dict) else ""
            if len(step) > STEP_MAX:
                look("%s: a step of %d characters (\"%s...\"); split it" % (name, len(step), step[:40]))
    return list(dict.fromkeys(out))


def finish(findings, green=""):
    for level, text in findings:
        print("%-4s %s" % (level, text))
    red = sum(1 for level, _ in findings if level == "RED")
    print("%d RED, %d LOOK%s" % (red, len(findings) - red, "" if red else green))
    return 1 if red else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("read", "layer", "check", "walk"))
    parser.add_argument("file", help="dialogs.json for read, plan.json for the others")
    for name in ("contract", "dialogs", "texts", "report", "layer", "settings", "dialog"):
        parser.add_argument("--" + name)
    parser.add_argument("-o", "--out")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # a Windows console may not know every letter of a dialog
    contract = Contract(load_object(args.contract, "a contract", "scenarios", "native_tools", "platform_tools"))
    live = load(args.layer) or {}
    if not isinstance(live, dict):
        sys.exit("%s does not hold a layer" % args.layer)
    if args.command == "read":
        plan, notes = read(parse_dialogs(load(args.file)), contract, live)
        worksheet(plan, notes)
        result, code = plan, 0
    else:
        if not args.contract:
            parser.error("--contract is needed")
        plan = load_object(args.file, "a plan", "actions")
        errors = plan_errors(plan)
        if errors:
            sys.exit("The plan has mistakes, nothing was done:\n  " + "\n  ".join(errors))
        contract.real = {a["tool"]: a["real"] for a in plan.get("actions", []) if a.get("real")}
        dialogs = parse_dialogs(load(args.dialogs)) if args.dialogs else None
        if args.command == "layer":
            result, problems = build_layer(plan, contract, live)
            if not args.layer:
                print("No --layer given: this file holds only the plan. If the agent already has a layer, writing this one deletes the old one.")
            print("\n".join(problems) or "Layer built, nothing left by hand.")
            code = 1 if any(not p.startswith("BY HAND") for p in problems) else 0
        elif args.command == "walk":
            found = []
            selected = case_id(args.dialog or "")
            if selected and selected not in [d["id"] for d in dialogs or parser.error("--dialogs is needed")]:
                sys.exit("No dialog %s. There are: %s" % (args.dialog, ", ".join(d["id"] for d in dialogs)))
            for dialog in dialogs or parser.error("--dialogs is needed"):
                if not selected or dialog["id"] == selected:
                    found += walk(dialog, plan, contract, show=True)
            return finish(gate_lines(found))
        else:
            if not dialogs:
                parser.error("--dialogs is needed")
            found = check(plan, contract, dialogs, load_object(args.texts, "the scenario texts", *contract.scenarios, *(
                str(s["canvas_idn"]) for s in contract.scenarios.values() if s.get("canvas_idn"))),
                          load_object(args.report, "an install report", "installed"), live, load_settings(args.settings))
            absent = [n for n in ("texts", "report", "layer") if not getattr(args, n)]
            unread = not args.settings and days_in(dialogs, plan, contract)  # check says it in a line of its own
            if absent:
                found.append(("LOOK", "not checked, because it was not given: %s. After an install give all three" % ", ".join(absent)))
            return finish(found, "" if absent or unread else ". The dialogs may run.")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=1)
        print("Written: %s" % args.out)
    return code


if __name__ == "__main__":
    sys.exit(main())

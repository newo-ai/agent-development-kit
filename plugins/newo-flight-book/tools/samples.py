#!/usr/bin/env python3
"""The library of samples: whole, working agents, one of which is the base of a new agent.

The harness chooses the base; the person is never asked to choose. The person is asked about the business.

  python3 samples.py list                                   the samples, by industry
  python3 samples.py questions restaurant                   what has to be known before the base can be chosen
  python3 samples.py pick contract/requirements.json        the one base, why, and what has to change in it
  python3 samples.py start restaurant/tables-by-link --why "<one line>"    copies the base into the project folder
  python3 samples.py connections                            the reservation and booking systems that are ready to connect
  python3 samples.py connect sevenrooms                     its project as a ZIP and its settings, into the project folder
                                                            (again after a change of contract/project_settings.json)
  python3 samples.py diff                                   what differs from the base, and the reason of each change
  python3 samples.py check                                  before every install: reasons, facts, words before every tool
  python3 samples.py update                                 is there a newer version of the base?
  python3 samples.py test [<sample folder>]                 the samples themselves (all of them without a folder)
  Another project folder than the current one: --dir projects/<business name>

contract/requirements.json: {"industry": "restaurant", "functions": {"table_booking": "link", ...}}; the names and the
values stand in library/functions.json. Files that "start" writes: contract/base.json (which sample, its version, the
facts to fill in, the changes with their reasons), contract/base/ (the sample as it was, never edited),
contract/layer.json, contract/settings.json, for a routing line contract/routing_directory.json, for a sample with a contract of
its own contract/industry.json, and with a connection that has settings of its own contract/project_settings.json (these you edit),
contract/voice.json (the sound behind the voice, for both voice connectors: update_connector_settings).

The dialogs change first, then the contract: every change in contract/base.json names the dialog or the requirement it
comes from. RED must be repaired before an install. The exit code is 0 only without a RED line.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
import sys
import zipfile

import caller_number
import chat_check
import interview_plan
import parameters
import sound
import speech_words
from contract_forge import waits_on_purpose

LIBRARY = pathlib.Path(__file__).resolve().parent / "library"  # beside the tools: every way to install the harness brings it along
FILES = ("layer.json", "settings.json", "routing_directory.json", "industry.json")
INDUSTRY = "project_attributes_setting_cv2_industry_declaration"
REASON = re.compile(r"\b(SD[AU]-\d+|R-?\w*\d+)\b")
ROUTING = "project_attributes_setting_routing_directory"
WORDS_FIRST = re.compile(r"\bfirst say\b", re.I)
SILENT = re.compile(r"\b(silently|in silence|without (?:a word|saying)|say nothing(?! (?:of|about)))\b", re.I)
NEVER = re.compile(r"(never|not|n't|must not)\b[^.;:]{0,40}$", re.I)
CHAT_VERSION = "project_attributes_setting_scenario_channel_versions_enabled"
OPEN_FACT = re.compile(r"<[^<>\n]{2,80}>")
CALL = re.compile(r"^-> (\w+)\((.*)\)$")
ARGUMENT = re.compile(r'(\w+)=("[^"]*"|[^,]*)')


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def cards(library=LIBRARY):
    return [(p.parent, load(p)) for p in sorted(library.glob("*/*/sample.json"))]


def functions(industry, library=LIBRARY):
    known = load(library / "functions.json")["industries"]
    if industry not in known:
        sys.exit("No samples for the industry %r yet; there are: %s. Go the normal way: the common support template and the ready blocks "
                 "(nfb-sample-dialogs, nfb-contract-forge)." % (industry, ", ".join(sorted(known))))
    return known[industry]["functions"]


def over(base, part):
    """One contract over another, the way the platform lays them: an object goes into an object, null takes a part out."""
    if not isinstance(base, dict) or not isinstance(part, dict):
        return part
    out = dict(base)
    for key, value in part.items():
        if value is None:
            out.pop(key, None)
        else:
            out[key] = over(out.get(key), value)
    return out


def whole(contract):
    """What a sample itself says: its layer, or the layer over a whole contract of its own (industry.json)."""
    layer = load(contract / "layer.json")
    return over(load(contract / "industry.json"), layer) if (contract / "industry.json").exists() else layer


# ---------------------------------------------------------------- choose

def match(rule, wanted, offered):
    if wanted == offered:
        return 1.0
    return 0.5 if any(set(pair) == {wanted, offered} for pair in rule.get("near", [])) else 0.0


def choose(needs, library=LIBRARY):
    """(folder, card, fit 0..1, [(function, wanted, offered)]) of the closest sample."""
    industry = needs.get("industry")
    rules, wanted = functions(industry, library), needs.get("functions") or {}
    for name, value in wanted.items():
        if name not in rules:
            sys.exit("Unknown function %r; known: %s" % (name, ", ".join(rules)))
        if value not in rules[name]["values"]:
            sys.exit("Unknown value %r of %s; known: %s" % (value, name, ", ".join(rules[name]["values"])))
    if not wanted:
        sys.exit("No function is known yet: samples.py questions %s" % industry)
    best = None
    for folder, card in cards(library):
        if card["industry"] != industry:
            continue
        has = card["functions"]
        total = sum(rules[n]["weight"] for n in wanted)
        fit = sum(rules[n]["weight"] * match(rules[n], v, has.get(n)) for n, v in wanted.items()) / total
        differs = [(n, v, has.get(n)) for n, v in sorted(wanted.items(), key=lambda x: -rules[x[0]]["weight"]) if v != has.get(n)]
        rank = (round(fit, 4), bool(card.get("popular")), card["id"])
        if best is None or rank > best[0]:
            best = (rank, folder, card, fit, differs)
    if best is None:
        sys.exit("No sample for %s yet: the common support template is the base." % industry)
    return best[1:]


def pick(path):
    needs = load(path)
    folder, card, fit, differs = choose(needs)
    rules, wanted = functions(needs["industry"]), needs["functions"]
    main = max(rules, key=lambda n: rules[n]["weight"])
    same = [n for n, v in wanted.items() if v == card["functions"].get(n)]
    print("BASE %s, version %s, fit %d%%" % (card["id"], card["version"], round(fit * 100)))
    print("     %s" % card["title"])
    print("WHY  the same: %s" % (", ".join("%s = %s" % (n, wanted[n]) for n in same) or "nothing"))
    for name, want, has in differs:
        print("TO CHANGE  %s: the client needs %r, the base has %r. Dialogs: %s" % (
            name, want, has, ", ".join(d["id"] for d in card["dialogs"] if name in d["functions"]) or "new ones"))
    for name, rule in rules.items():
        if name not in wanted and rule.get("ask"):
            print("NOT KNOWN YET  %s: %s" % (name, rule["ask"]))
    if main not in wanted:
        print("LOOK the main function (%s) is not known: ask before you start" % main)
    elif match(rules[main], wanted[main], card["functions"].get(main)) < 1:
        print("LOOK the main function differs (%s): its dialogs are written anew, the rest of the base stays" % main)
    print("\nDo not ask the person to choose. Say in one sentence which base you took and why, then:")
    print('samples.py start %s --why "<that sentence>"' % card["id"])
    return 0


# ---------------------------------------------------------------- the project

def leaves(data, path=""):
    """{path: value}; a list is one value, except a list of things that carry an id."""
    out = {}
    if isinstance(data, dict) and data:
        for key, value in data.items():
            if not str(key).startswith("_") or key == "_merge":
                out.update(leaves(value, "%s.%s" % (path, key) if path else str(key)))
    elif isinstance(data, list) and data and all(isinstance(x, dict) and "id" in x for x in data):
        for item in data:
            out.update(leaves({k: v for k, v in item.items() if k != "id"} or {"": ""}, "%s.%s" % (path, item["id"])))
    elif isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        for number, item in enumerate(data, 1):
            out["%s[%d]" % (path, number)] = item
    else:
        out[path] = data
    return out


def changed(folder):
    """[(path, before, now)] over all contract files; the path begins with the file for everything but the layer."""
    out = []
    for name in FILES:
        before, now = folder / "base" / name, folder / name
        if not before.exists() and not now.exists():
            continue
        head = "" if name == "layer.json" else name[:-5] + "."
        a, b = (leaves(load(f) or {"_": ""}) if f.exists() else {} for f in (before, now))
        out += [(head + k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) or (k in a) != (k in b)]
    return out


def under(path, prefix):
    return path == prefix or path.startswith((prefix + ".", prefix + "["))


def project(folder):
    base = pathlib.Path(folder) / "contract" / "base.json"
    if not base.exists():
        sys.exit("No contract/base.json here: samples.py start <sample> first, or give the project folder with --dir.")
    return base.parent, load(base)


def start(name, why, folder):
    source = LIBRARY / name
    if not (source / "sample.json").exists():
        sys.exit("No such sample: %s. samples.py list" % name)
    card, target = load(source / "sample.json"), pathlib.Path(folder) / "contract"
    if (target / "base.json").exists() or (target / "layer.json").exists():
        sys.exit("This project has a contract already (%s). Nothing was written." % target)
    for file in FILES:
        if (source / "contract" / file).exists():
            (target / "base").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(source / "contract" / file), str(target / "base" / file))
            shutil.copyfile(str(source / "contract" / file), str(target / file))
    layer = load(target / "layer.json")
    save(target / "layer.json", {"_sample": "%s %s" % (card["id"], card["version"]), **layer})  # the installed contract says where it comes from
    save(target / "voice.json", card["voice"])
    shutil.copyfile(str(source / "dialogs.md"), str(target / "base" / "dialogs.md"))
    save(target / "base.json", {
        "sample": card["id"], "version": card["version"], "why": why, "taken": datetime.date.today().isoformat(),
        "sample_names": card.get("sample_names", []),
        "facts": {path: {"question": ask, "value_from": ""} for path, ask in card.get("facts", {}).items()},
        **({"no_text_run": card["no_text_run"]} if card.get("no_text_run") else {}), "changes": []})
    print("Base: %s, version %s, in %s" % (card["id"], card["version"], target))
    print("Next: 1. the dialogs: take contract/base/dialogs.md as the first draft, change them to the requirements and the real calls.")
    print("      2. the facts of the business (%d) in the files; where each comes from goes into base.json, value_from." % len(card.get("facts", {})))
    print("      3. only then the contract: a change for every dialog that differs, each with its line in base.json, changes:")
    print('         {"path": "native_tools.send_link", "because": "SDU-04", "what": "<one line>"}')
    print("      4. samples.py check")
    if card.get("connection"):
        print("      This sample works only with its connection: samples.py connect %s" % card["connection"])
    if "chat" in card.get("channels", []):
        print("      With a web chat for customers: the (T) dialogs and the chat side of the layer are in the base. Without one: leave the (T) dialogs out, and %s is False" % CHAT_VERSION)
    elif card.get("connection"):
        print("      It is for calls only, and there is no chat form of it: %s stays False" % CHAT_VERSION)
    else:
        print("      This sample has NO chat side. A web chat for customers: write the (T) dialogs and the chat side yourself (nfb-sample-dialogs/references/templates-chat.md)")
    if card.get("layout_note"):
        print("      5. the length of the instructions: %s" % card["layout_note"])
    elif card.get("layout") == "long":
        print("      5. the instructions of this sample are not shortened yet: do it while you adapt it, before the first test (layouts.md of nfb-health-check)")
    return 0


def connections():
    for path in sorted((LIBRARY / "connections").glob("*/connection.json")):
        card = load(path)
        print("%s, version %s, for %s\n     simulator: %s. Real system, proven so far: %s" % (
            path.parent.name, card["version"], ", ".join(card["for_samples"]), ", ".join(card["proven"]["simulator"]),
            ", ".join(card["proven"]["real system"]) or "nothing yet, say so"))
    return 0


def project_attributes(card, values):
    """The file attributes.yaml of a project. An import brings the project's settings back to this file, so the values of the
    business travel in it. Each text is written as JSON, which is YAML too."""
    lines = ["attributes:"]
    for idn, one in card["project_settings"].items():
        value = values[idn] if isinstance(values[idn], str) else json.dumps(values[idn], ensure_ascii=False)
        lines += ["  - idn: " + idn, "    value: " + json.dumps(value, ensure_ascii=False), "    title: " + json.dumps(one["title"], ensure_ascii=False), "    description: null",
                  "    group: " + json.dumps(card.get("project_group", ""), ensure_ascii=False), "    is_hidden: false", "    possible_values: []", "    value_type: string"]
    return "\n".join(lines) + "\n"


def pack(source, target, more=()):
    """A project folder as the ZIP that the platform imports, the files at its top."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(str(target), "w", zipfile.ZIP_DEFLATED) as out:
        for path in sorted(p for p in source.rglob("*") if p.is_file() and not p.name.startswith(".")):
            out.write(str(path), path.relative_to(source).as_posix())
        for name, text in dict(more).items():
            out.writestr(name, text)


def connect(name, folder):
    source = LIBRARY / "connections" / name
    if not (source / "connection.json").exists():
        sys.exit("No such connection: %s. samples.py connections" % name)
    card, target = load(source / "connection.json"), pathlib.Path(folder)
    contract, base = project(folder)
    if base["sample"] not in card["for_samples"]:
        sys.exit("%s works with %s; the base here is %s" % (name, ", ".join(card["for_samples"]), base["sample"]))
    own, extra = card.get("project_settings"), {}
    if own:  # the settings that live in the project itself: the file of this project wins, a second "connect" packs it again
        mine = {k: v["value"] for k, v in own.items()}
        if (contract / "project_settings.json").exists():
            mine.update({k: v for k, v in load(contract / "project_settings.json").items() if k in own})
        save(contract / "project_settings.json", mine)
        extra["attributes.yaml"] = project_attributes(card, mine)
        print("Written: contract/project_settings.json, %d settings of the project itself; they are in the ZIP. After a change in this file: this command again" % len(mine))
    pack(source / "project", target / "connection" / (name + ".zip"), extra)
    shutil.copyfile(str(source / "connection.json"), str(target / "connection" / "connection.json"))
    mine = load(contract / "settings.json")
    save(contract / "settings.json", {**mine, **{k: v for k, v in card["settings"].items() if k not in mine}})
    print("Written: connection/%s.zip, %d settings into contract/settings.json; the mode is %s" % (name, len(card["settings"]), card["mode"]["simulator"]))
    print("Next: fill in <...> in contract/settings.json%s, then %s" % (" and contract/project_settings.json" if own else "", source / "README.md"))
    if card["owner_types"]:
        print("The owner types these in the portal, never in the chat: %s" % ", ".join(card["owner_types"]))
    return 0


def wordless(layer):
    """Tools of a layer that may run before the agent has said anything: by voice, in a chat the phrase itself starts them."""
    out, layer = [], chat_check.side(layer, "voice")
    for name, tool in (layer.get("native_tools") or {}).items():
        if not isinstance(tool, dict):
            if name.startswith("record_") or tool is None:
                continue
        if waits_on_purpose(tool):
            continue
        text = ((tool or {}).get("schema") or (tool or {}).get("default_schema") or {}).get("description")
        commit = ((tool or {}).get("commit") or {}).get("phrases") if isinstance((tool or {}).get("commit"), dict) else None
        if name.startswith(("record_", "note_")) and not (commit or (text and WORDS_FIRST.search(text))):
            out.append("%s only notes something, and nothing says that words come first" % name)
        elif text and not WORDS_FIRST.search(text):
            out.append('%s: its description does not say "FIRST say ..., THEN call it"' % name)
        for hit in SILENT.finditer(text or ""):
            if not NEVER.search(text[:hit.start()]):
                out.append("%s: its description allows silence (%r)" % (name, hit.group(0)))
    for scenario, body in (layer.get("scenarios") or {}).items():
        for number, phase in enumerate((body or {}).get("phases") or [], 1):
            text = phase.get("step") or phase.get("ready") or ""
            for hit in SILENT.finditer(text):
                if not NEVER.search(text[:hit.start()]):
                    out.append("%s, step %d: allows silence (%r)" % (scenario, number, hit.group(0)))
    return out


def sheet_calls(rows):
    """Tool calls in the rows of the Sample Dialogs tab that no line of the agent stands before."""
    out, last, name = [], "", ""
    for row in rows:
        row = [str(x) for x in row] + [""] * 10
        if " · " in row[0]:
            name, last = row[0].split(" · ")[0], ""
        who = row[3].strip().lower()
        if who.startswith("tool call") and last != "agent":
            out.append("%s: %s starts without words of the agent before it" % (row[0] or name, row[4][:60] or "a tool"))
        if who:
            last = "agent" if who.startswith("agent") else who
    return out


def findings(folder):
    contract, base = project(folder)
    red, look = [], []
    layer = whole(contract)
    facts, changes = base.get("facts", {}), base.get("changes", [])
    for change in changes:
        if not REASON.search(str(change.get("because", ""))):
            red.append("%s: \"because\" names no dialog (SDU-04) and no requirement (R-12)" % change.get("path"))
    diff = changed(contract)
    for path, _, _ in diff:
        if not any(under(path, f) for f in facts) and not any(under(path, str(c.get("path"))) for c in changes) and not path.startswith("settings."):
            red.append("%s differs from the base, and no dialog or requirement asks for it" % path)
    for change in changes:
        if not any(under(path, str(change.get("path"))) for path, _, _ in diff):
            look.append("%s stands in the changes, but is as in the base" % change.get("path"))
    for path, fact in facts.items():
        if not str(fact.get("value_from") or "").strip():
            red.append("fact not filled in: %s. %s" % (path, fact.get("question", "")))
    for name in FILES + ("project_settings.json",):
        if not (contract / name).exists():
            continue
        for path, value in leaves(load(contract / name)).items():
            text = json.dumps(value, ensure_ascii=False)
            if name.endswith("settings.json") and OPEN_FACT.search(text):
                red.append("%s %s still has %s" % (name, path, OPEN_FACT.search(text).group(0)))
            for left in sorted({n.lower(): n for n in base.get("sample_names", [])}.values()):
                if left.lower() in text.lower():
                    red.append("%s %s still names the fictional business of the sample (%s)" % (name, path, left))
    settings = load(contract / "settings.json") if (contract / "settings.json").exists() else {}
    if str(settings.get(CHAT_VERSION)).lower() == "true" and not chat_check.has_side(layer):
        red.append("%s is True, and the layer says nowhere what is different in a chat (nfb-contract-forge/references/voice-and-chat.md, part 2)" % CHAT_VERSION)
    for idn, value in account_settings(contract).items():
        if isinstance(value, str) and parameters.MARK.search(value):
            red.append("settings.json %s: %s is no number or no name in \"nouns\" of the layer" % (idn, parameters.MARK.search(value).group(0)))
    for level, line in parameters.check(layer):
        (red if level == "RED" else look).append("one parameter, one place: " + line)
    for level, line in caller_number.in_contract(layer, account_settings(contract)):
        (red if level == "RED" else look).append("the caller's number: " + line)
    own = load(contract / "project_settings.json") if (contract / "project_settings.json").exists() else {}
    if interview_plan.PLAN in own:
        for level, line in interview_plan.check(own[interview_plan.PLAN], own.get(interview_plan.TYPES, "")):
            (red if level == "RED" else look).append("the questions: " + line)
    card = LIBRARY / base["sample"] / "sample.json"
    needed = load(card).get("connection") if card.exists() else None
    zipped = contract.parent / "connection" / ("%s.zip" % needed)
    if needed and not zipped.exists():
        red.append("this sample works only with its connection: samples.py connect %s" % needed)
    elif needed and own and packed_values(zipped) != project_attributes(load(LIBRARY / "connections" / needed / "connection.json"), own):
        red.append("contract/project_settings.json was changed after the ZIP was made: samples.py connect %s" % needed)
    look += ["decide by state: " + line for _, line in speech_words.in_layer(layer)]
    red += ["words before every tool: " + line for line in wordless(layer)]
    dialogs = contract / "dialogs.json"
    if dialogs.exists():
        rows = load(dialogs)
        rows = rows.get("values", rows) if isinstance(rows, dict) else rows
        red += ["words before every tool: " + line for line in sheet_calls(rows)]
    if (contract / "routing_directory.json").exists():
        red += table_errors(load(contract / "routing_directory.json"))
    return red, look, diff


def check(folder):
    red, look, _ = findings(folder)
    for line in red:
        print("RED  " + line)
    for line in look:
        print("LOOK " + line)
    print("%d RED, %d LOOK" % (len(red), len(look)))
    return int(bool(red))


def packed_values(path):
    with zipfile.ZipFile(str(path)) as packed:
        return packed.read("attributes.yaml").decode("utf-8") if "attributes.yaml" in packed.namelist() else ""


def account_settings(contract):
    """{setting: value} that the account gets besides the layer: the switches, the routing table and a whole contract as one string."""
    path, table = contract / "settings.json", contract / "routing_directory.json"
    nouns = (load(contract / "layer.json").get("nouns") or {}) if (contract / "layer.json").exists() else {}
    out = {k: parameters.fill(v, nouns) if isinstance(v, str) else v for k, v in (load(path) if path.exists() else {}).items() if not k.startswith("_")}
    if table.exists():
        out[ROUTING] = json.dumps(load(table), ensure_ascii=False, separators=(",", ":"))
    if (contract / "industry.json").exists():
        out[INDUSTRY] = json.dumps(load(contract / "industry.json"), ensure_ascii=False, separators=(",", ":"))
    return out


def diff(folder):
    contract, base = project(folder)
    rows = changed(contract)
    print("Base %s, version %s: %s" % (base["sample"], base["version"], base.get("why")))
    for path, before, now in rows:
        reason = next((c.get("because") for c in base.get("changes", []) if under(path, str(c.get("path")))), None)
        reason = reason or ("a fact of the business" if any(under(path, f) for f in base.get("facts", {})) else "a setting" if path.startswith("settings.") else "NO REASON")
        kind = "added" if before is None else "removed" if now is None else "changed"
        print("%-8s %s  <- %s" % (kind, path, reason))
    print("%d differences" % len(rows))
    return 0


def update(folder):
    _, base = project(folder)
    path = LIBRARY / base["sample"] / "sample.json"
    if not path.exists():
        print("LOOK the sample %s is no longer in the library; the agent stays as it is" % base["sample"])
        return 0
    card = load(path)
    if card["version"] == base["version"]:
        print("The base is up to date: %s, version %s" % (base["sample"], base["version"]))
    else:
        print("LOOK the base %s has version %s, this agent was made from %s. What is new: %s" % (base["sample"], card["version"], base["version"], card.get("news", "see its dialogs.md")))
        print("     Nothing changes by itself. Recommend it when it repairs what this agent's tests or calls showed.")
    return 0


# ---------------------------------------------------------------- a routing table

def fits(rule, known):
    for key, want in rule["when"].items():
        if want != "*" and key in known and known[key] not in (want if isinstance(want, list) else [want]):
            return False
    return True


def route(table, known):
    """("to", destination) or ("ask", slot), read the way the platform reads the table."""
    intent = next((i for i in table["intents"] if i["id"] == known.get("intent")), {})
    if intent.get("policy") == "resolve_only":
        return "resolve", intent["id"]
    left, pending = [r for r in table["rules"] if fits(r, known)], []
    to = ""
    for rule in left:
        missing = [k for k, want in rule["when"].items() if k not in known and want != "*"]
        if not missing:
            to = rule["to"]
            break
        pending.append((rule["to"], missing))
    need = [k for target, missing in pending if target != to for k in missing]
    if to and not need:
        return "to", to
    order = ["intent"] + [s["id"] for s in table["slots"]]
    need = need or (pending[0][1] if pending else ["intent"])
    return "ask", next((s for s in order if s in need), "intent")


def table_errors(table):
    places = {d["id"]: d for d in table.get("destinations", [])}
    slots = {s["id"]: set(s.get("values", {})) for s in table.get("slots", [])}
    modes = {m["id"] for m in (table.get("schedule") or {}).get("modes", [])} | {(table.get("schedule") or {}).get("default")}
    intents = {i["id"] for i in table.get("intents", [])}
    out = []
    for number, rule in enumerate(table.get("rules", []), 1):
        if rule["to"] not in places:
            out.append("routing rule %d leads to an unknown destination %s" % (number, rule["to"]))
        for key, want in rule["when"].items():
            allowed = intents if key == "intent" else modes if key == "schedule" else slots.get(key)
            if allowed is None:
                out.append("routing rule %d asks for an unknown slot %s" % (number, key))
            elif want != "*" and not set(want if isinstance(want, list) else [want]) <= allowed:
                out.append("routing rule %d: unknown value of %s: %s" % (number, key, want))
    if not table.get("rules") or table["rules"][-1]["when"] != {"intent": "*"}:
        out.append("the last routing rule must be the catch-all {\"intent\": \"*\"}")
    for place in set(places) - {r["to"] for r in table.get("rules", [])}:
        out.append("no routing rule leads to %s" % place)
    if not table.get("hold_lines"):
        out.append("words before every tool: the routing table has no hold_lines")
    return out


# ---------------------------------------------------------------- the samples themselves

def parse(text):
    """[(id, functions, [line])] of a dialogs.md."""
    out = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head = block.split("\n", 1)[0]
        names = re.search(r"^Functions: (.*)$", block, re.M)
        lines = re.search(r"^```\n(.*?)^```", block, re.M | re.S)
        out.append((head.split(" · ")[0].strip(), [n.strip() for n in names[1].split(",")] if names else [], lines[1].strip().split("\n") if lines else []))
    return out


def arguments(text):
    return {k: v.strip().strip('"') for k, v in ARGUMENT.findall(text)}


def as_rows(dialogs, titles):
    """The dialogs of a sample in the form of the Sample Dialogs tab, as caller_number.py reads them."""
    who = {"A: ": "agent", "U: ": "caller"}
    return [{"id": i, "title": titles.get(i, ""), "rows": [{"id": "%s.%d" % (i, n), "who": who.get(line[:3], "note"), "text": line[3:]}
                                                         for n, line in enumerate(lines, 1)]} for i, _, lines in dialogs]


def sample_errors(folder, library=LIBRARY):
    card, red = load(folder / "sample.json"), []
    rules = functions(card["industry"], library)
    if card["id"] != "%s/%s" % (folder.parent.name, folder.name):
        red.append("the id is not the folder: %s" % card["id"])
    for key in ("title", "summary", "version", "good_for", "not_for", "status", "core", "voice", "sample_names", "facts", "dialogs"):
        if not card.get(key):
            red.append("sample.json: no %s" % key)
    if card.get("layout") not in ("short", "long"):
        red.append("sample.json: layout is short (every instruction within its limit, health check H49) or long (not shortened yet)")
    for name, rule in rules.items():
        if card["functions"].get(name) not in rule["values"]:
            red.append("sample.json: %s is %r" % (name, card["functions"].get(name)))
    if {k: (card.get("voice") or {}).get(k) for k in sound.settings(card["industry"])} != sound.settings(card["industry"]):
        red.append("sample.json: the voice is not the sound of the industry: %s" % json.dumps(sound.settings(card["industry"])))
    layer = whole(folder / "contract")
    if card.get("connection") and not (library / "connections" / card["connection"] / "connection.json").exists():
        red.append("sample.json: there is no connection %s" % card["connection"])
    red += ["words before every tool: " + line for line in wordless(layer)]
    red += ["decide by state: " + line for _, line in speech_words.in_layer(layer)]
    red += ["one parameter, one place: " + line for level, line in parameters.check(layer) if level == "RED"]
    red += ["the caller's number: " + line for level, line in caller_number.in_contract(layer, account_settings(folder / "contract"))]
    table = load(folder / "contract" / "routing_directory.json") if (folder / "contract" / "routing_directory.json").exists() else None
    if table:
        red += table_errors(table)
        red += ["a real-looking number: %s" % d["dial"] for d in table["destinations"] if d.get("dial") and not re.fullmatch(r"\+1\d{3}55501\d\d", d["dial"])]
    dialogs = parse((folder / "dialogs.md").read_text(encoding="utf-8"))
    red += ["the caller's number: " + line for level, line in caller_number.in_dialogs(as_rows(dialogs, {d["id"]: d["title"] for d in card["dialogs"]}))]
    if [(i, f) for i, f, _ in dialogs] != [(d["id"], d["functions"]) for d in card["dialogs"]]:
        red.append("dialogs.md and sample.json name different dialogs or functions")
    chat = ["chat" in card.get("channels", []), chat_check.has_side(layer), any(i.endswith("(T)") for i, _, _ in dialogs)]
    if len(set(chat)) > 1:
        red.append("the web chat is there only in part: %s" % ", ".join("%s %s" % (what, "yes" if there else "no") for what, there in zip(("card", "contract", "(T) dialogs"), chat)))
    waiting = {n for n, t in (layer.get("native_tools") or {}).items() if waits_on_purpose(t)}
    off = {n for n, t in (layer.get("native_tools") or {}).items() if t is None}
    for ident, _, lines in dialogs:
        known, expected = {}, None
        if "after_hours" in next((d["functions"] for d in card["dialogs"] if d["id"] == ident), []):
            known["schedule"] = "closed"
        for number, line in enumerate(lines):
            if not line.startswith(("A: ", "U: ", "-> ", "<- ", "[")):
                red.append("%s: a line with no speaker: %s" % (ident, line[:60]))
            call = CALL.match(line)
            if line.startswith("-> ") and not call:
                red.append("%s: a call that cannot be read: %s" % (ident, line[:60]))
            if line.startswith("<- ") and expected and table:
                kind, what = expected
                place = next((d for d in table["destinations"] if d["id"] == what), {})
                wanted = {"ask": "ask %s" % what, "resolve": "resolve", "to": ("transfer: " if place.get("dial") else "inform: ") + place.get("label", "")}[kind]
                if not line[3:].startswith(wanted):
                    red.append("%s: the table answers %r, the dialog says %r" % (ident, wanted, line[3:]))
                expected = None
            if not call:
                continue
            # a tool that waits through the caller's pause is silent, and so is the step that its answer asks for
            silent = call[1] in waiting or (number > 1 and lines[number - 1].startswith("<- ") and lines[number - 2].startswith(tuple("-> %s(" % w for w in waiting) or ("\0",)))
            if not silent and (number == 0 or not lines[number - 1].startswith("A: ")):
                red.append("%s: %s starts without words of the agent before it" % (ident, call[1]))
            if call[1] in off:
                red.append("%s: %s is switched off in the layer" % (ident, call[1]))
            if call[1] == "route_call" and table:
                known.update(arguments(call[2]))
                known.setdefault("schedule", "open")
                expected = route(table, known)
    used = {n for d in card["dialogs"] for n in d["functions"]}
    red += ["no dialog shows %s" % n for n, v in card["functions"].items() if v not in ("no", "none", "one", "same_as_table") and n not in used
            and n not in ("areas", "routing", "identification")]
    return red


def test(folder=None, library=LIBRARY):
    bad = 0
    for path, card in cards(library):
        if folder and path.resolve() != pathlib.Path(folder).resolve():
            continue
        red = sample_errors(path, library)
        bad += len(red)
        for line in red:
            print("RED  %s: %s" % (card["id"], line))
        if not red:
            print("ok   %s, version %s, %d dialogs" % (card["id"], card["version"], len(card["dialogs"])))
    return int(bool(bad))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("list", "questions", "pick", "start", "connections", "connect", "diff", "check", "update", "test"))
    parser.add_argument("what", nargs="?")
    parser.add_argument("--why", default="")
    parser.add_argument("--dir", default=".")
    a = parser.parse_args(argv)
    if a.command in ("questions", "pick", "start", "connect") and not a.what:
        parser.error("%s needs one more word" % a.command)
    if a.command == "list":
        for _, card in cards():
            print("%s, version %s (%s)\n     %s\n     %s" % (card["id"], card["version"], card["status"], card["title"], card["summary"]))
        return 0
    if a.command == "questions":
        for name, rule in functions(a.what).items():
            print("%s: %s\n     %s" % (name, rule.get("ask") or "(seen from the website or the calls)", "; ".join("%s%s" % (v, " = " + t if t else "") for v, t in rule["values"].items())))
        return 0
    if a.command == "pick":
        return pick(a.what)
    if a.command == "start":
        if not a.why:
            parser.error("start needs --why: one sentence, the same that the user reads")
        return start(a.what, a.why, a.dir)
    if a.command == "connections":
        return connections()
    if a.command == "connect":
        return connect(a.what, a.dir)
    if a.command == "test":
        return test(a.what)
    return {"diff": diff, "check": check, "update": update}[a.command](a.dir)


if __name__ == "__main__":
    sys.exit(main())

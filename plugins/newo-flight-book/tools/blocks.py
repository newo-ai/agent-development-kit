#!/usr/bin/env python3
"""Ready conversation blocks: the parts that almost every agent has, with their words, settings and tests.

The blocks stand in skills/nfb-contract-forge/blocks/blocks.json. You give the facts of the business, not the rules.

1. list
     python3 blocks.py list
2. pick    the blocks of this agent, with the facts that are still missing as <...>
     python3 blocks.py pick phone,message,emergency --channel voice --language English -o blocks.json
   --channel voice, chat or both. --all takes all of them. "one_question" and "emergency" are always in.
   Fill every <...> in the file; "" where the block says that empty is allowed. A phrase in a language that the block
   does not know: write it in the agent's language.
3. layer   puts them into the account layer, after contract_forge.py layer (or on the live layer of the agent)
     python3 blocks.py layer blocks.json --contract contract.json --layer layer.json -o layer.json
   The rules become one text of their own, "The usual moments", in every scenario; the template's own steps stay as they
   are. A second time replaces the first: nothing is there twice.
4. settings   what the blocks need switched on, as a list for update_attributes
     python3 blocks.py settings blocks.json --settings settings.json -o updates.json
5. tests   the blocks' own test conversations, for chat_run.py
     python3 blocks.py tests blocks.json -o cases_blocks.json
6. check   after the install: does every text the model reads hold them?
     python3 blocks.py check blocks.json --contract contract.json --settings settings.json

Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import pathlib
import re
import sys

from contract_forge import Contract, finish, listed, load, load_object, objects
from health_check import values

LIBRARY = pathlib.Path(__file__).resolve().parent.parent / "skills" / "nfb-contract-forge" / "blocks" / "blocks.json"
NAME, TITLE, MOST = "usual_moments", "# The usual moments", 3600  # characters
ALWAYS = ("one_question", "emergency")
OPEN = re.compile(r"<[^<>]*>")


def library():
    return json.loads(LIBRARY.read_text(encoding="utf-8"))


def pick(names, channel, language):
    """The file to fill in: facts and phrases of the chosen blocks."""
    known = library()
    unknown = [n for n in names if n not in known["order"]]
    if unknown:
        sys.exit("No block %s. There are: %s" % (", ".join(unknown), ", ".join(known["order"])))
    out = {"channel": channel, "language": language, "blocks": {}}
    for name in known["order"]:
        if name in names or name in ALWAYS:
            block = known[name]
            out["blocks"][name] = {
                "facts": {k: "<%s>" % v for k, v in block["needs"].items()},
                "phrases": {k: v.get(language) or "<in %s: %s>" % (language, v["English"]) for k, v in block.get("phrases", {}).items()}}
    if "message" in out["blocks"] and "phone" not in out["blocks"]:
        print("The message to the team needs a number: the block \"phone\" belongs to it.")
    return out


def undecided(chosen):
    return ["%s.%s: %s" % (name, key, value) for name, block in chosen["blocks"].items() for part in ("facts", "phrases")
            for key, value in block.get(part, {}).items() if OPEN.search(str(value))]


def facts_of(name, chosen):
    """What fills the {...} of a block; an empty fact leaves no trace in the text."""
    block = chosen["blocks"][name]
    facts = {**block.get("facts", {}), **block.get("phrases", {})}
    facts = {k: str(v).strip() for k, v in facts.items()}
    for key in block.get("phrases", {}):  # a phrase may name a fact
        facts[key] = fill(facts[key], facts)
    if name == "message":
        facts["about"] = ", with %s when it fits" % facts["about"].rstrip(".") if facts.get("about") else ""
        facts["answer"] = ", and that %s" % facts["answer"].rstrip(".") if facts.get("answer") else ""
    if name == "emergency":
        facts["crisis"] = " and %s" % facts["crisis"] if facts.get("crisis") else ""
    if name == "text_link":
        facts["spoken"] = "say the short address \"%s\" slowly, or " % facts["spoken"] if facts.get("spoken") else ""
    return facts


def fill(text, facts):
    return re.sub(r"\{(\w+)\}", lambda m: facts.get(m.group(1), m.group(0)), text)


def one_text(name, chosen, channel):
    block, facts = library()[name], facts_of(name, chosen)
    if name == "languages" and not facts.get("others"):
        return ""  # one language: the platform's own rule says it
    text = block.get(channel, "")
    text = block["voice"] if text == "same as voice" else text
    if name == "name_email" and facts.get("email_for"):
        text += block[channel + "_email"]
    return fill(text, facts)


def text_of(chosen):
    """The one text block of the account."""
    parts, channel = [], chosen["channel"]
    for name in chosen["blocks"]:
        if channel != "both":
            parts.append(one_text(name, chosen, channel))
            continue
        call, chat = one_text(name, chosen, "voice"), one_text(name, chosen, "chat")
        parts.append(call if call == chat else "On a phone call: %s\n  In a text chat: %s" % (call, chat) if call and chat else call or chat)
    return TITLE + "\n\n" + "\n".join("- " + p for p in parts if p)


def wrong_commit(chosen, contract):
    """An action that starts on the agent's words starts only on the words of the contract."""
    found, known = [], library()
    for name, block in chosen["blocks"].items():
        for key, tool in known[name].get("commit", {}).items() if chosen["channel"] != "chat" else ():
            commit = (contract.platform.get(tool) or {}).get("commit")
            phrases = commit.get("phrases") if isinstance(commit, dict) and isinstance(commit.get("phrases"), dict) else {}
            phrase = next((v for lang, v in phrases.items() if lang.casefold() == chosen["language"].casefold()), None)
            if not phrase or block.get("phrases", {}).get(key) != phrase:
                found.append("%s.%s needs the installed %s commit phrase for %s, word for word: %s" %
                             (name, key, tool, chosen["language"], phrase or "missing from the contract"))
    return found


def into_layer(chosen, contract, live):
    """The live layer with the blocks in it, and what a person has to look at."""
    left = undecided(chosen)
    if left:
        sys.exit("Still open:\n  " + "\n  ".join(left))
    layer, problems = json.loads(json.dumps(live or {})), []
    text = text_of(chosen)
    most = MOST * (2 if chosen["channel"] == "both" else 1)
    if len(text) > most:
        problems.append("The text of the blocks has %d characters, more than %d: shorten the facts" % (len(text), most))
    layer.setdefault("blocks", {})[NAME] = {"text": text}
    used = {str(contract.data.get("scenario_layouts", {}).get(s, "")) for s in contract.scenarios} - {""}
    layouts = {**objects(contract.data, "layouts")}
    for name in sorted(used or set(layouts)):
        layout = layouts.get(name)
        if not layout:
            problems.append("The layout %s is not in the contract" % name)
            continue
        own = objects(layer, "layouts").get(name) or {}
        rows = [b for b in (own.get("blocks") or layout["blocks"]) if b != NAME]
        rows.insert(rows.index("scenario_text") + 1 if "scenario_text" in rows else len(rows), NAME)
        layer.setdefault("layouts", {})[name] = {"_merge": True, **own, "blocks": rows}
    problems += wrong_commit(chosen, contract)
    return layer, problems


def wanted_settings(chosen, settings):
    """[(setting, old, new)] and what only a person can fill in."""
    known, change, ask = library(), [], []
    for name in chosen["blocks"]:
        block = known[name]
        if block.get("settings_for") == "voice" and chosen["channel"] == "chat":
            continue
        facts = facts_of(name, chosen)
        if name == "languages" and not facts.get("others"):
            continue
        fixed = {**block.get("settings", {}), **{fill(k, facts): fill(v, facts) for k, v in block.get("sets", {}).items()}}
        fixed.update({k: json.dumps([x.strip() for x in facts[v].split(",") if x.strip()], ensure_ascii=False) for k, v in block.get("list", {}).items()})
        for idn, value in fixed.items():
            if str(settings.get(idn)) != value:
                change.append((idn, settings.get(idn), value))
        for idn, why in block.get("not_with", {}).items():
            if str(settings.get(idn) or "").strip(' []{}"'):
                ask.append((name, idn, why))
        for idn, what in block.get("filled", {}).items():
            if not str(settings.get(idn) or "").strip(' []{}"'):
                ask.append((name, idn, what))
        for idn, value in block.get("contains", {}).items():
            value, old = fill(value, facts), str(settings.get(idn) or "")
            if value not in old:
                change.append((idn, old, (old + "\n" + value).strip()))
    return change, ask


def tests(chosen):
    known, cases = library(), []
    others = chosen["blocks"].get("languages", {}).get("facts", {}).get("others", "")
    for name, block in chosen["blocks"].items():
        facts = facts_of(name, chosen)
        for test in known[name]["tests"]:
            if (test.get("only") not in (None, chosen["channel"]) and chosen["channel"] != "both") or test.get("needs_other", "") not in others:
                continue
            sos = facts_of("emergency", chosen) if "{number}" in json.dumps(test) and "emergency" in chosen["blocks"] else {}
            words = {k: re.escape(v) for k, v in {**facts, **sos}.items()}
            cases.append({"id": test["id"], "title": test["title"], "tools": test.get("tools", []), "no_action": bool(test.get("no_action")), "alone": False,
                          "lines": [{"after": x["after"], "say": fill(x["say"], facts)} for x in test["lines"]],
                          "facts": {"name": "Jordan Ellis", "phone": "650 555 0142", "email": "jordan.ellis@example.com", "detail": test.get("detail", "It is about last week, nothing more.")},
                          "end": test.get("end", "No, that's all, thank you."), "expect": [fill(p, words) for p in test["expect"]],
                          "never": [fill(p, words) for p in test["never"]], "first": bool(test.get("first"))})
    return cases


def check(chosen, contract, settings):
    found = []
    want = text_of(chosen)
    have = (objects(contract.data, "blocks").get(NAME) or {}).get("text", "")
    if have != want:
        found.append(("RED", "the text of the blocks is %s in the installed contract" % ("another one" if have else "not")))
    for scenario, layout in (contract.data.get("scenario_layouts") or {}).items():
        if scenario in contract.scenarios and NAME not in listed((objects(contract.data, "layouts").get(str(layout)) or {}).get("blocks")):
            found.append(("RED", "scenario %s does not show the blocks (layout %s)" % (scenario, layout)))
    found += [("RED", text) for text in wrong_commit(chosen, contract)]
    change, ask = wanted_settings(chosen, settings)
    found += [("RED", "%s is %r, the block needs %r" % (idn, old if old is None or len(str(old)) < 60 else "another text", new[-80:])) for idn, old, new in change]
    found += [("RED", "%s is %s: %s (block %s)" % (idn, "filled" if idn in library()[name].get("not_with", {}) else "empty", what, name)) for name, idn, what in ask]
    return found


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("list", "pick", "layer", "settings", "tests", "check"))
    parser.add_argument("file", nargs="?", default="")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--channel", choices=("voice", "chat", "both"), default="voice")
    parser.add_argument("--language", default="English")
    for name in ("contract", "layer", "settings"):
        parser.add_argument("--" + name)
    parser.add_argument("-o", "--out")
    args = parser.parse_args()
    if args.command == "list":
        known = library()
        for name in known["order"]:
            print("%-13s %-28s when: %s; facts: %s" % (name, known[name]["title"], known[name]["take_it"], ", ".join(known[name]["needs"]) or "none"))
        return 0
    if args.command == "pick":
        result = pick(library()["order"] if args.all else [n for n in args.file.split(",") if n], args.channel, args.language)
        print("Fill in:\n  " + "\n  ".join(undecided(result)))
    else:
        chosen = load_object(args.file, "chosen blocks", "blocks")
        settings = values(load(args.settings)) if args.settings else {}
        if args.command == "layer":
            result, problems = into_layer(chosen, Contract(load_object(args.contract, "a contract", "scenarios")), load(args.layer) or {})
            if problems:
                sys.exit("\n".join(problems))
            print("The blocks are in the layer: %s" % ", ".join(chosen["blocks"]))
        elif args.command == "tests":
            result = tests(chosen)
            print("%d conversations: %s" % (len(result), ", ".join(c["id"] for c in result)))
        elif args.command == "settings":
            change, ask = wanted_settings(chosen, settings)
            result = {"updates": [{"idn": idn, "value": new} for idn, _, new in change]}
            print("\n".join(["%s: %r -> %r" % row for row in change] + ["for a person: %s (%s)" % (what, idn) for _, idn, what in ask]) or "Nothing to change.")
        else:
            return finish(check(chosen, Contract(load_object(args.contract, "a contract", "scenarios")), settings), ". The blocks are installed.")
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Written: %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

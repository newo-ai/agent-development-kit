#!/usr/bin/env python3
"""The template cards of the Flight Book harness, made from the manifests of the templates.

    python3 scripts/template_cards.py          writes the cards into template-cards.md again
    python3 scripts/check.py                   reports a manifest that is not right and a card that is older than it

A manifest is a copy of the file that stands next to the template's contract. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

PLUGIN = "plugins/newo-flight-book"
CARDS = PLUGIN + "/skills/nfb-discovery/references/template-cards.md"
DIALOGS = PLUGIN + "/skills/nfb-sample-dialogs/references"
STATUS = {"planned": "**(planned: not in the standard base yet)**",
          "trial": "**(to confirm: in the standard base, no full run on a new account yet)**", "ready": ""}
KEYS = {"template", "version", "status", "title", "use_when", "not_for", "can", "cannot", "languages", "ask_client", "dialogs", "proven"}
BLOCK = re.compile(r"(<!-- card: ([\w-]+) -->\n).*?(<!-- end of card -->)", re.S)


def ranges(ids):
    """['IV-01', 'IV-02', 'IV-03', 'IV-05'] -> 'IV-01 to IV-03, IV-05'"""
    groups = []
    for one in ids:
        kind, number = one.rsplit("-", 1)
        if groups and groups[-1][-1] == (kind, int(number) - 1):
            groups[-1].append((kind, int(number)))
        else:
            groups.append([(kind, int(number))])
    say = lambda at: "%s-%02d" % at
    return ", ".join(say(g[0]) if len(g) == 1 else "%s%s%s" % (say(g[0]), " to " if len(g) > 2 else ", ", say(g[-1])) for g in groups)


def card(m):
    out = ["", "## Card: " + m["title"].lower(), ""]
    if STATUS[m["status"]]:
        out += [STATUS[m["status"]], ""]
    for label, key in (("It fits when", "use_when"), ("Not for", "not_for"), ("It does", "can"), ("It does not", "cannot"), ("Languages", "languages")):
        out += ["**%s:**" % label, ""] + ["- " + line for line in m[key]] + [""]
    known = m["status"] != "planned"
    out += ["| Ask the owner | Needed | Without an answer |" + (" Setting |" if known else ""), "|---|---|---|" + ("---|" if known else "")]
    for q in m["ask_client"]:
        needed = ("yes" if q["required"] else "no") + (", show it and get the \"yes\"" if q["show_and_confirm"] else "")
        out.append("| %s | %s | %s |" % (q["question"], needed, q["without_answer"]) + (" %s |" % ", ".join("`%s`" % a for a in q["attribute"]) if known else ""))
    groups = {}
    for d in m["dialogs"]:
        groups.setdefault(tuple(d["needs"]), []).append(d["id"])
    out += ["", "**The dialogs:** " + "; ".join(("always " if not needs else "with `%s` " % "`, `".join(needs)) + ranges(ids)
                                              for needs, ids in sorted(groups.items())) + ".", ""]
    if m["proven"]["calls"]:
        out += ["Proven in %(runs)s runs with %(calls)s calls, Fail %(fail_percent)s%%, %(date)s." % m["proven"], ""]
    return "\n".join(out) + "\n"


def wrong(m, name, dialogs):
    """What the manifest breaks of its own rules."""
    if set(m) != KEYS:
        return ["keys missing or unknown: %s" % ", ".join(sorted(set(m) ^ KEYS))]
    found = [] if m["template"] == name else ["the file is named for another template"]
    if m["status"] not in STATUS:
        return found + ["unknown status '%s'" % m["status"]]
    ids = [q["id"] for q in m["ask_client"]]
    if len(ids) != len(set(ids)):
        found.append("two questions with one id")
    for q in m["ask_client"]:
        if q["required"] and q["default"] is not None:
            found.append("%s: required, so its default is null" % q["id"])
        if not q["required"] and q["default"] is None:
            found.append("%s: not required, so it needs a default" % q["id"])
        if not q["without_answer"]:
            found.append("%s: says not what happens without an answer" % q["id"])
        named = q["attribute"]
        if m["status"] == "planned" and named is not None:
            found.append("%s: a setting is named from status trial on, not before" % q["id"])
        if m["status"] != "planned" and not (isinstance(named, list) and named and all(isinstance(a, str) and a for a in named)):
            found.append("%s: from status trial on it names its settings, as a list" % q["id"])
    for d in m["dialogs"]:
        if not re.search(r"^\| %s \|" % re.escape(d["id"]), dialogs, re.M):
            found.append("dialog %s is in no template file" % d["id"])
        found += ["dialog %s needs '%s', which nobody asks" % (d["id"], n) for n in d["needs"] if n.partition("=")[0] not in ids]
    return found


def manifests(root):
    return {p.name[:-len(".manifest.json")]: json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / PLUGIN / "templates").glob("*.manifest.json"))}


def renew(text, cards):
    return BLOCK.sub(lambda b: b.group(1) + (cards.get(b.group(2)) or "") + b.group(3), text)


def check(root, problems):
    page = root / CARDS
    if not page.is_file():
        return
    text = page.read_text(encoding="utf-8")
    dialogs = "\n".join(p.read_text(encoding="utf-8") for p in sorted((root / DIALOGS).glob("template*.md")))
    found, shown = manifests(root), [b.group(2) for b in BLOCK.finditer(text)]
    bad = {name: wrong(m, name, dialogs) for name, m in found.items()}
    problems += ["%s/templates/%s.manifest.json: %s" % (PLUGIN, name, why) for name, all_ in bad.items() for why in all_]
    problems += ["%s: %s '%s'" % (CARDS, "no card for the manifest" if name in found else "no manifest for the card", name) for name in sorted(set(found) ^ set(shown))]
    if not any(bad.values()) and set(found) == set(shown) and renew(text, {n: card(m) for n, m in found.items()}) != text:
        problems.append("%s: a card is older than its manifest: python3 scripts/template_cards.py" % CARDS)


if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parent.parent
    PAGE = ROOT / CARDS
    PAGE.write_text(renew(PAGE.read_text(encoding="utf-8"), {n: card(m) for n, m in manifests(ROOT).items()}), encoding="utf-8")
    sys.exit(0)

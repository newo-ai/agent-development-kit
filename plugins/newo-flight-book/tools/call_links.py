"""The cases for the links CLICK HERE TO CALL, taken from the tabs of the Flight Book. Used by sheet_sync.py links.

Everything that a link needs stands in the book already, so nobody invents or types it:
agent, business   Implementation Plan, rows 2 and 3        title   Sample Dialogs, the title row of the case
name, phone       Test Users: the TU in "Before you call", or the case in "Used in"
situation         "You are", "You know", "First" of "Before you call"        goal   "Goal" of it
Standard library only. Python 3.8 or newer.
"""
import re
import sys

from contract_forge import case_id, chat_only
from dialog_cells import MOST, PLACEHOLDER, USER, link_of, link_parts, runs_of, split_call

LABEL = re.compile(r"\s*(Line|Wait|You are|You know|Goal|First)\s*:\s*", re.I)
USER_ID = re.compile(r"\bTU-\d+\b")
NAMED = re.compile(r"[^\W\d_a-z][\w'’-]*(?: [^\W\d_a-z][\w'’-]*){1,3}")  # "Nina Alvarez" at the start of "You are"
PHONE = re.compile(r"\+?\d[\d ()-]{8,}\d")
OWN_NUMBER = re.compile(r"\b(?:you call from|your number is)\s+(\+?\d[\d ()-]{8,}\d)", re.I)
MAIL = re.compile(r"[^\s@+&#,;()<>]+@[^\s@+&#,;()<>]+\.[A-Za-z]{2,}")


def short(text, most):
    """At most so many characters, whole words."""
    text = " ".join(text.split())
    return text if len(text) <= most else text[:most - 3].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."


def sentence(text):
    text = text.strip()
    return text[:1].upper() + text[1:] + ("" if text.endswith((".", "!", "?")) else ".") if text else ""


def before(text):
    """The labels of "Before you call": {"you are": "...", ...}; "" holds a text without labels."""
    said, label = {}, ""
    for line in text.split("\n"):
        found = LABEL.match(line)
        if found:
            label, line = found[1].lower(), line[found.end():]
        said[label] = (said.get(label, "") + " " + line.strip()).strip()
    return said


def used_in(text):
    """"SDU-01, 03, SDU-07–SDU-09" is SDU-01, SDU-03, SDU-07, SDU-08, SDU-09."""
    out, kind, last, to = set(), "SDU", 0, False
    for mark, prefix, number in re.findall(r"(?:([–—-])\s*)?(?:(SD[UA]?)-)?(\d+)", text):
        kind, number, to = prefix or kind, int(number), bool(mark) and last > 0
        out |= {"%s-%02d" % (kind, n) for n in range(last if to and last < number else number, number + 1)}
        last = number
    return out


def digits(text):
    """The number with its country code; ten digits are a number of the USA."""
    found = PHONE.search(text)
    number = re.sub(r"\D", "", found[0]) if found else ""
    return "1" + number if len(number) == 10 and "+" not in found[0] else number


def label_value(tab, label):
    """What stands right of this label in the first rows of the plan."""
    for (r, c) in sorted(tab.cells):
        if r < 6 and tab.text(r, c) == label:
            return next((tab.text(r, k) for k in range(c + 1, c + 4) if tab.text(r, k)), "")
    return ""


def people(tab):
    """[{"id", "name", "phone", "email", "cases"}] of the Test Users tab."""
    out = []
    for ident, (r, *_) in tab.places.items():
        if not USER_ID.fullmatch(ident):
            continue
        row = {}
        for key, start in (("name", "Name"), ("phone", "Phone"), ("email", "E-mail"), ("cases", "Used in")):
            head = next((label for at in range(r) for label in tab.labels.get(at, {}) if label.startswith(start)), None)
            place = tab.header(r, head) if head else None
            row[key] = tab.text(r, place[1]) if place else ""
        mail = MAIL.search(row["email"])
        out.append({"id": ident, "name": row["name"].strip(" -"), "phone": digits(row["phone"]), "email": mail[0] if mail else "", "cases": used_in(row["cases"])})
    return out


def cases(tab, users, dialogs, plan, agent="", org=""):
    """(the wanted cells for sheet_sync.compare, lines for the reader)"""
    agent, there = agent or label_value(plan, "Agent IDN"), tab.text(1, 6)
    if not agent or PLACEHOLDER.search(agent):
        sys.exit("No agent yet: the Implementation Plan has no IDN beside 'Agent IDN'. The links are written as soon as it exists.")
    notes = [] if there in ("", agent) or PLACEHOLDER.search(there) else ["LOOK      Test Cases, row 2 names another agent (%s) than the Implementation Plan (%s): correct the wrong one" % (there, agent)]
    org = org or label_value(plan, "Business") or tab.text(0, 0).rpartition(" · ")[2]
    titles = {}
    for r in range(dialogs.filled + 1):
        found = re.match(r"\s*(SD[UA]?-\d+(?:\s*\(\w+\))?)\s*·\s*(.+)", dialogs.text(r, 0))
        if found:
            titles.setdefault(case_id(found[1]), found[2].rpartition(" · ")[2])
    book, rows = people(users), {}
    taken = {u["phone"] for u in book}
    for ident, at in tab.places.items():
        r, case = at[0], case_id(ident)
        place = tab.header(r, "Caller / User Dialog") if re.match(r"SD[UA]?-\d", ident) else None
        text = tab.text(r, place[1]) if place else ""
        if not place or chat_only(case) or case.endswith("(out)") or not any(map(USER.match, text.split("\n"))):
            continue
        column = tab.header(r, "Before you call")
        said = before(tab.text(r, column[1]) if column else "")
        old = link_parts(link_of(runs_of(tab.cells.get((r, place[1]), {}))))
        words, dialog = " ".join(said.values()), split_call(text)[1]
        ids = USER_ID.findall(words)
        user = next((u for u in book if u["id"] in ids), None) or next((u for u in book if u["name"] and u["name"] in said.get("you are", "")), None)
        named = NAMED.match(said.get("you are", ""))
        if not user and not said.get("you are"):  # an older book: no labels
            ending = re.search(r"\bending(?: in)? (\d{4})\b", words)
            user = next((u for u in book if ending and u["phone"].endswith(ending[1]) or case in u["cases"]), None)
        user = user or {"name": named[0] if named else "", "phone": "", "email": ""}
        own = OWN_NUMBER.search(words)
        phone = digits(own[1]) if own else user["phone"] or old.get("phone", "")
        if not re.fullmatch(r"[1-9]\d{7,14}", phone):
            phone = next(n for n in ("16505550%d" % k for k in range(120, 200)) if n not in taken)
        taken.add(phone)
        who = re.sub(r"\s*\(TU-\d+\)", "", said.get("you are", ""))
        facts = [sentence("You are " + who) if who else "You are %s." % (user["name"] or "a caller"), sentence(said.get("you know", "")), sentence(said.get("", ""))]
        first = said.get("first", "")
        story = " ".join(filter(None, facts))
        if first and len(story) + len(first) + 18 <= MOST["situation"]:
            story += " Before you call: " + sentence(first)
        title = titles.get(case) or said.get("goal", "") or old.get("title", "") or ident
        mail = MAIL.search(words) or (user["email"] and re.search(r"e-?mail|@|\bexample\b", words + "\n".join(x for x in dialog.split("\n") if USER.match(x)), re.I))
        rows[ident] = {"Caller / User Dialog": {"text": dialog, "seen": tab.formula(r, place[1]) or text, "over": True, "dialog": {
            "case": case, "title": short(title, MOST["title"]), "name": short(user["name"] or "Caller", MOST["name"]), "phone": phone,
            "situation": short(story, MOST["situation"]), "goal": short(sentence(said.get("goal", "") or title), MOST["goal"]),
            "email": (mail[0] if MAIL.search(words) else user["email"]) if mail else ""}}}
        if tab.formula(r, place[1]):
            notes.append("NOTE      %s: the dialog was a formula. It becomes a text: a formula can hold neither the link nor the blue lines" % ident)
    return {"tab": "Test Cases", "agent": agent, "org": short(org, MOST["org"]), "rows": rows}, notes

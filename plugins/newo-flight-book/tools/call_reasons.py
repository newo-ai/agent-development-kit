#!/usr/bin/env python3
"""Why do people call, and does the agent help them? Counts the rows that you wrote while you read the conversations.

  python3 call_reasons.py calls.jsonl

  calls.jsonl   one line for each conversation that was read:
                {"id": "<session ID>", "date": "2026-12-20", "reason": "Booking", "result": "Success A", "why": ""}
                reason   a few words, the same words for the same reason; 5 to 12 reasons in all
                result   Success A, Success B, Fail, or No request (a wrong number, silence, spam, a test)
                why      for a Success B and a Fail: what went wrong, one line, without names, numbers and addresses

Prints a Markdown table: each reason with its share, its results, and what went wrong most often. No request is counted apart.
Exit code 1 when a row cannot be counted or holds personal data. Standard library only. Python 3.8 or newer.
"""
import collections
import json
import re
import sys

GRADES = ("Success A", "Success B", "Fail")
NONE = "No request"
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+\.\w|\+?\d[\d\s().-]{7,}\d")
FEW = 5  # below that many conversations a rate says little


def read(lines):
    """(rows, problems)"""
    rows, wrong, seen = [], [], set()
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if not isinstance(row, dict) or not str(row.get("id") or "").strip():
            wrong.append("line %d: not a row with an id" % n)
            continue
        row = {key: str(row.get(key) or "").strip() for key in ("id", "date", "reason", "result", "why")}
        if row["id"] in seen:
            wrong.append("line %d: this conversation was counted before" % n)
        elif row["result"] not in GRADES + (NONE,):
            wrong.append("line %d: the result is \"%s\", not one of %s" % (n, row["result"][:20], ", ".join(GRADES + (NONE,))))
        elif row["result"] != NONE and not row["reason"]:
            wrong.append("line %d: no reason" % n)
        elif row["result"] in GRADES[1:] and not row["why"]:
            wrong.append("line %d: a %s without why" % (n, row["result"]))
        elif PRIVATE.search(row["reason"] + " | " + row["why"]):
            wrong.append("line %d: a number or an address stands in it; take it out" % n)
        else:
            rows.append(row)
        seen.add(row["id"])
    return rows, wrong


def percent(part, whole):
    return "%.0f%%" % (100.0 * part / whole) if whole else "-"


def cell(text):
    return text.replace("|", "/").replace("\n", " ")


def table(rows):
    asked = [r for r in rows if r["result"] != NONE]
    days = sorted(r["date"] for r in rows if r["date"])
    period = " (%s to %s)" % (days[0], days[-1]) if days else ""
    out = ["%d conversations read%s: %d with a request, %d without." % (len(rows), period, len(asked), len(rows) - len(asked)), "",
           "| Reason | Calls | Share | Success A | Success B | Fail | What went wrong most often |", "|---|---|---|---|---|---|---|"]
    groups = collections.OrderedDict()
    for row in asked:
        groups.setdefault(row["reason"].lower(), []).append(row)
    for group in sorted(groups.values(), key=len, reverse=True) + ([asked] if asked else []):
        total = group is asked
        got = collections.Counter(r["result"] for r in group)
        why = collections.Counter(r["why"] for r in group if r["result"] == "Fail" or (r["why"] and not got["Fail"])).most_common(1)
        rates = ["%d (%s)" % (got[g], percent(got[g], len(group))) if len(group) >= FEW else str(got[g]) for g in GRADES]
        out.append("| %s | %d | %s | %s | %s |" % ("**All**" if total else cell(group[0]["reason"]), len(group), percent(len(group), len(asked)),
                                                   " | ".join(rates), "" if total or not why else "%s (%d)" % (cell(why[0][0]), why[0][1])))
    return "\n".join(out)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    with open(sys.argv[1], encoding="utf-8") as file:
        rows, wrong = read(file)
    for problem in wrong:
        print("FIX  " + problem)
    if rows:
        print(table(rows))
    return 1 if wrong or not rows else 0


if __name__ == "__main__":
    sys.exit(main())

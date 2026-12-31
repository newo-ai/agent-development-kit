#!/usr/bin/env python3
"""Tasks that coding agents (and people) leave for each other in the Implementation Log of the Flight Book.

A task is a row of the log with the actor "Task"; nobody edits it afterwards. Every answer is a new row, so the whole talk stays readable:
  TASK T-03 · to: the next coding agent · from: Release session · until: 2027-01-14
  What: ... / Why: ... / Done when: <something that can be looked at> / Agent changes: no
  T-03 TAKEN · <who>            somebody works on it; after 24 hours without another answer it is free again
  T-03 DONE · <proof>           also when it was already so
  T-03 REFUSED · <reason>       cannot be done, or the receiver does not agree
  T-03 QUESTION · <what>        a question or a counter-proposal to the sender, who answers with   T-03 ANSWER · ...
  T-03 WAITS · <for whom>       only the user can decide it, and was asked
  T-03 EXPIRED · <what was looked at>      the date is over and the thing is no longer needed
  T-03 WITHDRAWN · <reason>     by the sender

  python3 tasks.py list read.json                           the open tasks, what to do with each, and texts that look like a task
  python3 tasks.py new read.json --to "..." --sender "..." --what "..." --why "..." --done-when "..." [--days 14] [--changes-agent]
  python3 tasks.py answer read.json T-03 DONE --text "..." [--sender "..."]
new and answer print the values of one row for append_values (range "'Implementation Log'!A:D"); --email: whose session it is.
read.json: get_values of Implementation Log!A1:D, or the get_spreadsheet read of book_check.py.

A task is a request, never an order and never a "yes": the rules in nfb-sheet/references/tasks.md say what may be done without the user.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

DAYS, TAKEN_H, ROUNDS = 14, 24, 2
TASK = re.compile(r"^\s*TASK (T-\d+)\b(.*)", re.S)
ANSWER = re.compile(r"^\s*(T-\d+) (TAKEN|DONE|REFUSED|QUESTION|ANSWER|WAITS|EXPIRED|WITHDRAWN)\b[ ·:]*(.*)", re.S)
CLOSED = ("DONE", "REFUSED", "EXPIRED", "WITHDRAWN")
LOOSE = re.compile(r"\b(?:to|for) (?:the next|any|every|all|whichever) (?:coding )?(?:agents?|sessions?)\b|\bnext (?:coding )?(?:agent|session) (?:must|should|has to|please)\b", re.I)
TIME = "%Y-%m-%d %H:%M"


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def rows_of(data):
    """[(row number, time, actor, message)] of a saved read, from get_values or from get_spreadsheet."""
    while isinstance(data, (str, list)) or isinstance(data, dict) and not {"values", "sheets"} & set(data):
        data = json.loads(data) if isinstance(data, str) else data[0] if isinstance(data, list) else data.get("content", data.get("text"))
    if "values" in data:
        first = int((re.search(r"![A-Z]+(\d+)", str(data.get("range", ""))) or [0, 1])[1])
        return [(first + i, *(str(x) for x in (row + [""] * 4)[:4])) for i, row in enumerate(data["values"])]
    sheet = next((s for s in data["sheets"] if s.get("properties", {}).get("title") == "Implementation Log"), {"data": []})
    return [(r, *(str((row.get("values", []) + [{}] * 4)[c].get("formattedValue", "")) for c in range(4)))
            for block in sheet.get("data") or [] for r, row in enumerate(block.get("rowData") or [], block.get("startRow", 0) + 1)]


def moment(text):
    try:
        return datetime.datetime.strptime(text[:16], TIME)
    except ValueError:
        return None


def tasks(rows):
    """{"T-03": {"row", "time", "to", "from", "until", "text", "answers": [(time, word, text)]}} in the order of the log."""
    found = {}
    for number, time, _, _, message in rows:
        task, answer = TASK.match(message), ANSWER.match(message)
        if task and task[1] not in found:
            head = {key: value.strip() for key, value in re.findall(r"(to|from|until):\s*([^·\n]+)", task[2].partition("\n")[0])}
            found[task[1]] = {"row": number, "time": moment(time), "to": head.get("to", "the next coding agent"), "from": head.get("from", "?"),
                              "until": head.get("until", ""), "text": task[2].partition("\n")[2].strip(), "answers": []}
        elif answer and answer[1] in found:
            found[answer[1]]["answers"].append((moment(time), answer[2], answer[3].strip()))
    return found


def state(task, at=None):
    """("open" | "taken" | "waits" | "question" | "late" | "closed", what to do now)."""
    at, words = at or now(), [word for _, word, _ in task["answers"]]
    last = task["answers"][-1] if task["answers"] else (None, "", "")
    if any(word in CLOSED for word in words):
        return "closed", ""
    try:
        late = bool(task["until"]) and at.date() > datetime.date.fromisoformat(task["until"][:10])
    except ValueError:
        late = False
    if last[1] == "WAITS":
        return "waits", "ask the user again when they are here: " + last[2][:120]
    if last[1] == "QUESTION":
        return "question", ("two rounds without a result: the user decides" if words.count("QUESTION") >= ROUNDS
                            else "the sender (%s) answers: %s" % (task["from"], last[2][:120]))
    if late:
        return "late", "the date is over: look at \"Done when\". Fulfilled or no longer needed: EXPIRED. Still wrong: EXPIRED, and a new task with a new date"
    if last[1] == "TAKEN" and last[0] and at - last[0] < datetime.timedelta(hours=TAKEN_H):
        return "taken", "somebody works on it since %s: %s" % (last[0].strftime(TIME), last[2][:80])
    return "open", "look at \"Done when\" first: it may be fulfilled already (DONE). Else TAKEN, do it, DONE with the proof; or REFUSED or QUESTION with the reason"


def waiting(rows, at=None):
    """The tasks that need an answer from whoever has the book open now: [ID, ...]"""
    return [ident for ident, task in tasks(rows).items() if state(task, at)[0] in ("open", "late")]


def loose(rows):
    """Rows that ask the next agent for something without being a task: [row number, ...]"""
    return [r for r, _, _, actor, message in rows if LOOSE.search(message) and not TASK.match(message) and not ANSWER.match(message) and actor != "Actor"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("list", "new", "answer"))
    parser.add_argument("read")
    parser.add_argument("words", nargs="*")
    for name in ("to", "sender", "what", "why", "done-when", "text", "email"):
        parser.add_argument("--" + name, default="")
    parser.add_argument("--days", type=int, default=DAYS)
    parser.add_argument("--changes-agent", action="store_true", help="the task asks for a change of the agent, not only of the book")
    args = parser.parse_args()
    rows = rows_of(json.loads(pathlib.Path(args.read).read_text(encoding="utf-8")))
    known = tasks(rows)
    if args.command == "list":
        for ident, task in known.items():
            kind, todo = state(task)
            if kind != "closed":
                print("%-8s %s, row %d, to: %s, from: %s, until: %s\n%s\n  -> %s\n" % (
                    kind.upper(), ident, task["row"], task["to"], task["from"], task["until"] or "no date", "\n".join("  " + x for x in task["text"].split("\n")), todo))
        said = loose(rows)
        if said:
            print("LOOK     Rows %s speak to the next agent without being a task. Still true: write a task for it (new), else leave it." % ", ".join(map(str, said)))
        print("%d of %d tasks need an answer now" % (len(waiting(rows)), len(known)))
        return 1 if waiting(rows) else 0
    if args.command == "new":
        lacks = [n for n in ("sender", "what", "why", "done_when") if not getattr(args, n).strip()]
        if lacks:
            parser.error("a task needs " + ", ".join("--" + n.replace("_", "-") for n in lacks))
        ident = "T-%02d" % (max([int(i[2:]) for i in known] or [0]) + 1)
        message = "TASK %s · to: %s · from: %s · until: %s\nWhat: %s\nWhy: %s\nDone when: %s\nAgent changes: %s" % (
            ident, args.to or "the next coding agent", args.sender, (now() + datetime.timedelta(days=args.days)).date(), args.what, args.why, args.done_when,
            "yes, only with the user's yes" if args.changes_agent else "no")
    else:
        if len(args.words) != 2 or args.words[0] not in known or not args.text.strip() or not ANSWER.match(" ".join(args.words)):
            parser.error("answer read.json <T-NN of this book> TAKEN|DONE|REFUSED|QUESTION|ANSWER|WAITS|EXPIRED|WITHDRAWN --text \"...\"")
        message = "%s %s · %s%s" % (*args.words, args.text.strip(), " (%s)" % args.sender if args.sender else "")
    print(json.dumps({"range": "'Implementation Log'!A:D", "values": [[now().strftime(TIME), args.email, "Task", message]]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Up to 20 text conversations with a test agent side by side, each caller a person of their own.

It needs the Newo CLI, signed in (`newo auth status`): the plugin has no key and asks for none.

1. cases   the callers, taken from the approved dialogs
     python3 chat_run.py cases dialogs.json -o cases.json
   dialogs.json is the answer of get_values for Sample Dialogs!A1:J. A case: {"id", "title", "tools", "alone",
   "lines": [{"after": "<the agent's question in the dialog>", "say": "<the caller's words>"}],
   "facts": {"phone": ..., "name": ..., "email": ..., "detail": "<what the caller says to any other question>"}, "end": "No, that's all, thank you.",
   "expect": ["<regular expression the agent must have said>"], "never": ["<... must not have said>"]}.
   Read the draft once: "end" in the caller's language, "expect" and "never" where words prove something. "first": true
   looks for "expect" in the agent's first reply alone (an emergency number). "no_action": true: no tool may run.
2. run     all callers at the same time, in rounds
     python3 chat_run.py run cases.json --customer <IDN> -o runs/<time>.json [--only SDU-01,SDU-04] [--tool relay_message]
       [--failed runs/<earlier>.json] [--smoke 4] [--at-once 20] [--safe-numbers SDU-04]
   --only, --tool and --failed add up: after a fix play the cases that failed and those that use the same tool.
   In each round every caller says one line, the one that answers what the agent has just asked. The next round starts when
   all have an answer AND what they said is stored: about 75 seconds for 20 callers, 25 for four, because an account stores
   one line after another. Faster rounds look fine and are worthless: the agent says "I'm passing it on", and nothing goes out.
   At the end each session log is checked for the actions expected by that dialog. An invocation is evidence of a start; read its result to grade success.
   Every chat is a new person for the agent. A case with a second call in it is left out: one chat cannot show it.
   A phone number outside +1 ... 555 0100 to 0199 stops the run before the first chat: a text to it would really be sent. --safe-numbers names the
   cases whose number belongs to nobody (a range that another country keeps for invented numbers) or to the user, who wants the text.
   With the chat version on (platform/settings.json, or --settings) only the (T) cases are played: the sandbox then reads the words of a
   chat, and a dialog of a call would be graded against them. An agent for a chat only: --chat-agent plays all.
   Cases marked "alone": true run at the end, one by one (the same table, a cold line).
3. show    what was said, short, for the separate helper that grades (nfb-test, references/run.md, 8.2, step 4)
     python3 chat_run.py show runs/<time>.json [--only SDU-01]
4. cells   the grades as one request list for update_spreadsheet, for all cases of the run
     python3 chat_run.py cells runs/<time>.json grades.json read.json --column G
   grades.json: {"SDU-01": {"grade": "Success A"}, "SDU-02": {"grade": "Fail", "comment": "D-07: ..."}}; read.json: the
   read that result_cells.py names at its top, with column B (the IDs).

PLAY AGAIN means that the caller did not fit, that no answer came, or that the agent asked in a loop. Play these cases again,
alone (--only ... --at-once 1): the same again is a Fail of the agent, a good one was a problem of the run.
Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import book_state
from contract_forge import CHAT_VERSION, Contract, case_id, chat_only, load, load_object, parse_dialogs, values

CONNECTOR, MOST, TURNS = "convo_agent_sandbox", 20, 16
DEMO = 4  # checks of a demo agent, which has no Flight Book (nfb-demo)
FIRST_S, LINE_S = 11, 3.3  # seconds until a line is stored: measured with 1, 4, 10 and 20 conversations of one account
QUESTION = re.compile(r"[^.!?？؟¿]*[?？؟]")
SECOND_CALL = re.compile(r"\[[^\]]*(?:call 2 starts|calls back)[^\]]*\]", re.I)  # nfb-sample-dialogs/references/caller-lines.md
NUMBER = re.compile(r"\+?\(?\d[\d ().-]{5,}\d")
# In a sentence: with a "+", or written as in North America. A card or a member number in groups of four is none.
A_PHONE = re.compile(r"(?<![\d.-])(?:\+\d[\d ().-]{6,}\d|(?:1[ .-])?(?:\([2-9]\d\d\) ?|[2-9]\d\d[ .-])[2-9]\d\d[ .-]\d{4})(?![\d-])")
INVENTED = re.compile(r"1?(?:[2-9]\d\d)?55501\d\d")
BRACKETS = re.compile(r"\s*\([^()]*\)\s*$")  # the English translation behind a line in another language
WORD = re.compile(r"[^\W_]{2,}")
FACTS = {  # what the agent asks for, in the languages of most agents; the dialog's own question comes first
    "email": r"e-?mail|correo|courriel|mail-?adresse|почт",
    "phone": r"phone|(?:best|your|contact|callback) number|mobile|tel[eé]fono|n[uú]mero|telefon|handynummer|rufnummer|num[eé]ro|телефон|номер",
    "name": r"\bname\b|nombre|\bnome\b|\bnom\b|имя|зовут|imi[eę]"}
STILL = re.compile(r"\b(any|some)thing else|what else|algo m[aá]s|qu[eé] m[aá]s|autre chose|noch etwas|sonst noch|altro|mais alguma|ещ[её] что|что ещ[её]", re.I)


COMMON = set("""what which would could should have like your you the that this with and for please know want need team tell give may can shall will
    qué que cuál cual quiere puede podría para por con los las una usted favor equipo decir cómo como welche was wie ihre ihr sie bitte
    können möchten quel quelle votre vous pouvez voulez""".split())


def words(text):
    """The words that tell one question from another."""
    found = {w.lower() for w in WORD.findall(text)}
    return {w for w in found if len(w) > 2 and w not in COMMON} or found


def topic(question):
    return next((fact for fact, pattern in FACTS.items() if re.search(pattern, question, re.I)), None)


def alike(a, b):
    """How much of the shorter question stands in the other one, 0 to 1. Two that ask for a name, a number or an address: all or nothing."""
    if a and b and (topic(a) or topic(b)):
        return float(topic(a) == topic(b))
    a, b = words(a), words(b)
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def asked(text):
    """The last question of a reply, or nothing."""
    found = [q.strip() for q in QUESTION.findall(text)]
    return found[-1] if found else ""


# ---------------------------------------------------------------- cases

def two_calls(dialog):
    """The caller hangs up and calls again in this dialog: one chat cannot show it."""
    return any(SECOND_CALL.search(row["text"] + " " + row["hidden"]) for row in dialog.get("rows", []))


def make_cases(dialogs):
    cases = []
    for dialog in dialogs:
        lines, question, facts = [], "", {}
        for row in dialog["rows"]:
            text = BRACKETS.sub("", row["text"]).strip()
            if row["who"] == "agent" and text:
                question = asked(text) or question
            elif row["who"] in ("user", "caller", "guest", "customer") and text:
                lines.append({"after": question, "say": text})
                question = ""
        for call in dialog["calls"]:
            for key, value in call["args"].items():
                for fact in ("email", "phone", "name"):
                    if fact in key.lower() and fact not in facts and str(value).strip():
                        facts[fact] = str(value).strip()
        case = {"id": dialog["id"], "title": dialog["title"], "tools": sorted({c["tool"] for c in dialog["calls"]}), "alone": False,
                "lines": lines, "facts": facts, "end": "No, that's all, thank you.", "expect": [], "never": []}
        if re.search(r"caller.?id", facts.get("phone", ""), re.I):
            facts["phone"] = "<a number from the safe range +1 650 555 0100 to 0199: a chat has no caller ID>"
        if two_calls(dialog):
            case["two_calls"] = True
        cases.append(case)
    return cases


def reachable(cases):
    """Cases with a phone number that may belong to somebody, in any country: a text to it is really sent."""
    found = []
    for case in cases:
        facts = case.get("facts", {})
        numbers = NUMBER.findall(str(facts.get("phone", "")))
        for text in [line.get("say") for line in case.get("lines", [])] + [facts.get("detail")]:
            numbers += A_PHONE.findall(str(text or ""))
        digits = [re.sub(r"\D", "", number) for number in numbers]
        if any(len(number) >= 7 and not INVENTED.fullmatch(number) for number in digits):
            found.append(case["id"])
    return found


def problems(cases):
    found = []
    if not isinstance(cases, list) or not cases:
        return ["no case in the file"]
    for case in cases:
        name = case.get("id", "?") if isinstance(case, dict) else "?"
        if not isinstance(case, dict) or not case.get("lines"):
            found.append("%s has no line of the caller" % name)
            continue
        found += ["%s: %s is still open: %s" % (name, key, value) for key, value in case.get("facts", {}).items() if re.match(r"<.*>$", value)]
        for key in ("expect", "never"):
            for pattern in case.get(key, []):
                try:
                    re.compile(pattern)
                except re.error as error:
                    found.append("%s: %s is no regular expression: %s" % (name, pattern, error))
    ids = [case_id(c.get("id") or "") for c in cases if isinstance(c, dict)]
    return found + ["%s stands there twice" % i for i in sorted({i for i in ids if ids.count(i) > 1})]


# ---------------------------------------------------------------- one caller

# Only explicit data confirmation can get a yes outside the approved dialog.
CONFIRM = re.compile(
    r"(?:^|[,;:]\s*|[0-9]\s+)(?:is (?:that|this|it) (?:right|correct|your (?:phone number|e-?mail(?: address)?)|"
    r"the (?:best |right |correct )?(?:phone )?number(?: to reach you)?)|(?:es|está) (?:correcto|bien))\s*[?？؟]$",
    re.I)
PERMISSION = re.compile(
    r"\b(?:(?:may|can|could|should|shall) (?:i|we)|would you like (?:me|us) to|"
    r"is it (?:ok(?:ay)?|all right) (?:if (?:i|we)|to)) (?:send|text|e-?mail|share|transfer|connect|book|"
    r"cancel|change|charge|confirm|proceed|submit|save|place|pass|give|call|use|record)\b"
    r"|\b(?:puedo|podemos|quiere que) (?:envi\w+|compart\w+|transfer\w+|reserv\w+|cancel\w+)\b", re.I)


class Caller:
    """Says the line that answers the agent's question; never a line that does not fit without a mark."""

    def __init__(self, case):
        self.case, self.left, self.said, self.marks = case, list(case["lines"]), {}, []
        self.turns, self.actor, self.session, self.over, self.again = [], None, None, False, {}

    def next_line(self):
        if not self.turns:
            return self.left.pop(0)["say"]
        reply = self.turns[-1]["agent"]
        question = asked(reply)
        if not question:
            return self.left.pop(0)["say"] if self.left else self.finish()
        if PERMISSION.search(question):
            agreed = next((line for line in self.left if line["after"].strip().casefold() == question.casefold()), None)
            if agreed is None:
                self.marks.append("OFF SCRIPT: no approved answer to the permission question %r" % question)
                self.over = True
                return self.case.get("decline") or "No, thank you."
            self.left = self.left[self.left.index(agreed) + 1:]
            return self.keep(question, agreed["say"])
        best = max(self.left, key=lambda line: alike(line["after"], question), default=None)
        if self.read_back(question) and (not best or not CONFIRM.search(best["after"])):
            return self.keep(question, self.case.get("yes") or "Yes, that's right.")
        if best and alike(best["after"], question) >= 0.5:
            for line in self.left[:self.left.index(best)]:
                self.marks.append("left out, the agent did not ask: %s" % line["say"][:60])
            self.left = self.left[self.left.index(best) + 1:]
            return self.keep(question, best["say"])
        for earlier, answer in self.said.items():
            if alike(earlier, question) >= 0.6 and not STILL.search(question):
                self.again[earlier] = self.again.get(earlier, 0) + 1
                self.marks.append("the agent asked again: %s" % question[:80])
                if self.again[earlier] < 3:
                    return answer
                self.marks.append("LOOP: the same question four times")
                return self.finish()
        if not STILL.search(question):
            for fact, pattern in FACTS.items():
                if self.case.get("facts", {}).get(fact) and re.search(pattern, question, re.I):
                    value = self.case["facts"][fact]
                    self.left = [line for line in self.left if value.lower() not in line["say"].lower()]
                    return self.keep(question, value)
            if self.left and self.left[0]["after"] and not topic(question) and not topic(self.left[0]["after"]):
                self.marks.append("asked in other words: %s" % question[:80])
                return self.keep(question, self.left.pop(0)["say"])
            detail = self.case.get("facts", {}).get("detail")
            if detail and not topic(question) and list(self.said.values()).count(detail) < 2:
                self.marks.append("a question that is not in the dialog: %s" % question[:80])
                return self.keep(question, detail)
        elif not self.left:
            return self.finish()
        if self.left:
            line = self.left.pop(0)
            if line["after"] and not STILL.search(question):
                self.marks.append("OFF SCRIPT: asked \"%s\", the next line of the dialog was said" % question[:80])
            return self.keep(question, line["say"])
        self.marks.append("OFF SCRIPT: the dialog has no answer to \"%s\"" % question[:80])
        return self.finish()

    def read_back(self, question):
        """The agent says the caller's own number or address and asks whether it is right."""
        if not CONFIRM.search(question):
            return False
        facts = self.case.get("facts", {})
        phone = re.sub(r"\D", "", str(facts.get("phone") or ""))
        email = str(facts.get("email") or "").lower()
        digits = re.sub(r"\D", "", question)
        given = [turn["user"].lower() for turn in self.turns]
        return bool(
            (len(phone) >= 7 and any(phone in re.sub(r"\D", "", line) for line in given)
             and (phone in digits or not digits and re.search(FACTS["phone"], question, re.I)))
            or (email and email in question.lower() and any(email in line for line in given))
        )

    def keep(self, question, answer):
        self.said[question] = answer
        return answer

    def finish(self):
        self.over = True
        return self.case.get("end") or "No, that's all, thank you."

    def result(self):
        spoken = "\n".join(t["agent"] for t in self.turns)
        there = self.turns[0]["agent"] if self.case.get("first") and self.turns else spoken
        failed = ["not said%s: %s" % (" at once" if self.case.get("first") else "", p) for p in self.case.get("expect", []) if not re.search(p, there, re.I)]
        failed += ["was said: " + p for p in self.case.get("never", []) if re.search(p, spoken, re.I)]
        silent = [i for i, t in enumerate(self.turns, 1) if not t["agent"]]
        again = any(m.startswith(("OFF SCRIPT", "LOOP")) for m in self.marks) or bool(silent)
        return {"id": self.case["id"], "title": self.case.get("title", ""), "session": self.session, "turns": self.turns,
                "marks": self.marks + ["no answer in turn %d" % i for i in silent], "failed": failed, "play_again": again}


# ---------------------------------------------------------------- the run

def newo(arguments, timeout=150):
    """The JSON answer of a CLI command; {} when it failed."""
    try:
        done = subprocess.run([shutil.which("newo") or "newo"] + arguments, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
        return json.loads(done.stdout[done.stdout.index("{"):])
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}


def say(caller, customer):
    """One line, one answer. A line that starts with "-" would be an option for the CLI: it goes in through a file name."""
    text = caller.next_line()
    arguments = ["sandbox", "--customer", customer, "--connector", CONNECTOR, "--json", "--timeout", "90", "--settle", "3"]
    if caller.actor:
        arguments += ["--actor", caller.actor]
    answer = newo(arguments[:1] + [text if not text.startswith("-") else " " + text] + arguments[1:])
    caller.actor = answer.get("actor_id") or caller.actor
    caller.session = answer.get("session_id") or caller.session
    caller.turns.append({"user": text, "agent": "\n".join(answer.get("responses") or []), "seconds": round(answer.get("elapsed_ms", 0) / 1000, 1)})
    if not caller.actor or len(caller.turns) >= TURNS:
        caller.over = True


def play(cases, customer, at_once, round_s, tell=print, speak=say, sleep=time.sleep):
    """All cases, in waves of at_once; the results in the order of the cases."""
    results = {}
    side = [c for c in cases if not c.get("alone")]
    waves = [side[i:i + at_once] for i in range(0, len(side), at_once)] + [[c] for c in cases if c.get("alone")]
    for number, wave in enumerate(waves, 1):
        callers, count = [Caller(case) for case in wave], 0
        while any(not c.over for c in callers):
            count, start = count + 1, time.time()
            active = [c for c in callers if not c.over]
            with ThreadPoolExecutor(len(active)) as pool:
                list(pool.map(lambda c: speak(c, customer), active))
            took = time.time() - start
            wait = round_s if round_s is not None else FIRST_S + LINE_S * len(active)
            if any(not c.over for c in callers) and took < wait:
                sleep(wait - took)
            tell("wave %d of %d, round %d: %d callers, answers within %.0f s" % (number, len(waves), count, len(active), took))
        for caller in callers:
            results[caller.case["id"]] = caller.result()
    return [results[c["id"]] for c in cases]


def ran(customer, results):
    """Actions observed in each test session. Missing sessions or failed reads have no evidence."""
    def read(result):
        if not result["session"]:
            return result["id"], None
        try:
            done = subprocess.run([shutil.which("newo") or "newo", "logs", "--customer", customer,
                                   "--session-id", result["session"], "--type", "call", "--message", "ev=invoked",
                                   "--raw", "--max", "1000"], capture_output=True, text=True, encoding="utf-8", timeout=60)
        except (OSError, subprocess.SubprocessError):
            return result["id"], None
        if done.returncode:
            return result["id"], None
        found = re.findall(r"log_add\(user_id=[0-9a-f-]{36}, ev=invoked, detail=(\w+)", done.stdout)
        return result["id"], list(dict.fromkeys(t for t in found if t != "tool_session_report"))

    with ThreadPoolExecutor(min(8, max(1, len(results)))) as pool:
        return dict(pool.map(read, results))


def missing_tools(case, observed, contract):
    if observed is None:
        return list(case.get("tools", []))
    return [tool for tool in case.get("tools", []) if tool not in observed
            and contract.native.get(tool, {}).get("target") not in observed]


def chosen(cases, args):
    """The cases of this run and why."""
    if args.smoke:
        first, seen = [], set()
        for case in sorted(cases, key=lambda c: -len(set(c.get("tools", [])))):  # the fewest cases that touch the most tools
            new = set(case.get("tools", [])) - seen
            if len(first) < args.smoke and (new or not first):
                first.append(case)
                seen |= new
        first += [c for c in cases if c not in first][:max(0, args.smoke - len(first))]
        return [c for c in cases if c in first]
    want = {case_id(name) for name in (args.only or "").split(",") if name.strip()}
    unknown = want - {case_id(c["id"]) for c in cases}
    if unknown:
        sys.exit("No such case: %s" % ", ".join(sorted(unknown)))
    if args.failed:
        want |= {case_id(r["id"]) for r in load(args.failed)["results"] if r["failed"] or r["play_again"] or r.get("grade") == "Fail"}
    if args.tool:
        want |= {case_id(c["id"]) for c in cases if args.tool in c.get("tools", [])}
    return [c for c in cases if case_id(c["id"]) in want] if (args.only or args.failed or args.tool) else cases


def run(args):
    cases = load(args.file)
    wrong = problems(cases)
    if wrong:
        sys.exit("The cases are not ready:\n  " + "\n  ".join(wrong))
    settings = args.settings or ("platform/settings.json" if pathlib.Path("platform/settings.json").is_file() else None)
    if not args.chat_agent and str(values(load(settings) if settings else {}).get(CHAT_VERSION)).strip().lower() == "true":
        calls = [case["id"] for case in cases if not chat_only(case["id"])]
        cases = [case for case in cases if chat_only(case["id"])]
        if calls:
            print("%s is on: the sandbox reads the words of a chat. Left to the voice caller: %s" % (CHAT_VERSION, ", ".join(calls)))
        if not cases:
            sys.exit("No (T) case is left. No chat for customers: switch the setting off, install the contract, read the account again.")
    twice = [case["id"] for case in cases if case.get("two_calls")]
    if twice:
        print("Two calls of one person, which one chat cannot show. %s: %s" % (
            "Play both chats by hand (nfb-test, references/run.md, 8.2)" if args.chat_agent else "Left to the voice caller or a person", ", ".join(twice)))
        cases = [case for case in cases if not case.get("two_calls")]
    cases = chosen(cases, args)
    real = reachable(cases or [])
    if real and args.safe_numbers:
        safe = {case_id(name) for name in args.safe_numbers.split(",") if name.strip()}
        real = [name for name in real if case_id(name) not in safe]
    if real:
        sys.exit("Nothing was played. A phone number in %s may belong to somebody, and outside the test mode a text to it is really sent. Take one from "
                 "+1 650 555 0100 to 0199, in the dialog and in Test Users, and make the cases again. It belongs to nobody, or to the user, who wants the "
                 "text: --safe-numbers %s" % (", ".join(real), ",".join(real)))
    if not cases:
        sys.exit("No case is left with these choices.")
    if args.demo and len(cases) > DEMO:
        sys.exit("A demo agent has %d text checks at most. More cases belong to a real agent with its Flight Book." % DEMO)
    closed = "" if args.demo else book_state.gate(args.customer, len(cases))
    if closed:
        sys.exit(closed)
    if not newo(["auth", "status", "--json"]).get("signed_in"):
        sys.exit("The Newo CLI is not signed in. The user signs in once in the browser (newo login); without it the text run goes "
                 "through newo_request in groups of four (nfb-test, references/run.md, 8.2).")
    path = args.contract or ("platform/contract.json" if pathlib.Path("platform/contract.json").is_file() else None)
    contract = Contract(load_object(path, "the installed contract", "scenarios", "native_tools", "platform_tools") or {})
    at_once = max(1, min(args.at_once, MOST))
    started = time.time()
    results = play(cases, args.customer, at_once, args.round, tell=lambda line: print(line, flush=True))
    by_id = {case["id"]: case for case in cases}
    for _ in range(3):  # a tool can start after the last reply is already visible
        time.sleep(FIRST_S)
        actions = ran(args.customer, results)
        if not any(missing_tools(case, actions[case["id"]], contract) or
                   (case.get("no_action") and not set(actions[case["id"]] or []) - {"tool_end_conversation"}) for case in cases):
            break
    for result in results:
        case = by_id[result["id"]]
        observed = result["ran"] = actions[result["id"]]
        missing = missing_tools(case, observed, contract)
        if observed is None and (missing or case.get("no_action")):
            result["marks"].append("No session log evidence: verify the expected actions from this session before grading.")
            result["play_again"] = True
        elif missing and not result["play_again"]:
            result["failed"].append("ACTION NOT OBSERVED: %s" % ", ".join(missing))
        if case.get("no_action") and set(observed or []) - {"tool_end_conversation"}:
            result["failed"].append("AN ACTION TOO MANY: %s" % ", ".join(observed))
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started))
    kind = "smoke" if args.smoke else "part" if any((args.only, args.failed, args.tool)) else "full"
    data = {"customer": args.customer, "started": stamp, "at_once": at_once,
            "seconds": round(time.time() - started), "build": args.build, "run_id": args.run_id or stamp, "kind": kind,
            "channel": "chat", "results": results}
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    again, failed = [r["id"] for r in results if r["play_again"]], [r["id"] for r in results if r["failed"] and not r["play_again"]]
    print("%d cases in %d min %02d s, up to %d side by side -> %s" % (len(results), data["seconds"] // 60, data["seconds"] % 60, at_once, out))
    print("PLAY AGAIN, alone: %s" % (", ".join(again) or "none"))
    print("Words missing or forbidden, or no action: %s" % (", ".join(failed) or "none"))
    if any(value is None for value in actions.values()):
        print("The log did not answer: prove each message, text and booking yourself before a Success.")
    print("Now give them (show) to the separate helper that grades, with the criteria of their cases: this script does not grade.")
    return 0


def show(args):
    data = load(args.file)
    want = {case_id(name) for name in (args.only or "").split(",") if name.strip()}
    print("%s, %s, %d cases, %s" % (data["customer"], data["started"], len(data["results"]), data["kind"]))
    for result in data["results"]:
        if want and case_id(result["id"]) not in want:
            continue
        print("\n## %s · %s · session %s" % (result["id"], result["title"], result["session"]))
        for turn in result["turns"]:
            print("U: %s\nA: %s  [%s s]" % (turn["user"], turn["agent"].replace("\n", " / ") or "(no answer)", turn["seconds"]))
        if result.get("ran") is not None:
            print("Tools that ran: %s" % (", ".join(result["ran"]) or "none"))
        for line in result["marks"] + result["failed"]:
            print("!  " + line)
    return 0


def cells(args):
    from result_cells import HEADER_ROW, FIRST_ROW, GRADES, STATES, add_request, read, text_of
    data = load(args.file)
    grades = {case_id(name): grade for name, grade in load(args.grades).items()}
    found, sheet = read(args.read)
    ids = next((c for (r, c) in sorted(found) if r == HEADER_ROW and text_of(found, r, c).strip() == "ID"), None)
    if ids is None:
        sys.exit("Column ID of Test Cases is not in this read. Read the range Test Cases!A1:Z200.")
    rows = {case_id(text_of(found, r, c)): r for (r, c) in found if c == ids and r >= FIRST_ROW}
    results = {case_id(r["id"]): r for r in data["results"]}
    if len(results) != len(data["results"]):
        sys.exit("The run contains more than one result for the same case.")
    requests = []
    missing = [name for name in results if name not in grades]
    if missing:
        sys.exit("No grade yet: %s. Every case of the run gets one." % ", ".join(missing))
    for name, grade in grades.items():
        if name not in results or name not in rows:
            sys.exit("%s is not in %s" % (name, "the run" if name not in results else "the tab"))
        if grade.get("grade") not in GRADES + STATES:
            sys.exit("%s: the grade is one of %s" % (name, ", ".join(GRADES + STATES)))
        result = results[name]
        session = result["session"] or ""
        requests += add_request(found, sheet, "%s%d" % (args.column, rows[name] + 1), grade["grade"], session,
                                "none" if session else "", grade.get("comment", ""), " · ".join(filter(None, [data.get("build"), "chat"])))
        result.update(grade=grade["grade"], reason=grade.get("comment", ""))
    pathlib.Path(args.file).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(requests, ensure_ascii=False))
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("cases")
    one.add_argument("file")
    one.add_argument("-o", "--out", required=True)
    two = commands.add_parser("run")
    two.add_argument("file")
    two.add_argument("--customer", required=True)
    two.add_argument("-o", "--out", required=True)
    two.add_argument("--only")
    two.add_argument("--tool")
    two.add_argument("--failed")
    two.add_argument("--smoke", type=int, default=0)
    two.add_argument("--at-once", type=int, default=MOST)
    two.add_argument("--safe-numbers", help="cases whose phone number belongs to nobody, or to the user, who wants the text")
    two.add_argument("--round", type=float, help="seconds; without it: worked out from the number of callers")
    two.add_argument("--build", default="", help="ran timestamp of the install being tested")
    two.add_argument("--run-id", help="run column ID, shared with any manually recorded grades from this regression")
    two.add_argument("--settings", help="the settings of the agent, to see whether the chat version is on")
    two.add_argument("--chat-agent", action="store_true", help="the agent is for a chat only: play every case")
    two.add_argument("--demo", action="store_true", help="the few text checks of a demo agent, which has no test book")
    two.add_argument("--contract", help="installed contract for mapping native tools to their platform actions")
    three = commands.add_parser("show")
    three.add_argument("file")
    three.add_argument("--only")
    four = commands.add_parser("cells")
    four.add_argument("file")
    four.add_argument("grades")
    four.add_argument("read")
    four.add_argument("--column", required=True)
    args = parser.parse_args()
    if args.command == "cases":
        cases = make_cases(parse_dialogs(load(args.file)))
        pathlib.Path(args.out).write_text(json.dumps(cases, ensure_ascii=False, indent=1), encoding="utf-8")
        print("%d cases -> %s" % (len(cases), args.out))
        print("\n".join(problems(cases)) or "Read them once, then run.")
        return 0
    return {"run": run, "show": show, "cells": cells}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())

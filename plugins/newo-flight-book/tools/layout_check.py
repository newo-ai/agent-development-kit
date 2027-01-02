#!/usr/bin/env python3
"""The layout of each scenario: how long is the instruction that the model reads, what is too much in it, and what is missing?

  python3 layout_check.py settings.json [--instructions sent1.json sent2.json ...]

  settings.json    the same file as for health_check.py, which makes this check too (H49, H50, H51)
  --instructions   what the model really got in calls: answers of newo_request GET /api/v1/analytics/logs with log_types=operation,
                   message=update_session, per=1, max_chars 200000 and from_datetime, to_datetime around one of your own test calls that
                   went through every scenario (one answer for each scenario is enough). They can hold a caller's data: keep them private.
                   Without them the length is an estimate from the settings, and hidden values are missing in it

A layout is the list of blocks (role, style, scenario text, facts, hours, calendar ...) from which the instruction of a scenario is put together.
Three kinds, each with its own length (references/layouts.md of nfb-health-check). Lengths are characters of the instruction, without the tools.
Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import re
import sys

from contract_forge import CALENDAR, DAY, Contract, finish, listed, load, values

PRIVATE = "project_attributes_private_dynamic_"
LENGTH = {"menu": (6000, 6000), "questions": (10000, 12000), "booking": (13000, 15000)}
CALLED = {"menu": "a phone menu or a fixed script", "questions": "questions and messages", "booking": "a booking, an order or a form"}
# What one block may take; with the fixed texts of the template (about 2,100) the sum stays under the limit of its kind
SHARE = {"scenario_text": 6000, "business_context": 1500, "faq": 1000, "speaking_style": 1000, "speaking_style_short": 600, "business_brief": 400,
         "calendar": 2000, "working_schedule": 700, "standing_rules": 1500, "global_rules": 1000, "scenario_briefs": 800, "ivr_questions": 2500}
MORE = {"questions": {"scenario_text": 3500, "business_context": 2500, "faq": 1500}}  # no calendar and no booking steps: more room for facts
ACTION = re.compile(r"(?:^|_)(book|booking|reserv\w*|appoint\w*|availab\w*|order|schedul\w*|slots?|submit|purchase|payment|pay|cancel|resched\w*|visit|claim|application)(?:_|$)", re.I)
SEARCH = re.compile(r"knowledge|search|lookup_(?!caller|customer)|find_answer", re.I)
NOW = re.compile(r"business_open_now|\bopen (right )?now\b", re.I)
A_DAY = re.compile(r"\b(?:which|what|the|a|an exact|another|qué|el|welchen?|der|den) (?:day|date|weekday|día|fecha|tag|datum)\b|\bcalend[aá]r", re.I)
FACTS = ("business_context", "faq")
TO_SEARCH = ("faq", "business_context", "standing_rules")  # what is rarely asked can go into the knowledge base
NOT_IN_MENU = ("calendar", "faq", "business_context", "global_rules", "scenario_briefs")
SAME = 60  # a line of at least this length that stands twice is a repetition
NOTHING = re.compile(r"(?mi)^(?:#+ .*\n+(?:null|none|n/a)|- \*\*[^*\n]+:\*\* *(?:null|none|n/a))\s*$")
KEYS = {"faq": "project_attributes_faq", "business_brief": "project_business_story"}


def parsed(value):
    """A stored value as an object; it can be text, or the whole answer of get_agent_contract."""
    for _ in range(4):
        if isinstance(value, str) and value.strip()[:1] == "{":
            try:
                value = json.loads(value)
            except ValueError:
                return {}
        elif isinstance(value, dict) and "part" in value and "body" in value:
            value = value["body"]
        else:
            break
    return value if isinstance(value, dict) else {}


def sent(answers):
    """[(instruction, characters of the tools)] from answers of the log, whatever wraps them."""
    out = []
    for answer in answers:
        for item in listed(answer.get("items")) if isinstance(answer, dict) and "items" in answer else answer if isinstance(answer, list) else [answer]:
            if not isinstance(item, dict):
                continue
            given = item if "instructions" in item else {a.get("name"): a.get("value") for a in listed((item.get("data") or {}).get("arguments")) if isinstance(a, dict)}
            if isinstance(given.get("instructions"), str) and len(given["instructions"]) > 200:
                tools = given.get("tools") or ""
                out.append((given["instructions"], len(tools if isinstance(tools, str) else json.dumps(tools, ensure_ascii=False))))
    return out


def repeated(text):
    """Characters of the lines that stand there a second time."""
    seen, twice = set(), 0
    for line in (l.strip() for l in text.splitlines()):
        if len(line) >= SAME:
            twice += len(line) if line in seen else 0
            seen.add(line)
    return twice


def sizes(text, blocks, known):
    """{block: characters}, by the place where each block begins. Blocks that are not found are left out."""
    at, starts = 0, []
    for name in blocks:
        data = known.get(name) or {}
        if name == "scenario_text":
            mark = "<ActiveScenarioFullText"
        elif data.get("title"):
            mark = "# %s\n" % data["title"]
        else:
            mark = re.split(r"\[\[|\n", str(data.get("text") or ""))[0][:60] or {"open_now": "Whether the business is open right now", "standing_rules": "<StandingRules"}.get(name, "")
        found = text.find(mark, at) if mark else -1
        if found >= 0:
            starts.append((found, name))
            at = found + len(mark)
    ends = [s for s, _ in starts[1:]] + [len(text)]
    return {name: end - start for (start, name), end in zip(starts, ends)}


class Layouts:
    def __init__(self, settings, contract=None, answers=()):
        self.settings = settings
        self.contract = contract or Contract(parsed(settings.get(PRIVATE + "cv2_contract")))
        self.texts = parsed(settings.get(PRIVATE + "cv2_scenario_texts"))
        self.known = {k: v for k, v in (self.contract.data.get("blocks") or {}).items() if isinstance(v, dict)}
        self.sent, self.out = sent(answers), []

    def add(self, level, point, text):
        self.out.append((level, "%s  %s" % (point, text)))

    def get(self, name):
        value = str(self.settings.get(name) or "").strip()
        return "" if value == "***" else value

    def text_of(self, scenario):
        found = self.texts.get(scenario)
        return (str(found.get("title") or ""), str(found.get("body") or "")) if isinstance(found, dict) else ("", str(found or ""))

    def own_tools(self, scenario):
        phases = [p for p in listed((self.contract.scenarios.get(scenario) or {}).get("phases")) if isinstance(p, dict)]
        voice = self.contract.voice.get(scenario) if isinstance(self.contract.voice, dict) else None
        return [str(t) for t in listed(voice) + [p.get("native") or p.get("tool") for p in phases] if t]

    def kind(self, scenario, blocks):
        if {"ivr_questions", "ivr_how", "interview_role"} & set(blocks):
            return "menu"
        offered = [str(t) for t in listed(self.contract.voice.get("always"))] if isinstance(self.contract.voice, dict) else []
        mine = [t for t in self.own_tools(scenario) if t not in offered]  # a tool that is offered everywhere says nothing about this scenario
        return "booking" if any(ACTION.search(t) and not re.match(r"(send|note|record)_", t) for t in mine) else "questions"

    def estimate(self, scenario, blocks):
        """(characters, blocks whose length nobody knows)"""
        total, hidden, size = 0, [], {}
        for name in blocks:
            data, n = self.known.get(name) or {}, None
            if name == "scenario_text":
                n = len("".join(self.text_of(scenario)))
            elif data.get("text"):
                n = len(str(data["text"]))
            elif name == "business_context" and not self.get(PRIVATE + "business_context"):
                n = None
            else:
                source = data.get("attr") or KEYS.get(name) or PRIVATE + name
                n = len(self.get(source)) if source in self.settings and str(self.settings[source]).strip() != "***" else None
            if n is None:
                hidden.append(name)
            else:
                size[name] = n
                total += n
        return total, hidden, size

    def real(self, scenario, blocks):
        """The longest instruction of this scenario in the calls: its title stands in it."""
        title, body = self.text_of(scenario)
        first = body.strip()[:80]
        if "scenario_text" in blocks:
            mine = [s for s in self.sent if (title and title.strip() in s[0]) or (len(first) > 40 and first in s[0])]
        else:
            mine = [s for s in self.sent if "<ActiveScenarioFullText" not in s[0]]
        return max(mine, key=lambda s: len(s[0]), default=None)

    def length(self, scenario, kind, blocks):
        goal, limit = LENGTH[kind]
        real, twice, empty, tools = self.real(scenario, blocks), 0, 0, ""
        if real:
            total, size, hidden = len(real[0]), sizes(real[0], blocks, self.known), []
            twice, empty = repeated(real[0]), len(NOTHING.findall(real[0]))
            tools = " and %s more for the tools" % number(real[1]) if real[1] else ""
        else:
            total, hidden, size = self.estimate(scenario, blocks)
        about = "%s%s characters%s" % ("" if real else "at least " if hidden else "about ", number(total), tools)
        share = {**SHARE, **MORE.get(kind, {})}
        large = sorted(((n - share[b], b, n) for b, n in size.items() if b in share and n > share[b]), reverse=True)
        cut = ", ".join("%s %s (up to %s)" % (b, number(n), number(share[b])) for _, b, n in large[:4])
        what = "%s, %s: %s; " % (scenario, CALLED[kind], about)
        if total > limit:
            self.add("LOOK", "H49", what + "the limit is %s. ASK THE USER before you go on (layouts.md, \"Above the limit\"). %s%s" % (
                number(limit), "Too long: %s" % cut if cut else "No single block is too long: take out the ones this scenario does not need", way_out([b for _, b, _ in large])))
        elif total > goal:
            self.add("LOOK", "H49", what + "right up to %s, better up to %s%s" % (number(limit), number(goal), ". Longest: %s" % cut if cut else ""))
        elif hidden:
            self.add("LOOK", "H49", what + "not counted: %s. Give the instruction of a call (--instructions)" % ", ".join(hidden))
        if twice:
            self.add("LOOK", "H50", "%s: %s characters stand there twice, word for word" % (scenario, number(twice)))
        if empty > 2:
            self.add("LOOK", "H50", "%s: %d headings or lines hold only \"null\"" % (scenario, empty))
        if real:
            for block in ("calendar", "working_schedule", "business_context"):
                if block in blocks and size.get(block, 0) < 60 and not (block == "business_context" and "faq" in size):
                    self.add("RED", "H51", "%s: the block %s is in the layout and came to the model empty" % (scenario, block))
        return bool(real)

    def superfluous(self, scenario, kind, blocks):
        if kind == "menu":
            extra = [b for b in NOT_IN_MENU if b in blocks]
            if extra:
                self.add("LOOK", "H50", "%s is a phone menu or a fixed script and carries %s: it needs none of them to route" % (scenario, ", ".join(extra)))
        faq, context = self.get(KEYS["faq"]), self.get(PRIVATE + "business_context")
        if set(FACTS) <= set(blocks) and len(faq) > 300 and (not context or faq[:200] in context):
            self.add("LOOK", "H50", "%s: the questions and answers (%s characters) stand in the block faq, and the block business_context holds them as well. "
                     "After a change of the FAQ the two can differ until the next install. Keep one of the two" % (scenario, number(len(faq))))
        if len(faq) > {**SHARE, **MORE.get(kind, {})}["faq"] and "faq" in blocks and any(SEARCH.search(t) for t in self.all_tools(scenario)):
            self.add("LOOK", "H50", "%s: %s characters of questions and answers in the instruction, and the agent can search its knowledge base. "
                     "Keep the ten that callers ask most, move the rest" % (scenario, number(len(faq))))

    def all_tools(self, scenario):
        return [str(t) for t in self.contract.tools_of(scenario)]

    def missing(self, scenario, kind, blocks):
        def red(text):
            self.add("RED", "H51", "%s: %s" % (scenario, text))

        def look(text):
            self.add("LOOK", "H51", "%s: %s" % (scenario, text))

        has = set(blocks)
        phases = json.dumps((self.contract.scenarios.get(scenario) or {}).get("phases") or [], ensure_ascii=False) + self.text_of(scenario)[1]
        if not {"role", "interview_role"} & has:
            red("no block says who the agent is (role)")
        if not {"turn_rules", "interview_rules"} & has:
            red("no rules for every turn (turn_rules): long answers, invented facts, \"done\" before it is done")
        if not {"speaking_style", "speaking_style_short"} & has:
            look("no speaking style: the agent sounds like another person here")
        if kind == "menu":
            return
        if "scenario_text" not in has:
            red("the text of the scenario itself is not in the layout (scenario_text): none of its steps reaches the model")
        if "anti_jailbreak" not in has:
            look("nothing says how to answer \"are you a person?\" (anti_jailbreak)")
        search = any(SEARCH.search(t) for t in self.all_tools(scenario))
        if not has & set(FACTS) and not search:
            (look if kind == "booking" or "business_brief" in has else red)("no facts about the business and no search in the knowledge base: a question is answered with a guess, or not at all")
        elif not has & set(FACTS) | (has & {"business_brief"}):
            look("not even a few sentences about the business (business_brief): every small question costs a search")
        brings = {str(b) for t in self.own_tools(scenario) for b in listed((self.contract.native.get(t) or {}).get("needs_context"))}
        days = kind == "booking" and ("calendar" in brings or DAY.search(phases) or A_DAY.search(phases))
        if days and "calendar" not in has:
            red("a day is agreed here and the calendar is not in the layout: the agent asks for the date, or says a wrong one")
        elif "calendar" in has and CALENDAR in self.settings and self.get(CALENDAR).lower() not in ("true", "1"):
            (red if days else look)("the calendar is in the layout and not computed: %s is not True" % CALENDAR)
        if days and "working_schedule" not in has:
            red("a day is agreed here and the opening hours are not in the layout (working_schedule): a time outside them is offered or accepted")
        elif "open_now" not in has and NOW.search(phases):
            look("the steps depend on whether the business is open now, and open_now is not in the layout")

    def brackets(self, blocks):
        """The blocks use settings; an empty one leaves a hole in the sentence ("Speak  by default")."""
        for name in dict.fromkeys(blocks):
            for ref in dict.fromkeys(re.findall(r"\[\[((?:project|customer)_[a-z0-9_]+)\]\]", str((self.known.get(name) or {}).get("text") or ""))):
                if ref in self.settings and str(self.settings[ref]).strip() != "***" and not self.get(ref):
                    self.add("RED", "H51", "the block %s uses [[%s]] and the setting is empty: the sentence that reaches the model has a hole" % (name, ref))

    def run(self):
        every, bare, measured, seen = [], [], 0, 0
        for scenario in self.contract.scenarios:
            blocks = self.contract.blocks_of(scenario)
            if blocks is None:
                if listed((self.contract.scenarios.get(scenario) or {}).get("phases")):
                    bare.append(scenario)
                continue
            blocks = list(dict.fromkeys(blocks))
            seen, every = seen + 1, every + blocks
            kind = self.kind(scenario, blocks)
            measured += self.length(scenario, kind, blocks)
            self.superfluous(scenario, kind, blocks)
            self.missing(scenario, kind, blocks)
        self.brackets(every)
        if seen:
            for scenario in bare:
                self.add("RED", "H51", "%s: no layout belongs to it, so the whole old instruction goes to the model, several times as long and without its calendar. "
                         "Name one in scenario_layouts of the layer" % scenario)
        if seen and "working_schedule" not in every and "ivr_questions" not in every and "interview_role" not in every:
            self.add("LOOK", "H51", "no layout has the opening hours (working_schedule): \"when are you open?\" has no sure answer")
        if self.contract.scenarios and not seen:
            self.add("LOOK", "H49", "the contract has no layouts: the whole instruction of an older template goes to the model. Its length: --instructions")
        return merged(self.out), seen - measured


def way_out(blocks):
    """What the user can be offered for the blocks that are too long."""
    move, short = [b for b in blocks if b in TO_SEARCH], [b for b in blocks if b not in TO_SEARCH]
    return "".join(". %s: %s" % (how, ", ".join(names)) for how, names in (("What is rarely asked goes into the knowledge base", move), ("Shorten or split", short)) if names)


def merged(found):
    """The same finding in several scenarios is one line."""
    groups = {}
    for level, text in found:
        point, rest = text.split("  ", 1)
        name, mark, what = rest.partition(": ")
        key = (level, point, what) if mark and re.fullmatch(r"\w+", name) else (level, point, rest)
        groups.setdefault(key, []).append(name if key[2] == what and mark else "")
    return [(level, "%s  %s" % (point, "%s: %s" % (", ".join(names), what) if names[0] else what)) for (level, point, what), names in groups.items()]


def number(n):
    return format(n, ",")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("settings")
    parser.add_argument("--instructions", nargs="*", default=[])
    args = parser.parse_args()
    found, left = Layouts(values(load(args.settings)), answers=[load(p) for p in args.instructions]).run()
    if left:
        print("%d scenarios are an estimate: give the instruction of a call (--instructions)" % left)
    return finish(found, "" if found else ". Every layout is short enough and complete.")


if __name__ == "__main__":
    sys.exit(main())

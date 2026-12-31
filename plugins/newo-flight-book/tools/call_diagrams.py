#!/usr/bin/env python3
"""Draw the diagrams a business user sees before choosing what the agent does, and later what came out of it.

    python3 call_diagrams.py levels   spec.json <folder>   AS-IS and each TO-BE, with its benefits
    python3 call_diagrams.py position spec.json <folder>   AI first, AI second, AI behind your IVR
    python3 call_diagrams.py result   spec.json <folder>   before and after, with the numbers of a test run or of live calls ("run")
    python3 call_diagrams.py map      spec.json <folder>   the scenarios of the agent and what is ready ("map")
    python3 call_diagrams.py text     spec.json            the levels as a Markdown table, no pictures
    python3 call_diagrams.py picture  <name>               a ready picture as JSON, to adapt it to another business

Every command that draws writes one SVG per diagram and one HTML page with all of them, one under the other.
Gray is what the business has today, blue is AI. The picture stays the same, only the colours change.

spec.json, with the words of this business (examples: two or three each, up to 40 characters):
    {"picture": "support", "today": ["Your front desk", "Answers and routes"],
     "general": ["Opening hours", "Prices", "Which insurance you take"],
     "caller_specific": ["Move my appointment", "My test results"],
     "complex": ["A complaint about a treatment"]}

"picture" is the kind of business. It decides who calls, who answers, the boxes, the levels and the benefits:
    support        a call center or a large organization: TO-BE 1 AI IVR, TO-BE 2, TO-BE 3 (the default)
    restaurant     Guest, AI Host; boxes: general, booking, orders (leave out "orders" when there are none)
    medical        Patient, AI Patient Coordinator; boxes: general, booking; fewer than about 20 locations
    home_services  Customer, AI Service Coordinator; boxes: general, booking
    appointments   Client, AI Receptionist: any other business that sells visits, classes or meetings
or your own object in the form that the command "picture" prints. All but "support" have two levels.

Optional: "systems": "Booking system"; "shares": {"2": [20, 40], "3": [40, 70]}, the share of all inquiries that the
AI resolves on that TO-BE, in percent; "parts": {"general": [10, 15]}, the share of one box in all calls. The AI
never resolves more than the boxes it takes: a ready estimate is lowered to them, your own number above them is refused;
"benefits": {"1": "..."}, your own text for this business, up to 330 characters, {share} is replaced by the share;
"labels": {"Caller": "...", ...}, a translation of any fixed text;
"run": {"name": "First test run, 12 May", "general": [5, 6], "caller_specific": [4, 5], "level": 2}, passed and all test cases of
the TO-BE that was built; "live": true when the numbers are measured in live calls and not in tests;
"map": [["Book a table", "ready", "3 of 3 tests"], ["Change a booking", "in work", ""], ["Private dining", "next", ""]].

Standard library only. Python 3.8 or newer.
"""
import json
import os
import sys
import unicodedata
from html import escape

FIXED = (
    "AS-IS", "how calls go today", "Benefits", "resolves", "Human team resolves", "Knowledge base",
    "AI resolution rate", "of all inquiries (estimate)", "You have it today", "AI", "AI, the upper estimate",
    "AI first", "AI second", "AI behind your IVR", "Answers every call", "Human team", "Takes what the AI passes on",
    "Answers first", "Busy, no answer, after hours", "Your IVR", "Press 1, press 2", "Takes the options you choose",
    "Takes the other options", "Level", "Call routing", "of all calls", "Before", "After", "Before and after",
    "of the test inquiries resolved by the AI", "tests passed", "handed to a person correctly", "A test run, not live calls yet.",
    "of all inquiries resolved by the AI", "resolved", "Measured in live calls.",
    "What your agent can do", "ready", "in work", "next")


def _picture(caller, ai, does, blocks, levels, who=None):
    return {"caller": caller, "ai": ai, "ai_does": does, "who": who or ai,
            "blocks": [dict(zip(("key", "title", "from", "part", "system", "optional"), b)) for b in blocks],
            "levels": [dict(zip(("what", "share", "benefits"), x)) for x in levels]}


KNOWS = "Knowledge base"
PICTURES = {
    "support": _picture("Caller", "AI IVR", "Greets and routes", (
        ("general", "General inquiries", 2, None, KNOWS), ("caller_specific", "Caller-specific inquiries", 3, None, None),
        ("complex", "Complex inquiries", 9, None, None)), (
        ("AI IVR", [0, 0], "Callers dislike press-1 menus: many press 0 or say \"Operator\" at once, and your operators fill up "
         "with calls for other departments. With the AI IVR people simply say what they need. It is a pleasant, modern "
         "conversation, and the call reaches the right place the first time."),
        ("AI IVR + general inquiries", [20, 40], "Takes {share} of the load off your operators. At peak hours, when the lines are "
         "full and nobody can take one more call, people get their answer at once: faster support, more sales, and no "
         "loyalty lost in a queue."),
        ("AI IVR + general and caller-specific inquiries", [40, 70], "You sell even more and support even better: {share} of the "
         "inquiries no longer need an operator, at any hour. Your people get time for the work where a person matters.")),
        "AI Support Agent"),
    "restaurant": _picture("Guest", "AI Host", "Greets and helps", (
        ("general", "General inquiries", 1, [10, 15], KNOWS), ("booking", "Table booking", 1, [40, 45], None),
        ("orders", "Delivery and pickup orders", 1, [10, 15], "Order system", True),
        ("caller_specific", "Changes and cancellations", 2, [20, 30], None),
        ("complex", "Large groups, private dining", 9, [5, 10], None)), (
        ("AI Host for questions and new bookings", [60, 70], "Every call is answered, in the rush and after closing. A new guest books at "
         "once instead of calling the next restaurant, and your host stays with the guests in the room. Our estimate: "
         "10-20% more bookings at peak hours."),
        ("AI Host also for changes and cancellations", [85, 95], "Almost every call is resolved. Guests change or cancel at any hour, so a "
         "free table goes back on sale in time. Your team takes only what deserves a person: large groups, private "
         "dining, a special evening."))),
    "medical": _picture("Patient", "AI Patient Coordinator", "Greets and helps", (
        ("general", "General inquiries", 1, [15, 20], KNOWS), ("booking", "New appointments", 1, [30, 40], None),
        ("caller_specific", "Existing patients", 2, [25, 35], None), ("complex", "Complex inquiries", 9, [10, 20], None)), (
        ("AI Patient Coordinator for questions and new appointments", [45, 60], "New patients book at once, day and night, instead of waiting "
         "in a queue or leaving a voicemail. Our estimate: 10-20% more bookings at peak hours."),
        ("AI Patient Coordinator also for existing patients", [70, 90], "Patients move, cancel or check a visit without waiting, and a freed "
         "time is filled again. The front desk has time for the patients in the office, and for the calls that need a person."))),
    "home_services": _picture("Customer", "AI Service Coordinator", "Greets and helps", (
        ("general", "General inquiries", 1, [10, 20], KNOWS), ("booking", "New jobs", 1, [40, 50], None),
        ("caller_specific", "Existing jobs", 2, [20, 30], None), ("complex", "Complex inquiries", 9, [10, 15], None)), (
        ("AI Service Coordinator for questions and new jobs", [50, 70], "Every request is taken at once: at night, at the weekend, and while "
         "your people are on a job. A customer with a leak goes with the company that answers. Our estimate: 10-20% more "
         "booked jobs at peak hours."),
        ("AI Service Coordinator also for existing jobs", [75, 90], "\"When does the technician come?\" is answered in seconds, and visits are "
         "moved without a call back. Your office plans the day instead of answering the phone."))),
    "appointments": _picture("Client", "AI Receptionist", "Greets and helps", (
        ("general", "General inquiries", 1, [15, 25], KNOWS), ("booking", "New bookings", 1, [35, 45], None),
        ("caller_specific", "Changes and cancellations", 2, [20, 30], None), ("complex", "Complex inquiries", 9, [5, 15], None)), (
        ("AI Receptionist for questions and new bookings", [50, 70], "Nobody hears a busy line or a voicemail. New clients book at once, also in "
         "the evening and while you are with a client. Our estimate: 10-20% more bookings at peak hours."),
        ("AI Receptionist also for changes and cancellations", [80, 95], "Clients move or cancel by themselves at any hour, and the freed time is "
         "sold again. You and your team work without the phone ringing."))),
}
GRAY, BLUE = ("#EFEFEF", "#8A8A8A", "#333333", "#5E5E5E"), ("#C7E0F7", "#185FA5", "#0C447C", "#124F8A")
BENEFIT = "#A3421F"
WIDTH, FONT = 680, "Manrope, 'General Sans', Arial, sans-serif"


class SpecError(ValueError):
    pass


def width(text, size=12):
    """A careful estimate of the drawn width in pixels."""
    wide = sum(1 for c in text if unicodedata.east_asian_width(c) in "WF")
    return size * (wide + 0.56 * (len(text) - wide))


def wrap(text, room, size=12):
    lines, line = [], ""
    for word in text.split():
        longer = (line + " " + word).strip()
        if line and width(longer, size) > room:
            lines.append(line)
            line = word
        else:
            line = longer
    return lines + [line]


def _pair(pair):
    return (isinstance(pair, list) and len(pair) == 2 and all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in pair)
            and 0 <= pair[0] <= pair[1] <= 100)


def fixed_texts(pic):
    return (FIXED + tuple("TO-BE %d" % (n + 1) for n in range(len(pic["levels"]))) + (pic["caller"], pic["ai"], pic["ai_does"], pic["who"])
            + tuple(t for b in pic["blocks"] for t in (b["title"], b.get("system")) if t is not None) + tuple(x["what"] for x in pic["levels"]))


def read_picture(name):
    if isinstance(name, str):
        if name not in PICTURES:
            raise SpecError('"picture" is one of %s, or your own object' % ", ".join(PICTURES))
        return json.loads(json.dumps(PICTURES[name]))
    try:
        pic = dict(name, who=name.get("who") or name["ai"])
        fixed_texts(pic)
        ok = (1 <= len(pic["levels"]) <= 3 and 2 <= len(pic["blocks"]) <= 6 and all(_pair(x["share"]) for x in pic["levels"])
              and all(isinstance(b["key"], str) and isinstance(b["from"], int) and (not b.get("part") or _pair(b["part"])) for b in pic["blocks"])
              and all(isinstance(t, str) and t.strip() for t in fixed_texts(pic) + tuple(x["benefits"] for x in pic["levels"])))
    except (AttributeError, KeyError, TypeError):
        ok = False
    if not ok:
        raise SpecError('your own "picture" needs the form that "call_diagrams.py picture restaurant" prints')
    return pic


def read(spec):
    if not isinstance(spec, dict):
        raise SpecError("the file must hold one JSON object")
    pic = read_picture(spec.get("picture", "support"))
    today = spec.get("today")
    if not (isinstance(today, list) and len(today) == 2 and all(isinstance(t, str) and t.strip() for t in today)):
        raise SpecError('"today" needs two texts: who answers now and how, ["Your front desk", "Answers and routes"]')
    pic["blocks"] = [b for b in pic["blocks"] if not b.get("optional") or b["key"] in spec]
    for block in pic["blocks"]:
        key, items = block["key"], spec.get(block["key"])
        if not (isinstance(items, list) and 1 <= len(items) <= 3 and all(isinstance(t, str) and t.strip() for t in items)):
            raise SpecError('"%s" needs one to three examples in the words of this business (%s)' % (key, block["title"]))
        for item in items:
            if len(item) > 40:
                raise SpecError('"%s": "%s" is longer than 40 characters' % (key, item))
    count = len(pic["levels"])
    keys = [b["key"] for b in pic["blocks"]]
    for key, pair in spec.get("parts", {}).items():
        if key not in keys or not _pair(pair):
            raise SpecError('"parts" is {"general": [low, high]} in percent, for %s' % ", ".join(keys))
        pic["blocks"][keys.index(key)]["part"] = pair
    most = []  # the calls of the boxes that the AI takes on each TO-BE; None when a box has no share
    for n, level in enumerate(pic["levels"], 1):
        taken = [b.get("part") for b in pic["blocks"] if b["from"] <= n]
        most.append([min(100, sum(part[i] for part in taken)) for i in (0, 1)] if taken and all(taken) else None)
        if most[-1]:
            level["share"] = [min(pair) for pair in zip(level["share"], most[-1])]
    for level, pair in spec.get("shares", {}).items():
        if level not in [str(n + 1) for n in range(count)] or not _pair(pair):
            raise SpecError('"shares" is {"2": [low, high]} in percent, for TO-BE 1 to %d' % count)
        if not any(b["from"] <= int(level) for b in pic["blocks"]) and pair[1]:
            raise SpecError('"shares": the AI resolves nothing on TO-BE %s, it only routes' % level)
        limit = most[int(level) - 1]
        if limit and pair[1] > limit[1]:
            raise SpecError('"shares": TO-BE %s says %g%%, but the boxes the AI takes there are at most %g%% of all calls. Correct "shares" or "parts"' % (
                level, pair[1], limit[1]))
        pic["levels"][int(level) - 1]["share"] = pair
    for a, b in zip(range(count), range(1, count)):
        if any(pic["levels"][b]["share"][i] < pic["levels"][a]["share"][i] for i in (0, 1)):
            raise SpecError("TO-BE %d includes TO-BE %d, so its share cannot be lower (level %d)" % (b + 1, a + 1, b + 1))
    for level, text in spec.get("benefits", {}).items():
        if level not in [str(n + 1) for n in range(count)] or not isinstance(text, str) or not text.strip() or len(text) > 330:
            raise SpecError('"benefits" is {"1": "a text of up to 330 characters"}, for TO-BE 1 to %d' % count)
        pic["levels"][int(level) - 1]["benefits"] = text
    known = fixed_texts(pic)
    labels = spec.get("labels", {})
    unknown = sorted(set(labels) - set(known))
    if unknown:
        raise SpecError("unknown label: " + ", ".join(unknown))
    return dict(spec, pic=pic, labels=dict({t: t for t in known}, **labels), systems=spec.get("systems", "CRM, ERP"))


def percent(low, high):
    return "0%" if high == 0 else "~%g%%" % low if low == high else "~%g-%g%%" % (low, high)


def share(spec, level):
    """The share as text and as two numbers. The AS-IS picture and an AI IVR resolve nothing."""
    low, high = spec["pic"]["levels"][level - 1]["share"] if level else (0, 0)
    return percent(low, high), low, high


class Drawing:
    def __init__(self, title):
        self.title, self.parts = title, []

    def text(self, x, y, text, size=12, fill="#5E5E5E", bold=False, middle=True):
        self.parts.append('<text x="%g" y="%g" font-size="%d" fill="%s"%s%s>%s</text>' % (
            x, y, size, fill, ' font-weight="600"' if bold else "", ' text-anchor="middle"' if middle else "", escape(text)))

    def box(self, x, y, w, h, title, notes=(), color=GRAY, who=""):
        """notes: a list of lines, each wrapped to the box; after an example box's examples, who resolves them in bold."""
        fill, stroke, dark, light = color
        heads = wrap(title, w - 16, 14)
        lines = [(piece, False) for note in notes for piece in wrap(note, w - 16)]
        lines += [(piece, True) for piece in wrap(who, w - 24)] if who else []
        self.parts.append('<rect x="%g" y="%g" width="%g" height="%g" rx="8" fill="%s" stroke="%s"/>' % (
            x, y, w, h, fill, stroke))
        top = y + (h - 18 * len(heads) - 17 * len(lines)) / 2
        for i, line in enumerate(heads):
            self.text(x + w / 2, top + 18 * i + 14, line, 14, dark, True)
        for i, (line, bold) in enumerate(lines):
            self.text(x + w / 2, top + 18 * len(heads) + 17 * i + 12, line, 12, dark if bold else light, bold)

    def arrow(self, x1, x2, y):
        self.parts.append('<path d="M%g %gH%g M%g %gl6 5l-6 5" fill="none" stroke="#777777" stroke-width="1.5"/>' % (
            x1, y, x2, x2 - 6, y - 5))

    def link(self, x1, x2, y):
        self.parts.append('<path d="M%g %gH%g" fill="none" stroke="#8A8A8A" stroke-dasharray="4 3"/>' % (x1, y, x2))

    def svg(self, height):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %g" width="100%%" role="img" font-family="%s">'
                "<title>%s</title><rect width=\"%d\" height=\"%g\" fill=\"#FFFFFF\"/>%s</svg>\n") % (
                    WIDTH, height, FONT, escape(self.title), WIDTH, height, "".join(self.parts))


def box_height(title, notes, who, w):
    lines = sum(len(wrap(n, w - 16)) for n in notes) + len(wrap(who, w - 24))
    return 18 * len(wrap(title, w - 16, 14)) + 17 * lines + 20


HATCH = ('<defs><pattern id="%s" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<rect width="7" height="7" fill="#C7E0F7"/><rect width="3" height="7" fill="#FFFFFF"/></pattern></defs>')


def bar(d, y, low, high, name, height=14):
    """The part the AI resolves for sure in the colour of the AI boxes, the part up to the upper estimate hatched."""
    room = WIDTH - 32
    d.parts.append(HATCH % name)
    d.parts.append('<rect x="16" y="%g" width="%g" height="%g" rx="3" fill="#EFEFEF" stroke="#BBBBBB"/>' % (y, room, height))
    if high > low:
        d.parts.append('<rect x="16" y="%g" width="%g" height="%g" rx="3" fill="url(#%s)" stroke="#185FA5"/>' % (
            y, room * high / 100, height, name))
    if low:
        d.parts.append('<rect x="16" y="%g" width="%g" height="%g" rx="3" fill="#C7E0F7" stroke="#185FA5"/>' % (y, room * low / 100, height))


def legend(d, y, items):
    x = 16
    for fill, stroke, label in items:
        d.parts.append('<rect x="%g" y="%g" width="12" height="12" rx="2" fill="%s" stroke="%s"/>' % (x, y - 10, fill, stroke))
        d.text(x + 18, y, label, middle=False)
        x += 42 + width(label)


def heading(d, title):
    y = 16
    for line in wrap(title, WIDTH - 32, 16):
        d.text(16, y + 16, line, 16, "#1C090A", True, False)
        y += 22
    return y


def benefit_lines(spec, level):
    text = spec["pic"]["levels"][level - 1]["benefits"].replace("{share}", share(spec, level)[0].lstrip("~"))
    return wrap("%s: %s" % (spec["labels"]["Benefits"], text), WIDTH - 40, 13)


def draw_level(spec, level):
    t, pic = spec["labels"], spec["pic"]
    d = Drawing("%s: %s" % ((t["TO-BE %d" % level], t[pic["levels"][level - 1]["what"]]) if level else (t["AS-IS"], t["how calls go today"])))
    y = heading(d, d.title)
    if level:
        for line in benefit_lines(spec, level):
            d.text(16, y + 16, line, 13, BENEFIT, middle=False)
            y += 18
        y += 4
    top = y = y + 12
    rows, resolves = [], "%s %s" % (t[pic["who"]], t["resolves"])
    for block in pic["blocks"]:
        ai = level >= block["from"]
        title = t[block["title"]] + (" (%s)" % percent(*block["part"]) if block.get("part") else "")
        # The height never depends on the level, so the pictures line up.
        h = max(box_height(title, spec[block["key"]], w, 256) for w in (resolves, t["Human team resolves"]))
        rows.append((y, h, title, spec[block["key"]], resolves if ai else t["Human team resolves"], ai, block.get("system")))
        y += h + 14
    bottom = y - 14
    middle = (top + bottom) / 2
    d.box(16, middle - 24, 84, 48, t[pic["caller"]])
    d.arrow(103, 121, middle)
    if level:
        d.box(124, top, 132, bottom - top, t[pic["ai"]], [t[pic["ai_does"]]], BLUE)
    else:
        d.box(124, top, 132, bottom - top, spec["today"][0], [spec["today"][1]])
    for y, h, title, notes, who, ai, system in rows:
        d.arrow(259, 295, y + h / 2)
        d.box(298, y, 256, h, title, notes, BLUE if ai else GRAY, who)
        if ai:
            system = t.get(system, system) if system else spec["systems"]
            tall = min(h, max(40, 17 * len(wrap(system, 80)) + 18))
            d.link(556, 572, y + h / 2)
            d.parts.append('<rect x="574" y="%g" width="96" height="%g" rx="8" fill="#FFFFFF" stroke="#BBBBBB"/>' % (
                y + (h - tall) / 2, tall))
            lines = wrap(system, 80)
            for i, line in enumerate(lines):
                d.text(622, y + h / 2 - 17 * (len(lines) - 1) / 2 + 17 * i + 4, line)
    text, low, high = share(spec, level)
    y = bottom + 34
    d.text(16, y, "%s: %s %s" % (t["AI resolution rate"], text, t["of all inquiries (estimate)"])
           if high else "%s: %s" % (t["AI resolution rate"], text), 14, "#0C447C" if high else "#333333", True, False)
    name = "upto%d" % level
    bar(d, y + 10, low, high, name)
    y += 44
    items = [(GRAY[0], GRAY[1], t["You have it today"]), (BLUE[0], BLUE[1], t["AI"])]
    legend(d, y, items + ([("url(#%s)" % name, BLUE[1], t["AI, the upper estimate"])] if high > low else []))
    return d.svg(y + 18)


def draw_result(spec):
    """Before and after, by kind of inquiry: what the AI resolved in a test run, or in live calls. The picture says which of the two."""
    t, run, blocks = spec["labels"], spec.get("run"), spec["pic"]["blocks"]
    rows = [(b, run[b["key"]]) for b in blocks if b["key"] in run] if isinstance(run, dict) else []
    if not rows or not str(run.get("name", "")).strip() or not all(
            isinstance(n, list) and len(n) == 2 and all(type(x) is int for x in n) and 0 <= n[0] <= n[1] and n[1] for _, n in rows):
        raise SpecError('"run" needs {"name": "First test run, 12 May", "general": [passed, all]} with the numbers of the Test Cases tab')
    unknown = sorted(set(run) - {b["key"] for b in blocks} - {"name", "level", "live"})
    if unknown:  # left out in silence, its failed cases would make the result look better
        raise SpecError('"run": no box is named %s. The boxes of this picture: %s' % (", ".join(unknown), ", ".join(b["key"] for b in blocks)))
    live = run.get("live", False)
    if not isinstance(live, bool):
        raise SpecError('"run": "live" is true or false')
    level = run.get("level", len(spec["pic"]["levels"]))
    if type(level) is not int or not 1 <= level <= len(spec["pic"]["levels"]):
        raise SpecError('"run": "level" is the number of the TO-BE that was built')
    # A passed case that ends with a person is a correct hand-over, not an inquiry the AI resolved.
    passed, cases = sum(n[0] for b, n in rows if b["from"] <= level), sum(n[1] for _, n in rows)
    d = Drawing("%s: %s" % (t["Before and after"], run["name"]))
    y = heading(d, d.title) + 26
    d.text(16, y, "%s: 0%%" % t["Before"], 14, "#333333", True, False)
    bar(d, y + 10, 0, 0, "before")
    y += 56
    done = round(100 * passed / cases)
    d.text(16, y, "%s: %d%% %s (%d / %d)" % (t["After"], done, t["of all inquiries resolved by the AI" if live else "of the test inquiries resolved by the AI"], passed, cases), 14, "#0C447C", True, False)
    bar(d, y + 10, done, done, "after")
    y += 44
    for block, (good, every) in rows:
        ai = block["from"] <= level
        d.box(16, y, WIDTH - 32, 46, t[block["title"]], ["%d / %d %s" % (good, every, t["resolved" if live else "tests passed"] if ai else t["handed to a person correctly"])],
              BLUE if ai else GRAY)
        y += 56
    d.text(16, y + 10, t["Measured in live calls." if live else "A test run, not live calls yet."], middle=False)
    return d.svg(y + 26)


def draw_map(spec):
    """The scenarios of the agent, three in a row: ready is filled, in work is hatched, next is white."""
    t, rows = spec["labels"], spec.get("map")
    if not (isinstance(rows, list) and 1 <= len(rows) <= 15 and all(
            isinstance(r, list) and len(r) == 3 and all(isinstance(x, str) for x in r) and r[0].strip() and len(r[0]) <= 40
            and len(r[2]) <= 40 and r[1] in ("ready", "in work", "next") for r in rows)):
        raise SpecError('"map" is a list of up to 15 [scenario, "ready" or "in work" or "next", note], up to 40 characters each')
    d = Drawing(t["What your agent can do"])
    y = heading(d, d.title) + 12
    d.parts.append(HATCH % "work")
    d.box(16, y, WIDTH - 32, 50, t[spec["pic"]["ai"]], [], BLUE)
    y += 62
    fills = {"ready": BLUE, "in work": ("url(#work)",) + BLUE[1:], "next": ("#FFFFFF",) + GRAY[1:]}
    for i in range(0, len(rows), 3):
        line = rows[i:i + 3]
        h = max(box_height(r[0], [r[2]] if r[2] else [], t[r[1]], 208) for r in line)
        for n, (name, state, note) in enumerate(line):
            d.box(16 + 220 * n, y, 208, h, name, [note] if note else [], fills[state], t[state])
        y += h + 12
    legend(d, y + 14, [(fills[s][0], fills[s][1], t[s]) for s in ("ready", "in work", "next")])
    return d.svg(y + 32)


def draw_position(spec, kind):
    t = spec["labels"]
    d = Drawing(t[("AI first", "AI second", "AI behind your IVR")[kind]])
    d.text(16, 32, d.title, 16, "#1C090A", True, False)
    if kind < 2:
        ai = (t["AI"], [t["Answers every call" if kind == 0 else "Busy, no answer, after hours"]], BLUE)
        people = (t["Human team"], [t["Takes what the AI passes on" if kind == 0 else "Answers first"]], GRAY)
        first, second = (ai, people) if kind == 0 else (people, ai)
        d.box(16, 60, 100, 72, t[spec["pic"]["caller"]])
        d.arrow(119, 157, 96)
        d.box(160, 60, 220, 72, *first)
        d.arrow(383, 421, 96)
        d.box(424, 60, 240, 72, *second)
        return d.svg(152)
    d.box(16, 98, 100, 72, t[spec["pic"]["caller"]])
    d.arrow(119, 157, 134)
    d.box(160, 54, 220, 160, t["Your IVR"], [t["Press 1, press 2"]])
    d.arrow(383, 421, 90)
    d.box(424, 54, 240, 72, t["AI"], [t["Takes the options you choose"]], BLUE)
    d.arrow(383, 421, 178)
    d.box(424, 142, 240, 72, t["Human team"], [t["Takes the other options"]])
    return d.svg(234)


def as_text(spec):
    t, pic = spec["labels"], spec["pic"]
    rows = ["| | %s | %s | %s |" % (t["Call routing"], " | ".join(t[b["title"]] for b in pic["blocks"]), t["AI resolution rate"]),
            "|---" * (len(pic["blocks"]) + 3) + "|"]
    for level in range(len(pic["levels"]) + 1):
        who = [t["AI"] if level >= b["from"] else t["Human team"] for b in pic["blocks"]]
        rows.append("| **%s** | %s | %s | %s |" % (t["TO-BE %d" % level if level else "AS-IS"], t[pic["ai"]] if level else spec["today"][0],
                                                 " | ".join(who), share(spec, level)[0]))
    rows += [""] + ["- **%s:** %s" % (t[b["title"]], ", ".join(spec[b["key"]])) for b in pic["blocks"]]
    rows += ["- **TO-BE %d, %s" % (n + 1, " ".join(benefit_lines(spec, n + 1)).replace(":", ":**", 1)) for n in range(len(pic["levels"]))]
    return "\n".join(rows)


def page(title, pictures):
    return ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            "<title>%s</title><style>body{margin:24px auto;max-width:760px;padding:0 16px;background:#FFF9F3}"
            "svg{display:block;margin:0 0 24px;border:1px solid #E8D5C0;border-radius:12px}</style></head><body>\n%s</body></html>\n"
            ) % (escape(title), "".join(pictures))


def main(argv):
    if len(argv) == 2 and argv[0] == "picture" and argv[1] in PICTURES:
        print(json.dumps(PICTURES[argv[1]], indent=1, ensure_ascii=False))
        return 0
    if len(argv) < 2 or argv[0] not in ("levels", "position", "result", "map", "text") or len(argv) != (2 if argv[0] == "text" else 3):
        print(__doc__)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            spec = read(json.load(f))
        if argv[0] == "text":
            print(as_text(spec))
            return 0
        if argv[0] == "levels":
            drawn = [("to-be-%d" % n if n else "as-is", draw_level(spec, n)) for n in range(len(spec["pic"]["levels"]) + 1)]
        elif argv[0] == "position":
            drawn = list(zip(("ai-first", "ai-second", "ai-behind-ivr"), (draw_position(spec, n) for n in range(3))))
        else:
            drawn = [("before-after", draw_result(spec))] if argv[0] == "result" else [("scenarios", draw_map(spec))]
    except (OSError, ValueError) as error:
        print("Cannot draw: %s" % error)
        return 1
    os.makedirs(argv[2], exist_ok=True)
    for name, content in drawn + [(argv[0], page(argv[0], [p for _, p in drawn]))]:
        path = os.path.join(argv[2], name + (".html" if name == argv[0] else ".svg"))
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(path)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))

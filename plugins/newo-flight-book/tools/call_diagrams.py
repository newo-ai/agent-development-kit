#!/usr/bin/env python3
"""Draw the diagrams a business user sees before choosing what the agent does.

    python3 call_diagrams.py levels   spec.json <folder>   AS-IS, TO-BE 1, TO-BE 2, TO-BE 3
    python3 call_diagrams.py position spec.json <folder>   AI first, AI second, AI behind your IVR
    python3 call_diagrams.py text     spec.json            the four levels as a Markdown table, no pictures

"levels" and "position" write one SVG per diagram and one HTML page with all of them, one under the other.
Gray is what the business has today, blue is AI. The picture stays the same, only the colours change.

spec.json, with the words of this business (examples: two or three each, up to 40 characters):
    {"today": ["Your front desk", "Answers and routes"],
     "general": ["Opening hours", "Prices", "Which insurance you take"],
     "caller_specific": ["Move my appointment", "My test results"],
     "complex": ["A complaint about a treatment"]}
Optional: "systems": "Booking system"; "shares": {"2": [20, 40], "3": [40, 70]}, the share of all inquiries that the
AI resolves, in percent; "labels": {"Caller": "...", ...}, a translation of any fixed text (LABELS below).

Standard library only. Python 3.8 or newer.
"""
import json
import os
import sys
import unicodedata
from html import escape

LABELS = {t: t for t in (
    "AS-IS", "TO-BE 1", "TO-BE 2", "TO-BE 3", "how calls go today", "AI IVR", "AI IVR + general inquiries",
    "AI IVR + general and caller-specific inquiries", "Caller", "Greets and routes", "General inquiries",
    "Caller-specific inquiries", "Complex inquiries", "AI Support Agent resolves", "Human team resolves",
    "Knowledge base", "AI resolution rate", "of all inquiries (estimate)", "You have it today", "AI",
    "AI first", "AI second", "AI behind your IVR", "Answers every call", "Human team", "Takes what the AI passes on",
    "Answers first", "Busy, no answer, after hours", "Your IVR", "Press 1, press 2", "Takes the options you choose",
    "Takes the other options", "Level", "General", "Caller-specific", "Complex", "Call routing")}
TITLES = (("AS-IS", "how calls go today"), ("TO-BE 1", "AI IVR"), ("TO-BE 2", "AI IVR + general inquiries"),
          ("TO-BE 3", "AI IVR + general and caller-specific inquiries"))
FILES = ("as-is", "to-be-1", "to-be-2", "to-be-3")
KINDS = (("general", "General inquiries", 2), ("caller_specific", "Caller-specific inquiries", 3),
         ("complex", "Complex inquiries", 9))
SHARES = {"2": [20, 40], "3": [40, 70]}
GRAY, BLUE = ("#EFEFEF", "#8A8A8A", "#333333", "#5E5E5E"), ("#E6F1FB", "#185FA5", "#0C447C", "#185FA5")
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


def read(spec):
    if not isinstance(spec, dict):
        raise SpecError("the file must hold one JSON object")
    today = spec.get("today")
    if not (isinstance(today, list) and len(today) == 2 and all(isinstance(t, str) and t.strip() for t in today)):
        raise SpecError('"today" needs two texts: who answers now and how, ["Your front desk", "Answers and routes"]')
    for key, title, _ in KINDS:
        items = spec.get(key)
        if not (isinstance(items, list) and 1 <= len(items) <= 3 and all(isinstance(t, str) and t.strip() for t in items)):
            raise SpecError('"%s" needs one to three examples in the words of this business (%s)' % (key, title))
        for item in items:
            if len(item) > 40:
                raise SpecError('"%s": "%s" is longer than 40 characters' % (key, item))
    shares = dict(SHARES, **spec.get("shares", {}))
    for level, pair in shares.items():
        if level not in SHARES or not (isinstance(pair, list) and len(pair) == 2
                                       and all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in pair)
                                       and 0 <= pair[0] <= pair[1] <= 100):
            raise SpecError('"shares" is {"2": [low, high], "3": [low, high]} in percent, for levels 2 and 3 only')
    if shares["3"][0] < shares["2"][0] or shares["3"][1] < shares["2"][1]:
        raise SpecError("level 3 includes level 2, so its share cannot be lower")
    labels = spec.get("labels", {})
    unknown = sorted(set(labels) - set(LABELS))
    if unknown:
        raise SpecError("unknown label: " + ", ".join(unknown))
    return dict(spec, shares=shares, labels=dict(LABELS, **labels), systems=spec.get("systems", "CRM, ERP"))


def share(spec, level):
    """The share as text and as two numbers. The AS-IS picture and an AI IVR resolve nothing."""
    low, high = spec["shares"][str(level)] if level >= 2 else (0, 0)
    return ("0%" if high == 0 else "~%g%%" % low if low == high else "~%g-%g%%" % (low, high)), low, high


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


def draw_level(spec, level):
    t = spec["labels"]
    name, what = TITLES[level]
    d = Drawing("%s: %s" % (t[name], t[what]))
    y = 16
    for line in wrap(d.title, WIDTH - 32, 16):
        d.text(16, y + 16, line, 16, "#1C090A", True, False)
        y += 22
    top = y = y + 12
    rows = []
    for key, title, from_level in KINDS:
        ai = level >= from_level
        who = ("AI Support Agent resolves", "Human team resolves")
        # The height never depends on the level, so the four pictures line up.
        h = max(box_height(t[title], spec[key], t[w], 256) for w in who)
        rows.append((y, h, title, spec[key], t[who[0 if ai else 1]], ai))
        y += h + 14
    bottom = y - 14
    middle = (top + bottom) / 2
    d.box(16, middle - 24, 84, 48, t["Caller"])
    d.arrow(103, 121, middle)
    if level:
        d.box(124, top, 132, bottom - top, t["AI IVR"], [t["Greets and routes"]], BLUE)
    else:
        d.box(124, top, 132, bottom - top, spec["today"][0], [spec["today"][1]])
    for y, h, title, notes, who, ai in rows:
        d.arrow(259, 295, y + h / 2)
        d.box(298, y, 256, h, t[title], notes, BLUE if ai else GRAY, who)
        if ai:
            system = t["Knowledge base"] if title == "General inquiries" else spec["systems"]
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
           if level >= 2 else "%s: %s" % (t["AI resolution rate"], text), 14, "#0C447C" if level >= 2 else "#333333", True, False)
    y += 10
    room = WIDTH - 32
    d.parts.append('<rect x="16" y="%g" width="%g" height="12" rx="3" fill="#EFEFEF"/>' % (y, room))
    if high:
        d.parts.append('<rect x="16" y="%g" width="%g" height="12" rx="3" fill="#9CC5EC"/>' % (y, room * high / 100))
        d.parts.append('<rect x="16" y="%g" width="%g" height="12" rx="3" fill="#185FA5"/>' % (y, room * low / 100))
    y += 32
    for x, color, label in ((16, GRAY, "You have it today"), (16 + 40 + width(t["You have it today"]), BLUE, "AI")):
        d.parts.append('<rect x="%g" y="%g" width="12" height="12" rx="2" fill="%s" stroke="%s"/>' % (x, y - 10, color[0], color[1]))
        d.text(x + 18, y, t[label], middle=False)
    return d.svg(y + 18)


def draw_position(spec, kind):
    t = spec["labels"]
    d = Drawing(t[("AI first", "AI second", "AI behind your IVR")[kind]])
    d.text(16, 32, d.title, 16, "#1C090A", True, False)
    if kind < 2:
        ai = (t["AI"], [t["Answers every call" if kind == 0 else "Busy, no answer, after hours"]], BLUE)
        people = (t["Human team"], [t["Takes what the AI passes on" if kind == 0 else "Answers first"]], GRAY)
        first, second = (ai, people) if kind == 0 else (people, ai)
        d.box(16, 60, 100, 72, t["Caller"])
        d.arrow(119, 157, 96)
        d.box(160, 60, 220, 72, *first)
        d.arrow(383, 421, 96)
        d.box(424, 60, 240, 72, *second)
        return d.svg(152)
    d.box(16, 98, 100, 72, t["Caller"])
    d.arrow(119, 157, 134)
    d.box(160, 54, 220, 160, t["Your IVR"], [t["Press 1, press 2"]])
    d.arrow(383, 421, 90)
    d.box(424, 54, 240, 72, t["AI"], [t["Takes the options you choose"]], BLUE)
    d.arrow(383, 421, 178)
    d.box(424, 142, 240, 72, t["Human team"], [t["Takes the other options"]])
    return d.svg(234)


def as_text(spec):
    t = spec["labels"]
    rows = ["| | %s | %s | %s | %s | %s |" % (t["Call routing"], t["General"], t["Caller-specific"], t["Complex"],
                                             t["AI resolution rate"]), "|---|---|---|---|---|---|"]
    for level, (name, _) in enumerate(TITLES):
        who = [t["AI"] if level >= n else t["Human team"] for _, _, n in KINDS]
        rows.append("| **%s** | %s | %s | %s |" % (t[name], t["AI IVR"] if level else spec["today"][0], " | ".join(who), share(spec, level)[0]))
    rows += [""] + ["- **%s:** %s" % (t[title], ", ".join(spec[key])) for key, title, _ in KINDS]
    return "\n".join(rows)


def page(title, pictures):
    return ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            "<title>%s</title><style>body{margin:24px auto;max-width:760px;padding:0 16px;background:#FFF9F3}"
            "svg{display:block;margin:0 0 24px;border:1px solid #E8D5C0;border-radius:12px}</style></head><body>\n%s</body></html>\n"
            ) % (escape(title), "".join(pictures))


def main(argv):
    if len(argv) < 2 or argv[0] not in ("levels", "position", "text") or len(argv) != (2 if argv[0] == "text" else 3):
        print(__doc__)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            spec = read(json.load(f))
    except (OSError, ValueError) as error:
        print("Cannot draw: %s" % error)
        return 1
    if argv[0] == "text":
        print(as_text(spec))
        return 0
    if argv[0] == "levels":
        drawn = list(zip(FILES, (draw_level(spec, n) for n in range(4))))
    else:
        drawn = list(zip(("ai-first", "ai-second", "ai-behind-ivr"), (draw_position(spec, n) for n in range(3))))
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

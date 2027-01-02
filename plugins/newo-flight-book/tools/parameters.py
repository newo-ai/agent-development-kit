#!/usr/bin/env python3
"""One parameter, one place: the values of a business inside the contract layer of an agent.

  python3 parameters.py layer.json [--contract contract.json]

From how many guests a table is a large group, how many minutes a table is held, a fee, a link: such a value stands ONCE, in "nouns"
of the layer, and every text and every computed field says {noun:<name>}. The install fills it in everywhere. Written out in two
places, one of them keeps the old value after the next change, and the agent says one thing and does another.

contract_forge.py, samples.py and health_check.py (H54) use these checks. They read English and Spanish texts; in another language
look yourself. Code outside the layer, such as the adapter of a booking system, is not seen here.
RED must be repaired. LOOK is decided by you. Links, e-mails and phone numbers are never printed.
Standard library only. Python 3.8 or newer.
"""
import difflib
import json
import re
import sys

MARK = re.compile(r"\{noun:([^{}]*)\}")
NAME = re.compile(r"[a-z][a-z0-9_]*$")
# Names that the common template and its industries bring; a layer may use them without defining them.
TEMPLATE = set("""a_booking A_booking booking Booking bookings Bookings booking_system business Business business_s customer customers
    follow_up mobile_number name_ask phone_ask phone_confirm phone_read_back""".split())
SKIP = {"formats", "format", "pattern", "regex"}  # forms of a value, no text
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
WORDS.update({"fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "sixty": 60, "ninety": 90})
WORDS.update({w: i for i, w in enumerate("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split())})
WORDS.update({"quince": 15, "veinte": 20, "treinta": 30})
N = r"(\d+|%s)" % "|".join(sorted(WORDS, key=len, reverse=True))
WHO = r"(?:guests?|people|persons?|diners?|covers?|personas?|comensales|invitados)"
GROUP = r"(?:part(?:y|ies)|groups?|tables?|grupos?|mesas?)"
# what is added to the number so that every wording means "from so many"
GUESTS = [(re.compile(p, re.I), add) for p, add in (
    (r"\b%s(?:\+|\s+or\s+more|\s+o\s+más)\s+%s" % (N, WHO), 0),
    (r"\b%s\s+%s\s+(?:or|and|o)\s+(?:more|up|over|above|larger|bigger|más)\b" % (N, WHO), 0),
    (r"\b(?:from|at least|desde|a partir de|al menos)\s+%s\s+%s" % (N, WHO), 0),
    (r"\b%s\s+(?:of|de)\s+%s(?:\+|\s+(?:or more|or larger|and up|o más))" % (GROUP, N), 0),
    (r"\b(?:more than|over|above|larger than|bigger than|más de)\s+%s\s+%s" % (N, WHO), 1),
    (r"\b%s\s+(?:of more than|of over|larger than|bigger than|over|de más de)\s+%s\b" % (GROUP, N), 1),
    (r"\b(?:up to|no more than|at most|a maximum of|hasta|máximo)\s+%s\s+%s" % (N, WHO), 1),
    (r"\b%s\s+%s\s+(?:or fewer|or less|at most|o menos)" % (N, WHO), 1))]
SPAN = re.compile(r"\b%s\s+(minut[eo]s?|hours?|horas?|days?|días?|weeks?|semanas?|months?|mes(?:es)?)\b" % N, re.I)
UNIT = (("min", "minutes"), ("ho", "hours"), ("d", "days"), ("w", "weeks"), ("s", "weeks"), ("m", "months"))
MONEY = re.compile(r"[$€£]\s?(\d+(?:[.,]\d+)*)|\b(\d+(?:[.,]\d+)*)\s+(?:dollars|euros|pesos|USD|EUR)\b", re.I)
PERCENT = re.compile(r"\b(\d+(?:\.\d+)?)\s?(?:%|percent\b|por ciento\b)", re.I)
CLOCK = r"(?:noon|midnight|(?:\d{1,2}(?::\d\d)?|%s)\s*(?:[ap]\.?m\b\.?)?)" % "|".join(w for w in WORDS if w not in ("zero", "cero"))
HOURS = re.compile(r"\b(%s)\s*(?:to|until|till|through|-|–|a|hasta)\s*(%s)" % (CLOCK, CLOCK), re.I)
CONTACT = (("a link", re.compile(r"https?://[^\s\"'<>)\]]+", re.I)), ("an e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
           ("a phone number", re.compile(r"\+\d{8,15}\b")))
ABOUT_GUESTS = re.compile(r"part(y|ies)|guest|people|group|covers|comensal|persona|diners", re.I)


def number(word):
    return int(word) if word.isdigit() else WORDS[word.lower()]


def clock(text):
    """11 PM and eleven p.m. are one moment. "" when the text names no time of day."""
    text = re.sub(r"[.\s]", "", text.lower())
    if text in ("noon", "midnight"):
        return "12pm" if text == "noon" else "12am"
    half = text[-2:] if text[-2:] in ("am", "pm") else ""
    body = text[:-2] if half else text
    return "%s%s" % (WORDS.get(body, body.replace(":00", "")), half)


def found(text):
    """The values of a business in one text: [(what it is, the same for every wording; how it may be printed)]."""
    out = []
    for pattern, add in GUESTS:
        out += [("guests from %d" % (number(m.group(1)) + add),) * 2 for m in pattern.finditer(text)]
    for m in SPAN.finditer(text):
        unit = next(name for start, name in UNIT if m.group(2).lower().startswith(start))
        if number(m.group(1)) > 1:  # "one day" is a way to speak
            out.append(("%d %s" % (number(m.group(1)), unit),) * 2)
    out += [("$%s" % re.sub(r"[.,]00$", "", m.group(1) or m.group(2)),) * 2 for m in MONEY.finditer(text)]
    out += [("%s%%" % m.group(1),) * 2 for m in PERCENT.finditer(text)]
    for m in HOURS.finditer(text):
        start, end = clock(m.group(1)), clock(m.group(2))
        if end[-2:] in ("am", "pm"):
            out.append(("%s to %s" % (start, end),) * 2)
    for what, pattern in CONTACT:
        out += [(m.group(0).rstrip(".,;:").lower(), what) for m in pattern.finditer(text)]
    return list(dict.fromkeys(out))


def texts(data, path=""):
    """[(path, text)] of a layer; notes of the authors ("_...") and forms of a value are left out."""
    if isinstance(data, dict):
        return [pair for key, value in data.items() if not key.startswith("_") and key not in SKIP
                for pair in texts(value, "%s.%s" % (path, key) if path else key)]
    if isinstance(data, list):
        return [pair for i, value in enumerate(data) for pair in texts(value, "%s[%d]" % (path, i))]
    return [(path, data)] if isinstance(data, str) else []


def fill(text, nouns):
    """{noun:name} by its value, as the install does it. Also {noun:name-1}, only for the settings of a connection."""
    def put(match):
        name, _, less = match.group(1).partition("-")
        value = nouns.get(name)
        if not isinstance(value, str) or less and not (less.isdigit() and value.isdigit()):
            return match.group(0)
        return str(int(value) - int(less)) if less else value
    return MARK.sub(put, text)


def thresholds(layer):
    """[(field, compute)] of the fields that compare a number."""
    fields = layer.get("fields") if isinstance(layer.get("fields"), dict) else {}
    return [(name, f["compute"]) for name, f in fields.items()
            if isinstance(f, dict) and isinstance(f.get("compute"), dict) and "default" in f["compute"]
            and f["compute"].get("op", ">=") not in ("equals", "count_ge")]


def places(layer):
    """{value: {"print": how to print it, "at": [paths]}} of everything that is written out by hand."""
    out = {}

    def add(key, show, path):
        entry = out.setdefault(key, {"print": show, "at": []})
        if path not in entry["at"]:
            entry["at"].append(path)
    for path, text in texts(layer):
        for key, show in found(text):
            add(key, show, path)
    for name, compute in thresholds(layer):
        if str(compute["default"]).isdigit() and int(compute["default"]) > 1 and ABOUT_GUESTS.search(str(compute.get("from", ""))):  # 1 only asks: is it known?
            add(*("guests from %d" % int(compute["default"]),) * 2, "fields.%s.compute.default" % name)
    return out


def check(layer, contract=None, facts=None):
    """[(RED or LOOK, text)]. contract: what is installed, when it was read. facts: {setting: text} the agent answers from."""
    layer, out = layer or {}, []
    nouns = layer.get("nouns") if isinstance(layer.get("nouns"), dict) else {}
    flat = {k: v for k, v in nouns.items() if isinstance(v, str)}
    installed = None if not contract else set(MARK.findall(json.dumps(contract, ensure_ascii=False)))
    for name in sorted(installed or ()):
        out.append(("RED", "{noun:%s} was not filled in by the install: the model reads the bracket, and a number behind it is never compared. "
                           "Define it in \"nouns\"%s" % (name, near(name, nouns))))
    for name in sorted({n for _, text in texts(layer) for n in MARK.findall(text)} - set(nouns) - TEMPLATE - (installed or set())):
        out.append(("RED" if installed is None or near(name, nouns) else "LOOK",
                    "{noun:%s}: no such name in \"nouns\" of the layer, and the template is not known to bring it%s" % (name, near(name, nouns))))
    for path, text in texts(nouns, "nouns"):
        if MARK.search(text):
            out.append(("RED", "%s holds another parameter. The install fills in once, in the order of the list: write the value, or use both in the step" % path))
    written = places(layer)
    for entry in written.values():
        if len(entry["at"]) > 1:
            out.append(("RED", "%s is written out in %d places: %s. One value in \"nouns\" (%s), and {noun:<name>} in every text and computed field"
                        % (entry["print"], len(entry["at"]), ", ".join(entry["at"][:4]), "such as large_party_from, late_minutes, team_hours, menu_link")))
    alone = [e for e in written.values() if len(e["at"]) == 1 and re.match(r"(scenarios|slots|standing_rules)\b", e["at"][0])]
    if alone:
        out.append(("LOOK", "a value of the business stands in a step: %s. Does the business change it, or does another text, a setting or an adapter use "
                            "it too? Then it belongs into \"nouns\"" % "; ".join("%s (%s)" % (e["print"], e["at"][0]) for e in alone[:6])))
    filled, field_of = json.loads(json.dumps(layer)), (contract or {}).get("fields") or {}
    for name, compute in thresholds(layer):
        value = fill(str(compute["default"]), flat)
        if not value.isdigit() and not MARK.search(value):
            out.append(("RED", "fields.%s compares with \"%s\", which is no plain number: it never becomes true. The words around it belong into the step"
                        % (name, value[:40])))
        other = (field_of.get(name) or {}).get("compute") if isinstance(field_of.get(name), dict) else None
        if "threshold_attr" not in compute and (isinstance(other, dict) and other.get("threshold_attr") or layer["fields"][name].get("_merge") and contract is None):
            out.append(("RED" if contract else "LOOK", "fields.%s is laid over the template's (_merge), so a number in the template's own setting wins over "
                        "this one without a word. Write the field in full, without _merge" % name))
        filled["fields"][name]["compute"]["default"] = value
    all_guests = {k for k in places({k: v if k == "nouns" else json.loads(fill_json(v, flat)) for k, v in filled.items()}) if k.startswith("guests from ")}
    if len(all_guests) > 1:
        out.append(("LOOK", "different group sizes: %s. Two rules, or one rule with an old value?" % ", ".join(sorted(all_guests))))
    for setting, text in (facts or {}).items():
        both = [e["print"] for k, e in places({"text": str(text or "")}).items() if k in places(json.loads(fill_json(layer, flat)))]
        if both:
            out.append(("LOOK", "%s says %s too, and nothing fills it in there: after a change of the parameter change this text as well"
                        % (setting, ", ".join(sorted(set(both))[:5]))))
    return list(dict.fromkeys(out))


def fill_json(data, nouns):
    return fill(json.dumps(data, ensure_ascii=False), {k: json.dumps(v, ensure_ascii=False)[1:-1] for k, v in nouns.items()})


def near(name, nouns):
    close = difflib.get_close_matches(name, list(nouns), 1, 0.7)
    return ". A slip of the pen for %s?" % close[0] if close else ""


def in_dialogs(dialogs):
    """The values that the agent says in the dialogs, for the plan: each one is a parameter or only a fact."""
    out = {}
    for dialog in dialogs:
        for row in dialog["rows"]:
            for key, _ in found(row["text"]) if row["who"] == "agent" else ():
                out.setdefault(key, []).append(row["id"])
    return [{"name": "<a name for \"nouns\", or fact: the agent only tells it, from the knowledge>", "says": key, "rows": list(dict.fromkeys(rows))[:6],
             "value": re.sub(r"^guests from ", "", key) if key.startswith("guests") else key} for key, rows in out.items()]


def main(argv=None):
    from contract_forge import finish, load  # contract_forge imports this file too
    args = list(sys.argv[1:] if argv is None else argv)
    contract = None
    if "--contract" in args:
        at = args.index("--contract")
        contract = load(args[at + 1])
        del args[at:at + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    return finish(check(load(args[0]), contract), ". Every parameter stands in one place.")


if __name__ == "__main__":
    sys.exit(main())

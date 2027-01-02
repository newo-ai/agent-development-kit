#!/usr/bin/env python3
"""The number the caller rings from: is it offered by its last four digits, or does the agent ask for a number it already has?

  python3 caller_number.py mark sessions.json call1.json [call2.json ...]

A call brings the caller's number with it (caller ID). The agent then says only the last four digits and asks whether it may use the
number, and for what: "I see you are calling from the number ending in 0142. May I use it for this booking?" It never asks for the
number as if it did not know it, and never says all its digits. No number arrived, which is normal in a web call, with a hidden number
or on a line that does not pass it on: only then it asks for the whole number, with the country code.

contract_forge.py (dialogs and contract), samples.py and health_check.py (H55: dialogs, contract and real calls) use these checks.
They read English and Spanish; in another language look yourself.

mark writes "caller_id": true or false into the saved calls, from the answer of GET /api/v1/bff/sessions. The number itself is neither
written nor printed. Nothing is written when the list does not tell (a deleted persona): the check then says so.
Standard library only. Python 3.8 or newer.
"""
import json
import re
import sys

PHONE = r"(?:(?:tele)?phone|cell|mobile|contact|call-?back)"
NUMERO = r"(?:n[úu]mero(?:\s+(?:de\s+(?:tel[ée]fono|celular|m[óo]vil|contacto)|telef[óo]nico))?|tel[ée]fono|celular)"
# The agent asks for a phone number. "Number" alone counts only where it is said what it is for.
ASKS = re.compile("|".join((
    r"\bwhat(?:'s|’s| is| would be)\s+(?:the|your|a)\s+(?:\w+\s+){0,3}?%s(?:\s+phone)?\s+number" % PHONE,
    r"\bwhat(?:'s|’s| is)\s+your\s+(?:full\s+|whole\s+)?number\b",
    r"\b(?:what|which)\s+(?:%s\s+)?number\s+(?:should|can|may|shall|could|would|is best|works best|do you)\b" % PHONE,
    r"\b(?:best|good|right)\s+(?:%s\s+)?number\s+(?:to|for|where)\b(?=[^.?!]*\?)" % PHONE,
    r"\b(?:can|could|may|might)\s+(?:i|we|you)\s+(?:please\s+)?(?:have|get|take|give|tell|share|provide|confirm|say)\b[^.?!]{0,30}?\b(?:%s(?:\s+phone)?\s+number|your\s+number)\b" % PHONE,
    r"\b(?:please|just)\s+(?:give|tell|say|share|provide)\b[^.?!]{0,30}?\b(?:%s\s+number|your\s+number)\b" % PHONE,
    r"(?:^|[.?!,]\s+|\band\s+)(?:your|a)\s+(?:best\s+)?%s(?:\s+phone)?\s+number(?:,?\s+please)?\s*\?" % PHONE,
    r"\bi(?:'ll|’ll| will)?\s+(?:just\s+|also\s+)?need\s+(?:your|a)\s+%s\s+number" % PHONE,
    r"\bcu[áa]l\s+es\s+(?:su|tu|el|un)\s+(?:mejor\s+)?%s" % NUMERO,
    r"\b(?:a|en|con)\s+qu[ée]\s+%s" % NUMERO,
    r"\bme\s+(?:da|das|dice|dices|dicta|dictas|puede\s+dar|puedes\s+dar|podr[íi]a\s+dar|podr[íi]as\s+dar|puede\s+decir|proporciona|comparte|regala|regalas)\s+(?:su|tu|un|el)\s+%s" % NUMERO,
    r"\b(?:d[íi]game|dime|deme|dame|d[íi]cteme|d[íi]ctame|ind[íi]queme)\s+(?:por\s+favor\s+)?(?:su|tu|un|el)\s+%s" % NUMERO)), re.I)
# The same in an order to the agent, as the steps of a contract say it.
ORDERS = re.compile(r"\bask(?:s|ing)?\s+(?!whether|if\b|once whether)(?:(?:\w+|[,'’])\s*){0,8}?\b%s(?:\s+phone)?\s+number\b"
                    r"|\bask(?:s|ing)?\s+(?:for|them for|the \w+ for)\s+(?:a|the|their|your|his|her)\s+number\b"
                    r"|\b(?:pide|pida|pregunta|pregunte|solicita|solicite)\s+(?!si\b)(?:\w+\s+){0,4}?%s" % (PHONE, NUMERO), re.I)
LAST4 = re.compile(r"\b(?:end(?:s|ing|ed)?\s+(?:in|with)|last\s+(?:four|4)|terminad[oa]s?\s+(?:en|con)|termina\s+(?:en|con)|acaba(?:do)?\s+en|[úu]ltim[oa]s\s+(?:cuatro|4))\b", re.I)
OTHER = re.compile(r"\b(?:an)?other\b|\bdifferent\b|\bnew\s+(?:\w+\s+)?number|\binstead\b|\botr[oa]s?\b|\bdistint[oa]\b|\bnuevo\s+n[úu]mero", re.I)
ABSENT = re.compile(r"\b(?:no|not|without|missing|hidden|withheld|unknown|cannot|isn't|blocked)\b[^.;]{0,60}?\b(?:number|caller\s?id)\b"
                    r"|\b(?:number|caller\s?id)\b[^.;]{0,50}?\b(?:no|not|missing|hidden|withheld|unknown|blocked)\b"
                    r"|\b(?:if|when)\s+there\s+is\s+(?:none|no)\b|\bweb\s+call|\bsin\s+(?:un\s+|el\s+)?(?:n[úu]mero|identificador)|\bno\s+(?:hay|aparece|llega)\b|\bn[úu]mero\s+oculto|\bllamada\s+web", re.I)
COUNTRY = re.compile(r"country\s+code|c[óo]digo\s+(?:de|del)\s+pa[íi]s|clave\s+(?:de|del)\s+pa[íi]s|\blada\b", re.I)
THEIRS = re.compile(r"\byour\b|\bcalling\s+from\b|\bfor\s+you\b|\bon\s+file\b|\bsu\b|\btu\b|\bllam\w+\s+(?:de|desde)\b", re.I)
YES = re.compile(r"^\W*(?:yes|yeah|yep|yup|sure|of course|correct|right|that's|please do|go ahead|ok(?:ay)?|absolutely|you (?:may|can)|s[íi]|claro|correcto|por supuesto|as[íi] es|est[áa] bien)\b", re.I)
NO = re.compile(r"\b(?:no|nope|not|don't|rather|instead)\b", re.I)
DIGIT = re.compile(r"\d|\b(?:zero|oh|one|two|three|four|five|six|seven|eight|nine|cero|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve)\b", re.I)
RUN = re.compile(r"(?:(?:\d|\b(?:zero|oh|one|two|three|four|five|six|seven|eight|nine|cero|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve)\b)[\s,.()+\-–]*){7,}", re.I)
FOUR = re.compile(RUN.pattern.replace("{7,}", "{4,}"), re.I)
SWITCH = "project_attributes_setting_phone_last4_check_enabled"
RIGHT = "\"I see you are calling from the number ending in ...\" and, in the same question, what it is used for"
SKIPS = re.compile(r"(^|\.)(chat|description|schema|parameters|examples?)(\.|\[|$)")


def sentences(text):
    return re.findall(r"[^.?!]+[.?!]*", text)


def asks(text):
    """The agent asks for a phone number, not for its last digits and not for another one."""
    return any(ASKS.search(s) and not LAST4.search(s) and not OTHER.search(s) for s in sentences(re.sub(r"\([^)]*\)", " ", text)))


def faults(lines, known=True):
    """[(index, "ask" or "whole")] of one call. lines: [("agent" or "caller", text)]. known: did the caller's number arrive?"""
    out, offered, free = [], False, not known
    for i, (who, text) in enumerate(lines):
        if who == "caller":
            # they gave a number, or do not want this one: from now on a question for a number is right
            if RUN.search(text) or len(DIGIT.findall(text)) >= 9 or OTHER.search(text) or offered and NO.search(text) or offered and not YES.search(text):
                free = True
            offered = False
        elif who == "agent":
            if not free and RUN.search(text) and THEIRS.search(text):
                out.append((i, "whole"))
            if not free and asks(text):
                out.append((i, "ask"))
            offered = bool(LAST4.search(text))
    return out


def shows_number(lines):
    """True when the conversation itself proves that the number was known: the agent named its last digits before anybody said one."""
    for who, text in lines:
        if who == "caller" and (FOUR.search(text) or LAST4.search(text)):
            return False
        if who == "agent" and any(LAST4.search(s) and len(DIGIT.findall(s)) >= 2 for s in sentences(text)):
            return True
    return False


def in_dialogs(dialogs, by_design=""):
    """[(RED or LOOK, text)]. dialogs: [{"id", "title", "rows": [{"id", "who", "text", "hidden"}]}]. by_design: why no number ever arrives."""
    out, offers, without = [], False, False
    for dialog in dialogs or []:
        if re.search(r"\((?:T|t)\)", dialog["id"]):
            continue  # a chat has no number of a call
        rows = dialog["rows"]
        notes = " ".join([str(dialog.get("title", ""))] + [str(r.get("hidden", "")) for r in rows] + [r["text"] for r in rows if r["who"] not in ("agent", "caller")])
        known = not (by_design or ABSENT.search(notes))
        lines = [(r["who"], r["text"]) for r in rows]
        offers = offers or any(LAST4.search(t) or asks(t) for w, t in lines if w == "agent")
        if not known:
            first = next((i for i, (w, t) in enumerate(lines) if w == "agent" and asks(t)), None)
            if first is not None:
                without = True
                if not COUNTRY.search(lines[first][1]):
                    out.append(("LOOK", "%s: no number arrives in this call; ask for the whole number, with the country code" % rows[first]["id"]))
            continue
        for i, kind in faults(lines):
            out.append(("RED", "%s: %s. Say %s. No number arrives in this call (web, hidden, the line does not pass it on): write that into the title"
                        % (rows[i]["id"], "the agent says the whole number the caller rings from" if kind == "whole" else
                           "the agent asks for a phone number, and the call brings it along", RIGHT)))
    if offers and not without and not by_design:
        out.append(("LOOK", "no dialog shows a call without a number (G-21: a web call, a hidden number): there the agent asks for the whole number, with the country code"))
    return out


def strings(data, path=""):
    if isinstance(data, dict):
        return [pair for k, v in data.items() if not str(k).startswith("_") for pair in strings(v, "%s.%s" % (path, k) if path else str(k))]
    if isinstance(data, list):
        if path.endswith((".ask.voice", ".ask")):  # the first question carries the condition for its repetition
            return [(path, " ".join(t for v in data for _, t in strings(v)))]
        return [pair for i, v in enumerate(data) for pair in strings(v, "%s[%d]" % (path, i))]
    return [(path, data)] if isinstance(data, str) else []


def in_contract(contract, settings=None, by_design=""):
    """[(RED or LOOK, text)] of a layer or an installed contract. settings: {name: value} of the account, when they were read."""
    out, spoken = [], [(p, t) for p, t in strings(contract or {}) if not SKIPS.search(p)]
    checked = str((settings or {}).get(SWITCH, "")).strip().lower() == "true"
    if by_design:
        if not any(COUNTRY.search(t) for _, t in spoken):
            out.append(("LOOK", "no number arrives on this line (%s), and no text asks for the country code with the number" % by_design))
        return out
    wrong = [p for p, t in spoken if blind(t)]
    if wrong:
        out.append(("RED", "the agent is told to ask for the phone number, without looking whether the call brought it: %s%s. Say %s; ask for the number only "
                    "when none arrived" % (", ".join(wrong[:3]), " and %d more" % (len(wrong) - 3) if len(wrong) > 3 else "", RIGHT)))
    wants = any(PHONE_ARG.search(name) for tool in listed(contract, "native_tools") for name in params(tool)) or any(COLLECTS.search(t) for _, t in spoken)
    if wants and not wrong and not checked and not any(LAST4.search(t) for _, t in spoken):
        out.append(("RED", "the agent takes a phone number, %s is not True, and no text says how the caller's own number is offered. Say %s" % (SWITCH, RIGHT)))
    if (wants or checked or wrong) and not any(ABSENT.search(t) and COUNTRY.search(t) for _, t in spoken):
        out.append(("LOOK", "no text says what to do when no number arrived (a web call, a hidden number): ask for the whole number, with the country code"))
    return out


def blind(text):
    """An order to ask for the number, with no word around it about a number that is there already, a missing one or a chat."""
    for pattern in (ORDERS, ASKS):
        for m in pattern.finditer(text):
            around = text[max(0, m.start() - 260):m.end() + 160]
            if not any(p.search(around) for p in (LAST4, ABSENT, OTHER, WRITTEN)):
                return True
    return False


WRITTEN = re.compile(r"\b(?:chats?|typed?|types|writes?|written|in writing)\b", re.I)
COLLECTS = re.compile(r"\b(?:take|takes|collect|collects|missing|need|needs|in this order)\b[^.]{0,220}?\b(?:a|the|their|your)\s+%s(?:\s+phone)?\s+number\b" % PHONE, re.I)
PHONE_ARG = re.compile(r"phone(?!_confirmed)", re.I)


def listed(contract, key):
    found = (contract or {}).get(key)
    return [t for t in found.values() if isinstance(t, dict)] if isinstance(found, dict) else []


def params(tool):
    schema = tool.get("schema") if isinstance(tool.get("schema"), dict) else {}
    found = schema.get("parameters") if isinstance(schema.get("parameters"), dict) else {}
    return list(found.get("properties") or {})


def arrived(session):
    """True or False: did this session bring a phone number? None: the list does not tell."""
    persona = session.get("persona") if isinstance(session.get("persona"), dict) else {}
    given = [str(persona.get(k) or "").strip() for k in ("external_id", "contact_information")]
    if any(re.fullmatch(r"\+?\d[\d\s().-]{6,18}", v) for v in given):
        return True
    return None if not any(given) else False


def mark(sessions, calls):
    rows = sessions if isinstance(sessions, list) else sessions.get("items") or sessions.get("sessions") or []
    known = {str(r.get("id") or r.get("session_id")): arrived(r) for r in rows if isinstance(r, dict)}
    for call in calls:
        found = known.get(str(call.get("id")))
        if found is not None:
            call["caller_id"] = found
    return calls


def main():
    if len(sys.argv) < 4 or sys.argv[1] != "mark":
        sys.exit(__doc__)
    with open(sys.argv[2], encoding="utf-8") as source:
        sessions = json.load(source)
    count = {True: 0, False: 0, None: 0}
    for path in sys.argv[3:]:
        with open(path, encoding="utf-8") as source:
            call = json.load(source)
        mark(sessions, [call])
        count[call.get("caller_id")] += 1
        with open(path, "w", encoding="utf-8") as target:
            json.dump(call, target, ensure_ascii=False)
    print("%d calls with a number, %d without one, %d unknown" % (count[True], count[False], count[None]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Do the agreed languages, the dialogs, the account and both voice connectors say the same?

  python3 languages_check.py requirements.json [--dialogs dialogs.json] [--settings settings.json] [--connectors connectors.json]

  requirements.json  get_values of the tab Requirements, range A1:I (the answer as it is). One row holds the answer:
                     Languages: primary English; secondary Spanish, Italian; multilingual no
                     with the source of every language in the column Source, and the status Agreed
  dialogs.json       get_values of the tab Sample Dialogs, range A1:J. The title of a dialog in a second language
                     says it: "SDU-13 · SPANISH · the caller speaks Spanish"
  settings.json      {"project_representative_agent_primary_language": "English",
                      "project_representative_agent_secondary_languages": "[\\"Spanish\\"]",
                      "project_representative_agent_multilingual": "False"}, or the answers of the reads
  connectors.json    only these settings of both voice connectors, never the whole connector (it holds a key):
                     {"newo_voice_connector": {"v2v_mode": "genai", "genai_v2v_model": "gemini-3.8-live",
                       "genai_v2v_input_transcription_language_codes": "en-US,es-US",
                       "genai_v2v_speech_language_code": "en-US"}, "newo_voice_connector_web": {...}}

RED must be fixed; LOOK is decided, with one line why. The exit code is 0 only without a RED line.
Standard library only. Python 3.8 or newer.
"""
import argparse
import json
import re
import sys

from contract_forge import finish, load, parse_dialogs, setting

ACCOUNT = "project_representative_agent_"
CONNECTORS = ("newo_voice_connector", "newo_voice_connector_web")
HEARS, SPEAKS = "genai_v2v_input_transcription_language_codes", "genai_v2v_speech_language_code"
CODES = {
    "arabic": "ar", "armenian": "hy", "bengali": "bn", "bulgarian": "bg", "cantonese": "yue", "catalan": "ca", "chinese": "cmn zh",
    "croatian": "hr", "czech": "cs", "danish": "da", "dutch": "nl", "english": "en", "estonian": "et", "farsi": "fa", "filipino": "fil tl",
    "finnish": "fi", "french": "fr", "georgian": "ka", "german": "de", "greek": "el", "gujarati": "gu", "hebrew": "he iw", "hindi": "hi",
    "hungarian": "hu", "indonesian": "id", "italian": "it", "japanese": "ja", "kazakh": "kk", "korean": "ko", "latvian": "lv",
    "lithuanian": "lt", "malay": "ms", "mandarin": "cmn zh", "norwegian": "nb no", "persian": "fa", "polish": "pl", "portuguese": "pt",
    "punjabi": "pa", "romanian": "ro", "russian": "ru", "serbian": "sr", "slovak": "sk", "slovenian": "sl", "spanish": "es",
    "swahili": "sw", "swedish": "sv", "tagalog": "fil tl", "tamil": "ta", "telugu": "te", "thai": "th", "turkish": "tr",
    "ukrainian": "uk", "urdu": "ur", "uzbek": "uz", "vietnamese": "vi"}
ROW = re.compile(r"^\s*Languages:\s*primary\s+(?P<primary>[^;,]+);\s*secondary\s+(?P<secondary>[^;]+);\s*multilingual\s+(?P<multi>yes|no)\b", re.I)
OLD_TEXT = re.compile(r"\b(prompts?|(old|earlier|former|previous|source|existing) (agent|bot|assistant|texts?|instructions?|settings?))\b", re.I)
SOMEBODY = re.compile(r"\b(confirmed|calls?|owner)\b(?!['’]s)", re.I)  # "the owner's old agent" is still an old text
NOT_YET = re.compile(r"\bunconfirmed\b|(\b(not|never)|n['’]t)( yet| been)* confirm|\bto be confirmed\b", re.I)
RULE = "nfb-design/references/languages.md"


def names(value):
    """Languages of a list, of its JSON text or of 'Spanish, Hindi'; none -> []"""
    if isinstance(value, str) and value.strip().startswith("["):
        try:
            value = json.loads(value)
        except ValueError:
            pass
    parts = value if isinstance(value, list) else re.split(r",|\band\b", str(value or ""))
    return [str(p).strip() for p in parts if str(p).strip() and str(p).strip().lower() not in ("none", "-", "[]")]


def low(items):
    return [i.lower() for i in items]


def said(items):
    return ", ".join(items) or "none"


def agreed(data, red):
    """The one row of the Requirements tab that settles the languages, or None."""
    rows = data.get("values", data) if isinstance(data, dict) else data
    if not isinstance(rows, list) or not all(isinstance(r, list) for r in rows):
        sys.exit("The requirements file is not an answer of get_values: no list of rows in it.")

    def column(row, name):
        """A header may say more than its name: 'Status (Agreed / OPEN)'."""
        return next((i for i, text in enumerate(row) if re.match(r"\s*%s\s*(\(|$)" % name, str(text))), None)

    head = next((r for r in rows if None not in (column(r, "Requirement"), column(r, "Status"))), None)
    if not head:
        sys.exit("No header row with Requirement, Source and Status in the requirements file. Read the tab from A1.")
    text, source, status = (column(head, name) for name in ("Requirement", "Source", "Status"))

    def cell(row, at):
        return str(row[at]) if at is not None and at < len(row) else ""

    found = [(r, ROW.match(cell(r, text))) for r in rows]
    found = [(r, m) for r, m in found if m]
    if len(found) != 1:
        red("Requirements: %s of the form \"Languages: primary ...; secondary ... or none; multilingual no\" (%s)"
            % ("no row" if not found else "%d rows" % len(found), RULE))
        return None
    row, match = found[0]
    return {"id": cell(row, 0).strip() or "the row", "primary": match["primary"].strip(), "secondary": names(match["secondary"]),
            "multi": match["multi"].lower() == "yes", "source": cell(row, source), "status": cell(row, status).strip()}


def source_of(source, language):
    """What the Source cell says about one language: 'Spanish: the owner, interview' up to the next language or line."""
    match = re.search(r"\b%s\b[ \t]*:[ \t]*(.*?)(?=(?:[.;\n]\s*[A-Z]\w+\s*:)|\n|$)" % re.escape(language), source, re.I | re.S)
    return match.group(1).strip(" .;") if match else ""


def check_sources(want, red):
    if want["status"].lower() != "agreed":
        red("%s: the languages are %s, not Agreed. Ask the owner before a dialog or a setting is made from them" % (want["id"], want["status"] or "without a status"))
    needs = [(name, "a second language") for name in want["secondary"]] + ([("multilingual", "the switch")] if want["multi"] else [])
    for name, what in needs:
        source = source_of(want["source"], name)
        if not source:
            red("%s: %s (%s) has no source. Write \"%s: <who asked for it, where, when>\" into Source, or take it out" % (want["id"], name, what, name))
        elif OLD_TEXT.search(source) and (NOT_YET.search(source) or not SOMEBODY.search(source)):
            red("%s: %s comes only from old texts (\"%s\"). That is a question to the owner, not a requirement" % (want["id"], name, source[:80]))


def check_dialogs(want, dialogs, red, look):
    allowed = low([want["primary"]] + want["secondary"])
    spoken = {}
    for dialog in dialogs:
        match = re.search(r"\bspeaks\s+([A-Z][a-z]+)", dialog["title"])
        first = dialog["title"].split("·")[0].strip().lower()
        name = match.group(1).lower() if match else first if first in CODES else ""
        if name in CODES or name in allowed:
            spoken.setdefault(name, []).append(dialog["id"])
    for name, ids in spoken.items():
        if name not in allowed:
            red("%s: the caller speaks %s, which nobody agreed on" % (", ".join(ids), name.capitalize()))
    missing = [n for n in want["secondary"] if n.lower() not in spoken]
    for name in missing:
        (red if len(missing) == len(want["secondary"]) and name == missing[0] else look)(
            "no dialog in which the caller speaks %s (its title says so: \"the caller speaks %s\")" % (name, name))


def check_account(want, settings, red):
    have = setting(settings, ACCOUNT + "primary_language")
    if str(have or "").strip().lower() != want["primary"].lower():
        red("the account's primary language is %s, agreed is %s" % (have or "empty", want["primary"]))
    unread = [ACCOUNT + key for key in ("secondary_languages", "multilingual")
              if ACCOUNT + key not in json.dumps(settings) or setting(settings, ACCOUNT + key) == "***"]
    for name in unread:
        red("%s was not read (it is missing in the file or shows ***): read it, then compare" % name)
    if unread:
        return
    have = names(setting(settings, ACCOUNT + "secondary_languages"))
    if sorted(low(have)) != sorted(low(want["secondary"])):
        red("the account's secondary languages are %s, agreed are %s" % (said(have), said(want["secondary"])))
    multi = str(setting(settings, ACCOUNT + "multilingual") or "").strip().lower() == "true"
    if multi and not want["multi"]:
        red("%smultilingual is True and nobody asked for it: it makes callers harder to understand. Set it to False; "
            "the languages the business needs are secondary languages (%s)" % (ACCOUNT, RULE))
    elif want["multi"] and not multi:
        red("multilingual is agreed, and %smultilingual is not True" % ACCOUNT)


def check_connectors(want, connectors, red, look):
    languages = [want["primary"]] + want["secondary"]
    unknown = [n for n in languages if n.lower() not in CODES]
    for name in CONNECTORS:
        have = connectors.get(name) if isinstance(connectors, dict) else None
        if not isinstance(have, dict):
            red("%s was not given: read both voice connectors" % name)
            continue
        mode, model = str(have.get("v2v_mode") or "").lower(), str(have.get("genai_v2v_model") or "").lower()
        if mode and mode != "genai":
            look("%s runs on %s, which takes no language codes: nothing to compare" % (name, mode))
            continue
        hears, speaks = names(str(have.get(HEARS) or "").replace(";", ",")), str(have.get(SPEAKS) or "").strip()
        if "2.5" in model:
            if hears or speaks:
                look("%s runs on %s, which takes no language codes: leave them empty" % (name, model))
            continue
        if unknown:
            look("%s: compare the code of %s by hand, this script does not know it (now: %s)" % (name, said(unknown), said(hears)))
            continue
        bases = [code.split("-")[0].lower() for code in hears]
        fits = len(bases) == len(languages) and all(any(b in CODES[n.lower()].split() for b in bases) for n in languages)
        if not fits or bases[0] not in CODES[want["primary"].lower()].split():
            red("%s listens for %s, agreed are %s, primary first (%s)" % (name, said(hears), said(languages), HEARS))
        if speaks.split("-")[0].lower() not in CODES[want["primary"].lower()].split():
            red("%s speaks %s, the primary language is %s (%s)" % (name, speaks or "without a code", want["primary"], SPEAKS))
        plain = [code for code in hears + [speaks] if code and "-" not in code]
        if plain:
            look("%s: a code without a region: %s" % (name, said(plain)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("requirements")
    for name in ("dialogs", "settings", "connectors"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    found = []

    def red(text):
        found.append(("RED", text))

    def look(text):
        found.append(("LOOK", text))

    want = agreed(load(args.requirements), red)
    if want:
        check_sources(want, red)
        if args.dialogs:
            check_dialogs(want, parse_dialogs(load(args.dialogs)), red, look)
        if args.settings:
            check_account(want, load(args.settings), red)
        if args.connectors:
            check_connectors(want, load(args.connectors), red, look)
    absent = [n for n in ("dialogs", "settings", "connectors") if not getattr(args, n)]
    if absent:
        look("not compared, because it was not given: %s" % ", ".join(absent))
    return finish(found, "" if absent else ". The languages agree.")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Health check of an agent that already exists: the known mistakes, looked up in what is installed now. It only reads files.

  python3 health_check.py settings.json [--connectors connectors.json] [--calls call1.json call2.json ...]
                          [--events events1.json events2.json ...] [--silent <tool> ...] --agent <IDN> --book <link or ID of the Flight Book>
                          [--contract-sha256 <contract_sha256>] [--industry "<in two words>"] [--no-sound R-12]
                          [--name "<name of the account on the platform>"] [--role <its role in the Agents tab>]
                          [--instructions sent1.json sent2.json ...] [--chat yes|no] [--dialogs dialogs.json] [--no-caller-id R-12]
                          [--analysis R-12] [--new-agent] [--code <folder or .zip> ...|none]

  settings.json    {"<setting>": "<value>", ...} of the agent, all settings, hidden ones too (a list of {"idn", "value"} works as well).
                   newo_request shows every project_attributes_private_dynamic_ value as ***. Put in their place what get_agent_contract of
                   Knowledge Studio gives in "body": part contract -> ..._cv2_contract, scenario_texts -> ..._cv2_scenario_texts,
                   install_report -> ..._cv2_install_report, translation_report -> ..._cv2_translation_report,
                   greeting -> ..._voice_greeting_phrase; and for an agent with a web chat contract_chat, scenario_texts_chat and
                   install_report_chat -> ..._cv2_ and the same name. The answer "not_found": the agent has none.
                   build.py read --from-files --idn <IDN> --dir <private folder> puts the saved answers together into this file
  connectors.json  {"voice": {"newo_voice_connector": {...}, "newo_voice_connector_web": {...}}, "all": ["program_timer/notification_timer", ...]}
                   Only these settings of the voice connectors, never the whole connector (it holds a key): v2v_mode, <v2v_mode>_v2v_voice,
                   genai_v2v_model, genai_v2v_input_transcription_language_codes, genai_v2v_speech_language_code, v2v_mode_user_stt,
                   followup_enabled, followup_phrase, followup_final_phrase, background_sound_enabled, background_sound_track, background_sound_volume, voice_filter_krisp_noise_suppression_level,
                   and for the Contract Design tab the other names of VOICE_SETTINGS in contract_tab.py: temperature, top-p, sensitivities
                   The web chat, when there is a connector newo_chat/...: "chat": {"<connector>": {"color", "client_website_url", "agent_name",
                   "greeting_phrase"}}, only these four: its other settings hold a secret
  calls            one file for each conversation: {"id": "<session>", "channel": "voice" or "text", "messages": [{"datetime": "2026-12-30T10:00:00",
                   "role": "user" or "agent", "text": "..."}]}, from GET /api/v1/chat/history through newo_request (an answer of
                   get_session has this form already). They stay on this computer. "caller_id": true or false, did this call bring a phone
                   number? caller_number.py mark writes it from the list of sessions; never write the number itself
  events           voice calls only: does the agent really speak before it calls a tool? Only when the Newo MCP is connected already; never ask
                   the user for it, listen to five calls instead. Two answers of search_conversations, both
                   with turn_type custom, connector "newo_voice/*", flow_idn CAFollowUpFlow and the time of these calls:
                   1. event_names ["user_speech_ended", "agent_speech_started", "agent_speech_ended"], limit 400
                   2. event_names ["tool_called"], limit 100 (alone: a large answer leaves the names of the tools out)
                   Follow next_cursor. Nothing comes back: once more without flow_idn. The second answer holds what callers said: keep it private
  silent           a tool that the owner wants without words
  agent, book      the agent, and its Flight Book as you opened it: the agent must hold the link to exactly this sheet. With --agent the result
                   also opens the gate before the first test (book_state.py); a check without it does not count there
  industry         what the business is, when its settings do not say it: the sound behind the voice has to fit
  name, role       organization_name of GET /api/v1/customer/profile, and the cell Role of the Agents tab: both say PROD, RC or STAGE (roles.py)
  chat             do customers write to this agent in a web chat? The row Channels of the Executive Summary, or the user, says it
  instructions     what the model got in your own test calls, for the length of each layout: the head of layout_check.py says which read
  dialogs          get_values of the tab Sample Dialogs, range A1:J, as it is
  no-caller-id     the requirement that says why no call ever brings a number (a SIP line that does not pass it on, only web calls)
  no-sound         the requirement in which the owner asks for a line without any sound; without one, silence is a mistake
  contract-sha256  the field contract_sha256 of a get_agent_contract answer that is newer than the last install, as it stands, "null" too.
                   Needs --agent. The tool then prints the body for update_attributes: project_attributes_private_health_check, which Knowledge Studio
                   reads before test calls. It prints the reason instead when the contract was not read, or was installed after this read

Every line begins with the number of the checkpoint in skills/nfb-health-check/references/checkpoints.md.
RED is a known mistake. LOOK is decided by you; "not read" means not checked. The exit code is 0 only without a RED line,
and never when calls were given and not one could be checked. The last line is the one for the Implementation Log.
Values of e-mails and numbers are never printed, and neither is what was said in a call: open the call at the time that is named.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time

import book_state
import caller_number
import chat_check
import layout_check
import parameters
import roles
import samples
import sound
import speech_words
import stay_current
from contract_forge import (CALENDAR, CHAT_VERSION, DAY, SCENARIO_MAX, SILENCE, STEP_MAX, UNSAID, Contract, finish, listed, load, load_object,
                            objects, parse_dialogs, silences, stored, unread_keys, unwrap, values, without_words)
from languages_check import CODES, check_connectors, names

SET, PRIVATE, AGENT = "project_attributes_setting_", "project_attributes_private_dynamic_", "project_representative_agent_"
VOICE = ("newo_voice_connector", "newo_voice_connector_web")
AFTER_CALL, AFTER_GOODBYE = SET + "voice_session_close_after_call_s", SET + "voice_session_close_after_goodbye_s"
HEARS, SPEAKS = "genai_v2v_input_transcription_language_codes", "genai_v2v_speech_language_code"
STANDARD = {"voice_filter_krisp_noise_suppression_level": "100"}
ABOUT = ("project_business_industry", "project_business_type", "project_business_name", "project_business_story")  # what the business is, in this order
QUIET_TOOL = re.compile(r"^(record_|note_|tool_)", re.I)  # nobody waits for these; tool_ is the platform's half of a native tool
SAYS_FIRST = re.compile(r"(first say|say (its|the|this|that|your) (commit )?(phrase|line|words)|say (one|a) short (line|sentence)|one short line|say (it|them|what (they|you)[^.]{0,20}) back|"
                        r"say (in a few words )?what you heard|name what (they|you)|then call it|commit phrase)", re.I)
INTERNAL = re.compile(r"^\s*(→|System log:|Debug log:|THOUGHTS|\[STATE\])")
HELLO = re.compile(r"\W*(hello|hi|hey|anybody|anyone)\b\W*($|are|is|can|hello|anybody|anyone)", re.I)  # a caller who asks whether the line is dead
STILL_THERE = re.compile(r"(are you (still )?there|still with me|can you hear me)", re.I)
EMERGENCY = re.compile(r"emergenc|crisis|suicid", re.I)  # the template may order the call before any words
SAID, FEW = 0.9, 5  # this share of the tool calls has words before it; fewer calls than this prove no share
SILENT_S, SPOKEN = 6, 15  # seconds without a word; characters a second (the time of a line is the time when it was finished)
ENDED, CLOSED = re.compile(r"System log: The call ended"), re.compile(r"System log: Session ended")
LETTER = re.compile(r"\b([A-Za-z]) as in [\"'“‘*]*([A-Za-z]+)")  # the letter table of voice-and-chat.md, English
SPELLED = re.compile(r"letter by letter|character by character|\bspell\w* (it|them|the \w+|[\w-]+ address) back", re.I)
CONFIRMS = re.compile(r"\b(read|say|repeat|spell)\w*\b.{0,60}\bback\b|\bread-back\b|(letter|digit) by (letter|digit)|one digit at a time|"
                      r"number (you're|you are|they're|they are) calling from", re.I)
VALUE = re.compile(r"number|phone|e-?mail|address|digit|letter|\bcode\b", re.I)
NO_ORDER = re.compile(r"\b(do not|don't|never|without|not|no)\b.{0,30}\b(read|say|repeat|spell)", re.I)
WRITTEN = re.compile(r"\b(chats?|typed|typing|in writing|text channel)\b", re.I)  # the step knows that there is another channel
TYPED = re.compile(r"[\w.+-]+@[\w-]+\.\w+|(?:\d[\s().-]*){7,}")
IS_RIGHT = re.compile(r"\bis (that|this|it) (right|correct)|\bdid i get (that|it) right|\bes correcto", re.I)
OWN_QUEUE = SET + "contract_queue_per_caller_enabled"
ANALYSIS, CLOSE_AT_HANGUP = SET + "session_ended_full_processing_enabled", SET + "session_ended_on_conversation_ended_enabled"
NO_ANALYSIS = {ANALYSIS: "False", CLOSE_AT_HANGUP: "False"}  # a new agent, until a requirement asks for what the analysis gives
PROMISED = SET + "promised_action_check_enabled"
CHAT_NATIVE = SET + "chat_native_tools_enabled"
CHAT_SMS = SET + "chat_sms_enabled"
CHAT_READS = {"contract_chat": PRIVATE + "cv2_contract_chat", "texts_chat": PRIVATE + "cv2_scenario_texts_chat", "report_chat": PRIVATE + "cv2_install_report_chat"}
PHRASES_FIRST = "Before %s goes on: does every commit phrase name its action? \"One moment.\" would start one at any pause (checkpoints.md, H43)" % PROMISED
QUEUED_S = 300  # a text that still waits to go out keeps the session open, this long at most
CHAT = ("color", "client_website_url", "agent_name", "greeting_phrase")
PLATFORM_CHATS = ("vibe_agent", "workflow_builder")  # the chats of the platform's own builder, on a newo.ai page: no caller sees them
CONTRAST = 4.5  # white letters on the brand colour, the usual measure for readable text
BOOK = "project_attributes_agent_flight_book_url"
RECORD = "project_attributes_private_health_check"  # the last check, for Knowledge Studio
TRANSLATED = PRIVATE + "cv2_translation_report"
# The voices of the platform; a voice that is not here is judged by ear
FEMALE = set("achernar aoede autonoe callirrhoe despina erinome gacrux kore laomedeia leda pulcherrima sulafat vindemiatrix zephyr eve ara".split())
MALE = set("achird algenib algieba alnilam charon enceladus fenrir iapetus orus puck rasalgethi sadachbia sadaltager schedar umbriel "
           "zubenelgenubi rex leo".split())
# Languages in which "I" has a gender ("estoy segura", "я записала"); how a style text says which one
GENDERED = set("arabic bulgarian catalan croatian czech french greek gujarati hebrew hindi italian latvian lithuanian polish portuguese punjabi "
               "romanian russian serbian slovak slovenian spanish ukrainian urdu".split())
SAYS_GENDER = re.compile(r"\b(wom[ae]n|female|feminine|m[ae]n|male|masculine|mujer|hombre|femenin\w*|masculin\w*|femminil\w*|maschil\w*|"
                         r"donna|uomo|femme|homme|f[ée]minin\w*|mulher|homem|feminin\w*|женщин\w*|женск\w*|мужчин\w*|мужск\w*|жінк\w*|чоловік\w*|"
                         r"kobiet\w*|mężczyzn\w*|żeńsk\w*|męsk\w*)\b", re.I)
OWN_NAME = {"spanish": "español", "german": "deutsch", "french": "français", "italian": "italiano", "portuguese": "português", "russian": "русск",
            "ukrainian": "українськ", "polish": "polsk", "dutch": "nederlands", "turkish": "türkçe", "hindi": "हिन्दी", "english": "inglés"}
NO_DIGITS = re.compile(r"(end(ing|s)?\s+(in|with)|terminad[oa]s?\s+en|termina\s+en)\s+(the|your|its|los|sus)?\s*(last|últimos)\s+(four|4|cuatro)", re.I)
DIGITS = re.compile(r"\d{2}|(\b(\d|zero|oh|one|two|three|four|five|six|seven|eight|nine|cero|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve)\b\W*){2}", re.I)
PLAIN = re.compile(r"\[\[\s*[\w.]+\s*\]\]")  # the only form that the template fills in
MIGRATE = ("not built on the Flight Book harness. Recommend the migration first: a new Flight Book and a new agent, unless its creator "
           "says on purpose that the old one stays (references/after-the-check.md)")
OWED = """
This was part 2 of 4. The check is not finished without the others (nfb-health-check, "Steps"):
  part 1  the conversations: why people call, how they end (a short check: the last ten, --calls)
  part 3  the Flight Book: tools/book_check.py with --report, all twelve tabs, Contract Design and Executive Summary too
  part 4  the sample dialogs against the installed contract (a full check)
Then the report: for each point the rule, what was seen, what callers notice, and the decision or one question. No bare fact."""
RECORDED = re.compile(r"(may|will|might) be recorded|call is (being )?recorded", re.I)


def parsed(value):
    if isinstance(value, str) and value.strip()[:1] in ("{", "["):
        try:
            return json.loads(value)
        except ValueError:
            return {}
    return value if isinstance(value, (dict, list)) else {}


class Health:
    def __init__(self, settings, connectors, calls, events=None, silent=(), book="", industry="", no_sound="", name="", role="", instructions=(), web_chat=None,
                 dialogs=None, no_caller_id="", analysis="", new_agent=False, code=None):
        self.industry, self.no_sound, self.name, self.role = industry, no_sound, name, role
        self.settings, self.calls, self.events, self.silent, self.book = settings, calls, events, set(silent), book
        self.instructions = instructions
        self.dialogs, self.no_caller_id, self.unsure = dialogs, no_caller_id, []  # unsure: calls that ask for a number, and nobody noted whether one arrived
        self.analysis, self.new_agent, self.code = analysis, new_agent, code  # code: the account's own projects; [] when there are none
        self.web_chat = web_chat  # what the Requirements say: True, False, or None when nobody gave it
        self.voice = {k: v for k, v in ((connectors or {}).get("voice") or {}).items() if k in VOICE}
        self.all, self.chat = (connectors or {}).get("all"), (connectors or {}).get("chat") or {}
        self.out, self.gaps, self.heard_calls = [], [], 0
        self.nameless, self.tools, self.waits = 0, {}, []
        self.layer = self.json(SET + "cv2_contract_org_layer")
        self.contract = Contract(self.json(PRIVATE + "cv2_contract"))
        self.texts = self.json(PRIVATE + "cv2_scenario_texts")
        self.report = self.json(PRIVATE + "cv2_install_report")

        self.letters, self.typed = {}, []  # letter -> its words in the calls; chats that ask whether a typed value is right

    def red(self, point, text):
        self.out.append(("RED", "%s  %s" % (point, text)))

    def look(self, point, text):
        self.out.append(("LOOK", "%s  %s" % (point, text)))

    def unseen(self, point, text):
        """A LOOK about something that was not read: the line for the log names the point."""
        self.gaps.append(point)
        self.look(point, text)

    def get(self, name):
        value = str(self.value(name) or "").strip()
        return "" if value == "***" else value

    def value(self, name):
        """The setting, also when the file holds the whole answer of get_agent_contract."""
        found = self.settings.get(name)
        answer = parsed(found)
        if isinstance(answer, dict) and "part" in answer and "body" in answer:
            return stored(unwrap(answer, name))
        return stored(answer) if isinstance(answer, dict) and "error" in answer else found

    def unread(self, name):
        """Missing in the file, or hidden: nobody knows its value, so it is neither right nor wrong."""
        return name not in self.settings or str(self.value(name)).strip() == "***"

    def json(self, name):
        if str(self.settings.get(name)).strip() == "***":
            sys.exit("%s is hidden (***). Read it with get_agent_contract of Knowledge Studio." % name)
        found = parsed(self.settings.get(name))
        if isinstance(found, dict) and "part" in found and "body" in found:  # the whole answer of get_agent_contract
            found = unwrap(found, name)
        return found if isinstance(found, dict) else {}

    def seconds(self, name, default):
        value = self.get(name)
        return float(value) if re.fullmatch(r"\d+(\.\d+)?", value) else default

    # ------------------------------------------------------------ the points

    def installed(self):
        if not self.contract.scenarios:
            if self.unread(PRIVATE + "cv2_contract"):
                return self.unseen("H1", "the installed contract was not read. There is none: the agent is %s" % MIGRATE)
            return self.red("H0", "no installed contract: %s" % MIGRATE)
        if self.report.get("installed") is not True:
            self.red("H1", "the install report does not say installed: true")
        for key in ("reference_conflicts", "ignored_layer_keys"):
            for item in listed(self.report.get(key)):
                self.red("H1", "install report, %s: %s" % (key, item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)))
        for item in listed((self.report.get("scenario_texts") or {}).get("conflicts")):
            self.red("H1", "two texts contradict each other: %s" % (item if isinstance(item, str) else json.dumps(item, ensure_ascii=False)))
        for item in listed(self.report.get("flag_warnings")):
            code = item.get("code", "") if isinstance(item, dict) else ""
            text = item.get("text", "") if isinstance(item, dict) else str(item)
            point = {"action_without_commit": "H4", "useful_switches_off": "H2"}.get(code, "H1")
            (self.red if code == "action_without_commit" else self.look)(point, "the installation itself warns: %s" % text)
        if self.report.get("ran"):
            self.look("H2", "installed on %s. Which template version is it, and which is the published one?" % str(self.report["ran"])[:10])

    def words(self):
        warned = json.dumps(self.report.get("flag_warnings") or "")
        for name, tool in self.contract.native.items():
            target = self.contract.platform.get(tool.get("target") or "", {})
            if QUIET_TOOL.match(name) or name == "route_call" or name in warned or (tool.get("target") and target.get("enabled") is not True):
                continue
            if self.may_listen(name):
                continue  # a phrase here would call the tool twice
            if not ((tool.get("commit") or target.get("commit") or {}).get("phrases")):
                self.look("H4", "%s has no words before the call. Does a step give them?" % name)
        for name, places in without_words(self.contract, self.silent):
            self.red("H44", "%s may be called without a word (%s): neither its description nor a general rule that the layout shows orders the line first"
                     % (name, ", ".join(places)))
        own = json.dumps(self.layer, ensure_ascii=False)
        for name, scenario in self.contract.scenarios.items():
            for order in dict.fromkeys(m.group(0) for m in silences(json.dumps(scenario, ensure_ascii=False))):
                self.red("H5", "%s orders silence (\"%s\"), from %s" % (name, order, "this agent's layer" if order in own else "the template"))
        greeting = " ".join(self.get(AGENT + n) for n in ("voice_greeting_phrase", "background", "communication_style"))
        for order in dict.fromkeys(m.group(0) for m in silences(greeting)):
            self.red("H5", "the persona texts order silence (\"%s\")" % order)

    def words_written(self):
        """H44: the contract itself gives the agent its words before EVERY tool, the routing tool and the notes included."""
        steps = {}
        for name, scenario in self.contract.scenarios.items():
            for phase in listed(scenario.get("phases")):
                if isinstance(phase, dict) and phase.get("native"):
                    steps.setdefault(phase["native"], []).append(str(phase.get("step") or phase.get("ready") or ""))
        quiet = []
        for name, tool in self.contract.native.items():
            if not isinstance(tool, dict):
                continue
            target = self.contract.platform.get(tool.get("target") or "", {})
            if self.may_listen(name) or (tool.get("target") and target.get("enabled") is not True):
                continue
            commit = tool.get("commit") or target.get("commit")
            told = str((tool.get("schema") or {}).get("description") or "") + " " + " ".join(steps.get(name, []))
            if isinstance(commit, dict) and commit.get("phrases") or SAYS_FIRST.search(told):
                continue
            if name.startswith(("record_", "note_")):
                quiet.append(name)
            else:
                self.red("H44", "%s: neither a commit phrase, nor its description, nor its step gives the agent words before the call" % name)
        if quiet:
            self.look("H44", "tools that only note a value and start without words: %s. By voice each can cost seconds of silence. Take the value as an argument of the action "
                      "that needs it and switch the note off, or give it words (step-text.md, \"Words before every tool\")" % ", ".join(sorted(quiet)))

    def base_sample(self):
        """H45: made from a sample of the library? Then a better version of it can be worth an update."""
        name, _, version = str(self.contract.data.get("_sample") or "").partition(" ")
        if not version:
            return
        card = samples.LIBRARY / name / "sample.json"
        if not card.is_file():
            return self.look("H45", "made from the sample %s %s, which this copy of the harness does not have" % (name, version))
        newest = samples.load(card)
        if newest["version"] != version:
            self.look("H45", "made from the sample %s %s; the library has %s: %s. Recommend it when it repairs what the calls showed" % (
                name, version, newest["version"], newest.get("news") or "read its dialogs.md"))

    def one_place(self):
        """H54: a parameter of the business stands once, in "nouns" of the layer."""
        if self.unread(SET + "cv2_contract_org_layer"):
            return self.unseen("H54", "the layer was not read, and the installed contract no longer shows which values were filled in")
        for level, text in parameters.check(self.layer or {}, {**self.contract.data, "_texts": self.texts}, {"project_attributes_faq": self.get("project_attributes_faq")}):
            (self.red if level == "RED" else self.look)("H54", text)

    def own_number(self):
        """H55: the number the caller rings from is offered by its last four digits, never asked for; in the dialogs, the contract and the calls."""
        found = caller_number.in_contract({**self.contract.data, "texts": self.texts, "layer": self.layer}, {caller_number.SWITCH: self.get(caller_number.SWITCH)}, self.no_caller_id)
        if self.dialogs is not None:
            found += [(level, "sample dialogs, " + text) for level, text in caller_number.in_dialogs(self.dialogs, self.no_caller_id)]
        elif self.book:
            self.unseen("H55", "the sample dialogs were not given (--dialogs), so they are not checked for a question for a number that is already there")
        for level, text in found:
            (self.red if level == "RED" else self.look)("H55", text)

    def one_number(self, name, call, rows):
        lines = [("agent" if r == "agent" else "caller", t) for _, r, t in rows if r in ("agent", "user") and not INTERNAL.match(t)]
        known = call.get("caller_id")
        if self.no_caller_id or known is False:
            return
        wrong = caller_number.faults(lines)
        if wrong and known is not True and not caller_number.shows_number(lines):
            return self.unsure.append(name)
        spoken = [d for d, r, t in rows if r in ("agent", "user") and not INTERNAL.match(t)]
        for at, kind in wrong[:2]:
            self.red("H55", "call %s: at %s the agent %s" % (name, clock(spoken[at]), "said the whole number the caller rings from; only its last four digits"
                     if kind == "whole" else "asked for the phone number, and the call had brought it. Right: " + caller_number.RIGHT))

    def texts_seen(self):
        body = json.dumps(self.texts, ensure_ascii=False) + self.get(PRIVATE + "voice_greeting_phrase")
        odd = [found for found in dict.fromkeys(re.findall(r"\[\[[^\[\]]{0,120}\]\]", body)) if not PLAIN.fullmatch(found)]
        if odd:
            self.red("H6", "%d placeholders in a form that nobody fills in, the caller can hear them: %s. Only [[setting]] works" % (len(odd), ", ".join(odd[:3])))
        for name in dict.fromkeys(re.findall(r"\[\[\s*([\w.]+)\s*\]\]", body)):
            if self.unread(name):
                self.unseen("H6", "the texts use [[%s]] and this setting was not read: search the first instruction of a call for \"[[\"" % name)
            elif not self.get(name):
                self.red("H6", "the texts use [[%s]] and the setting is empty: the caller can hear the bracket" % name)
        for name, text in self.texts.items():
            size = len(str(text.get("body") or "") if isinstance(text, dict) else str(text))
            if size > 2 * SCENARIO_MAX and self.contract.blocks_of(name) is None:  # with a layout H49 says it
                self.look("H16", "%s: the model reads %d characters; above %d rules get lost" % (name, size, 2 * SCENARIO_MAX))
        own_steps = {n: listed(d.get("phases")) for n, d in objects(self.layer, "scenarios").items() if d.get("phases")}
        if own_steps:
            self.look("H16", "the layer replaces ALL steps of %s, so improvements of the template do not arrive there" % ", ".join(own_steps))
        for name, steps in own_steps.items():
            long = [len(str(p.get("step", ""))) for p in steps if isinstance(p, dict) and len(str(p.get("step", ""))) > STEP_MAX]
            if long:
                self.look("H16", "%s: %d steps longer than %d characters, the longest %d; split them" % (name, len(long), STEP_MAX, max(long)))
        if "ignored_layer_keys" not in self.report:  # a newer template names them itself
            for key in unread_keys(self.layer or None):
                self.red("H1", "the layer key %s is not read: its text never reaches the model" % key)
        own = json.dumps(self.layer, ensure_ascii=False)
        for said in dict.fromkeys(m.group(0).lower() for m in UNSAID.finditer(own)):
            self.look("H7", "the layer says \"%s\": the sentence itself is missing, so it is left out" % said)
        if DAY.search(own) and self.get(CALENDAR).lower() not in ("true", "1"):
            self.look("H10", "the layer speaks of days, and the calendar of the instruction is not switched on (%s)" % CALENDAR)

    def layouts(self):
        """H49 length, H50 too much, H51 missing: the instruction of each scenario."""
        if not self.contract.scenarios:
            return
        found, left = layout_check.Layouts(self.settings, self.contract, self.instructions).run()
        self.out += found
        if left:
            self.unseen("H49", "%d layouts are only an estimate from the settings: give what the model got in a test call (--instructions)" % left)

    def letter_table(self):
        """One word for each of the 26 letters, everywhere the same (voice-and-chat.md, part 1)."""
        seen = "\n".join(strings([self.texts, self.contract.data])) + "\n" + self.get(AGENT + "voice_speaking_style")
        table = {}
        for letter, word in LETTER.findall(seen):
            table.setdefault(letter.upper(), set()).add(word.lower())
        if table:
            for letter, words in sorted(table.items()):
                if len(words) > 1:
                    self.red("H41", "the letter %s has several words: %s" % (letter, ", ".join(sorted(words))))
                self.table_word(letter, words)
            missing = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c not in table]
            if missing:
                self.red("H41", "addresses are spelled with words for %d of 26 letters; the model makes up the others: %s" % (len(table), " ".join(missing)))
        elif SPELLED.search(seen):
            self.look("H41", "a value is read back letter by letter, and there is no table \"B as in ...\" in English. By voice: add one, or read the table of the other language")
        for letter, words in sorted(self.letters.items()):
            if len(words | table.get(letter, set())) > 1 and not len(table.get(letter, ())) > 1:
                self.look("H41", "in the calls the letter %s was read with other words than one: %s" % (letter, ", ".join(sorted(words | table.get(letter, set())))))

    def table_word(self, letter, words):
        for word in sorted(words):
            if letter != "X" and word[0].upper() != letter:
                self.red("H41", "\"%s as in %s\": the word does not begin with the letter" % (letter, word))

    def two_channels(self):
        """A step that orders a read-back says what happens in a chat (voice-and-chat.md, part 2)."""
        if self.typed:
            self.look("H42", "chats that ask whether a typed value is right: %s" % ", ".join(self.typed[:5]))
        if self.all is None:
            return self.unseen("H42", "the connectors were not read: has the agent a chat?")
        if not any(str(name).startswith("newo_chat/") for name in self.all) or self.web_chat is False:
            return
        if self.on(CHAT_VERSION):
            wrong = (self.report.get("channel_versions") or {}).get("conflicts")
            if wrong:
                self.red("H42", "the chat version of the contract has conflicts: %s" % ", ".join(map(str, listed(wrong)))[:200])
            return self.look("H42", "the chat version is on. Read the (T) chats: no read-back of typed values, no \"let me check\", each action starts and answers. "
                                    "No chat for customers: switch it off and install")
        own, template = [], set()
        for text in orders(self.layer):
            if not WRITTEN.search(text):
                own += read_backs(text)
        mine = "\n".join(orders(self.layer))
        for text in orders(self.contract.data):
            if not WRITTEN.search(text):
                template.update(order for order in read_backs(text) if order not in mine)
        if own:
            self.red("H42", "there is a web chat, and %d places of the layer order a read-back without a word about the chat, the first: \"%s\". "
                            "No chat for customers: write that" % (len(own), own[0][:120]))
        if template:
            self.look("H42", "%d places of the template order a read-back without a word about the chat. Read the chats: does the agent repeat typed values?" % len(template))

    def chat_promises(self):
        """An action that a chat announces also starts when its last detail came in the same reply (voice-and-chat.md, part 2)."""
        if self.on(PROMISED) or self.web_chat is False:
            return
        if self.all is None:
            return self.unseen("H43", "the connectors were not read: has the agent a chat?")
        if not any(str(name).startswith("newo_chat/") for name in self.all):
            return
        if self.on(CHAT_NATIVE):
            self.red("H43", "%s is on without %s: the chat can announce a message and send nothing. Switch the first one off, or both on. %s" % (CHAT_NATIVE, PROMISED, PHRASES_FIRST))
        elif self.unread(PROMISED):
            self.unseen("H43", "%s was not read. Read it by its name; if the account does not have it, it counts as off" % PROMISED)
        else:
            self.look("H43", "there is a web chat, and %s is off: the chat can announce a message and send nothing. A chat for customers: "
                             "recommend True (core 2.1.26 or newer). %s" % (PROMISED, PHRASES_FIRST))

    def chat_version(self):
        """A chat of the Requirements has words of its own in the contract; no chat, no such words."""
        if self.web_chat is None:
            if self.all is None or any(str(name).startswith("newo_chat/") for name in self.all):
                self.unseen("H52", "nobody said whether customers write to this agent: --chat yes or no, as the Requirements have it (Executive Summary, \"Channels\")")
            if not self.on(CHAT_VERSION):
                return
        elif self.unread(CHAT_VERSION):
            return self.unseen("H52", "%s was not read. Read it by its name; if the account does not have it, it counts as off" % CHAT_VERSION)
        elif not self.web_chat:
            if self.on(CHAT_VERSION):
                self.red("H52", "no chat for customers, and %s is on: a text test reads the words of a chat and proves nothing for the calls. Switch it off and install" % CHAT_VERSION)
            return
        elif self.all is not None and not any(str(name).startswith("newo_chat/") for name in self.all):
            self.red("H52", "the Requirements have a web chat, and the agent has no newo_chat connector")
        if not self.on(CHAT_VERSION):
            return self.red("H52", "the Requirements have a web chat, and %s is off: the chat reads the words of a call. Write the chat sides and the (T) dialogs, switch it on, install" % CHAT_VERSION)
        hidden = [part for part, name in CHAT_READS.items() if self.unread(name)]
        if hidden:
            return self.unseen("H53", "what the chat reads was not read: %s (get_agent_contract, each part by its name)" % ", ".join(CHAT_READS[part].split("cv2_")[1] for part in hidden))
        contract, texts, report = (self.json(name) for name in CHAT_READS.values())
        if not texts or report.get("installed") is not True or (report.get("channel_versions") or {}).get("on") is not True:
            return self.red("H52", "%s is on, and no chat version is installed: run the installation, then read contract_chat again" % CHAT_VERSION)
        for level, text in chat_check.problems(self.layer, chat_check.merged(self.contract.data, contract), texts, read_backs, self.get(AGENT + "chat_greeting_phrase"),
                                               self.on(CHAT_SMS), self.on(PROMISED), self.on(CHAT_NATIVE), self.texts):
            (self.red if level == "RED" else self.look)("H53", text)

    def on(self, name):
        return str(self.settings.get(name)).strip().lower() == "true"

    def actions(self):
        for name, tool in self.contract.platform.items():
            if tool.get("enabled") is not True or not (tool.get("commit") or {}).get("phrases"):
                continue
            if not (tool.get("entry_gate") or tool.get("consumes_required")):
                self.look("H8", "%s has no gate and needs no value: only its text (request_when) holds it back" % name)
            if tool.get("idempotency") in (None, "", "free"):
                self.look("H9", "%s may run again with the same data. Right for a lookup, wrong for a booking or a message" % name)

    def timings(self):
        call, goodbye = self.seconds(AFTER_CALL, 60), self.seconds(AFTER_GOODBYE, 10)
        if AFTER_CALL not in self.settings:
            old = self.seconds(SET + "conversation_session_timeout_unfinished_voice", 0)
            (self.red if old > 90 else self.look)("H11", "the agent has no setting %s: an older template, or its account setup has not run since the "
                                                  "update. A dropped call then closes after %s" % (AFTER_CALL, "%.0f s" % old if old else "the template's default"))
        elif call > 60:
            self.red("H11", "a call without a goodbye stays open for %.0f s; the standard is 60" % call)
        if goodbye > 10 and AFTER_CALL in self.settings:
            self.red("H11", "a call stays open for %.0f s after the goodbye; the standard is 10" % min(goodbye, call))
        chat = self.seconds(SET + "conversation_session_timeout_unfinished_chat", 580)
        if chat < 580:
            self.look("H12", "an unfinished chat closes after %.0f s, the default is 580: a value of a test run that nobody put back?" % chat)

    def after_the_call(self):
        """H56: no analysis after a call, unless a requirement asks for it; and without it a dropped call stays open for the caller."""
        finding = self.red if self.new_agent else self.look
        if self.unread(ANALYSIS):
            return self.unseen("H56", "%s was not read. Read it by its name; empty or missing counts as on" % ANALYSIS)
        if self.get(ANALYSIS).lower() != "false":
            if not self.analysis:
                finding("H56", "after each conversation a model still writes a summary, a category and statistics, and no requirement was named that asks for it "
                               "(--analysis). %s" % ("Set both to False: %s, %s" % (ANALYSIS, CLOSE_AT_HANGUP) if self.new_agent else
                                                     "New agents have it off. Here it is the owner's choice: somebody may read the reports"))
            return
        if self.analysis:
            self.red("H56", "%s asks for a result of the analysis after the call, and %s is False: no report, summary or category is made" % (self.analysis, ANALYSIS))
        elif self.unread(CLOSE_AT_HANGUP):
            self.unseen("H56", "%s was not read. Read it by its name" % CLOSE_AT_HANGUP)
        if self.on(CLOSE_AT_HANGUP) and self.seconds(AFTER_CALL, 60) > 0:  # 0: every call is a new conversation, on purpose
            finding("H56", "the session closes at the hang-up: a caller whose line dropped starts from zero. Set %s to False, and read it again after every install" % CLOSE_AT_HANGUP)

    def by_state(self):
        """H57: nothing decides by the wording of what was said, in the code of the account's own projects and in the conditions of its layer."""
        if self.code is None:
            self.unseen("H57", "the code of the account's own projects was not given (--code; none when it has only the template), so it is not checked for conditions on spoken words")
        for path in self.code or ():
            number, hits = speech_words.in_code(path)
            if not number:
                self.unseen("H57", "%s holds no .nsl code, so nothing was checked there" % path)
            for name, line, expression in hits:
                self.red("H57", "%s:%d decides by the words of a line: %s" % (name, line, expression))
        for level, text in speech_words.in_layer(self.layer):
            self.look("H57", text)

    def own_queue(self):
        if self.unread(OWN_QUEUE):
            self.unseen("H40", "%s was not read. Read it by its name; if the account does not have it, its core is older than 2.1.25" % OWN_QUEUE)
        elif self.get(OWN_QUEUE).lower() != "true":
            self.look("H40", "all conversations of the account share one queue: with several at once the agent works late with what a person said. "
                             "Recommend True for %s (core 2.1.25 or newer)" % OWN_QUEUE)

    def who_is_who(self):
        """H48: the name of the account and the Agents tab say PROD, RC or STAGE, and the same."""
        if not self.name:
            return self.unseen("H48", "the name of the account was not given (--name, --role)")
        for why in (roles.wrong_role(self.role) if self.role else "", roles.wrong_name(self.name, self.role if self.role in roles.ALL else "")):
            if why:
                self.look("H48", why + ". Recommend it strongly: everybody must see at once which agent real callers reach")

    def behind_the_voice(self):
        """H47: a quiet sound that fits the place, on the phone and on the web."""
        layer = self.get(SET + "cv2_contract_org_layer")
        name = re.search(r"""["']_sample["']:\s*["']([\w-]+)/""", layer)
        known = [name[1] if name else ""] + [self.get(k) for k in ABOUT]
        fits = sound.fitting(self.industry) if self.industry else sound.fitting(*known[:3]) or sound.fitting(*known[3:])
        for connector in VOICE:
            got = self.voice.get(connector)
            if got is None:
                continue
            if sound.ON not in got:
                self.unseen("H47", "%s: %s was not read" % (connector, sound.ON))
            elif str(got[sound.ON]).lower() != "true":
                if self.no_sound:
                    self.look("H47", "%s: no sound behind the voice, as the owner asked in %s" % (connector, self.no_sound))
                else:
                    self.red("H47", "%s: no sound behind the voice, so a pause sounds like a lost call. Recommend %s, volume low. Only the owner's own wish, "
                                    "in Requirements, makes silence right (--no-sound <requirement>)" % (connector, fits[0] if fits else "the sound of the industry"))
            elif sound.TRACK not in got:
                self.unseen("H47", "%s: %s was not read" % (connector, sound.TRACK))
            else:
                now = str(got[sound.TRACK] or "").strip() or "reception"  # the connector's own default
                if not fits:
                    self.look("H47", "%s: the sound is %s. Does it fit this business? Its settings do not name the industry (--industry)" % (connector, now))
                elif now not in fits:
                    self.red("H47", "%s: the sound is %s, and this business sounds like %s. Recommend the change" % (connector, now, fits[0]))
                if str(got.get(sound.VOLUME, "low")).strip().lower() not in ("low", ""):
                    self.look("H47", "%s: the sound is %s; the standard is low, so that the words stay clear" % (connector, got[sound.VOLUME]))

    def sound(self):
        if not self.voice:
            return self.unseen("H13", "the voice connectors were not given, so the languages and the sound are not checked")
        for name in VOICE:
            got = self.voice.get(name)
            if got is None:
                self.unseen("H13", "%s was not read" % name)
                continue
            mode, model = str(got.get("v2v_mode")), str(got.get("genai_v2v_model"))
            needed = ["v2v_mode", "%s_v2v_voice" % (mode if got.get("v2v_mode") else "<v2v_mode>"), "v2v_mode_user_stt", "followup_enabled"] + list(STANDARD)
            if mode == "genai":
                needed += ["genai_v2v_model"] + ([] if "2.5" in model else [HEARS, SPEAKS])
            if str(got.get("followup_enabled")).lower() == "true":
                needed += ["followup_phrase", "followup_final_phrase"]
            missing = [key for key in needed if key not in got]
            if missing:
                self.unseen("H14", "%s: not read: %s" % (name, ", ".join(missing)))
            if mode == "genai" and "2.5" not in model:
                empty = [key for key in (HEARS, SPEAKS) if not str(got.get(key) or "").strip()]
                if empty:
                    self.red("H13", "%s: %s empty, so the model guesses the language" % (name, " and ".join(empty)))
                elif self.get(AGENT + "primary_language"):
                    check_connectors({"primary": self.get(AGENT + "primary_language"), "secondary": self.second()}, {n: got for n in VOICE},
                                     lambda text: self.red("H13", text) if name == text.split()[0] else None,
                                     lambda text: self.look("H13", text) if name == text.split(":")[0].split()[0] else None)
            if str(got.get("followup_enabled")).lower() == "true" and not all(str(got.get("followup_" + k) or "").strip() for k in ("phrase", "final_phrase")):
                self.red("H14", "%s: followup_enabled is on without its two phrases; the platform refuses every later write of settings, the languages too" % name)
            if str(got.get("v2v_mode_user_stt")) not in ("None", "", "none"):
                self.red("H14", "%s: the caller is transcribed by %s; the standard is None" % (name, got.get("v2v_mode_user_stt")))
            for key, right in STANDARD.items():
                if key in got and not str(got.get(key)).startswith(right):
                    self.look("H14", "%s: %s is %s, the standard is %s" % (name, key, got.get(key), right))
        self.behind_the_voice()
        if len(self.voice) == 2:
            phone, web = (self.voice[n] for n in VOICE)
            other = sorted(k for k in set(phone) & set(web) if re.search("v2v|language|krisp|background", k) and phone[k] != web[k])
            if other:
                self.red("H14", "phone and web differ, so a web test proves nothing for the phone: %s" % ", ".join(other))

    def chat_widget(self):
        if not self.chat:
            if any(str(n).startswith("newo_chat/") for n in self.all or []):
                self.unseen("H39", "the web chat was not read: its colour, website, name and greeting")
            return
        site = self.get("project_business_website_url")
        for name, got in self.chat.items():
            missing = [key for key in CHAT if key not in got]
            if missing:
                self.unseen("H39", "%s: not read: %s" % (name, ", ".join(missing)))
            color, there = str(got.get("color") or "").strip(), str(got.get("client_website_url") or "").strip()
            if name in PLATFORM_CHATS and there and all(host(page).endswith(".newo.ai") for page in there.split(",")):
                continue
            if "color" in got and not color:
                (self.red if site or there else self.look)("H39", "%s has no colour, so the chat shows the standard blue and not the colour of the business" % name)
            elif color and not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
                self.red("H39", "%s: the colour \"%s\" is not of the form #RRGGBB" % (name, color[:20]))
            elif color and contrast(color) < CONTRAST:
                self.look("H39", "%s: white letters on %s are hard to read (%.1f to 1, at least %.1f): take the darker brand colour" % (name, color, contrast(color), CONTRAST))
            pages = [page for page in there.split(",") if page.strip() and not host(page).endswith(".newo.ai")]
            if site and there and not any(same_site(site, page) for page in pages):
                self.red("H39", "%s stands on the website %s, and the business has %s" % (name, ", ".join(host(page) for page in pages or [there]), host(site)))
            for key, setting in (("agent_name", AGENT + "name"), ("greeting_phrase", AGENT + "chat_greeting_phrase")):
                own = self.get(setting)
                if own and str(got.get(key) or "").strip() and " ".join(str(got[key]).split()) != " ".join(own.split()):
                    self.red("H39", "%s: %s is another one than in the settings (%s): run the account setup" % (name, key, setting))

    def facts(self):
        said, ready = self.get(AGENT + "voice_greeting_phrase"), self.get(PRIVATE + "voice_greeting_phrase")
        if self.unread(PRIVATE + "voice_greeting_phrase"):
            self.unseen("H15", "the greeting that the phone speaks was not read (%svoice_greeting_phrase): listen to the first words of a test call" % PRIVATE)
        elif not ready:
            (self.red if self.voice else self.look)("H15", "the phone has no greeting, so a call opens in silence%s: fill %svoice_greeting_phrase "
                                                           "if it is empty, then run the account setup" % ("" if self.voice else " (does the agent take calls?)", AGENT))
        business, phonetic = self.get("project_business_name"), self.get("project_business_name_phonetic")
        spoken = said.replace(business, phonetic) if business and phonetic else said  # the account setup puts the phonetic name in
        if said and ready and spoken not in ready:
            self.red("H15", "the phone speaks an older greeting than the one in the settings: run the account setup")
        if RECORDED.search(said):
            self.look("H15", "the greeting itself speaks of recording, and the platform says it too: the caller hears it twice")
        name = self.get(AGENT + "name")
        if name and said and name.split()[-1].lower() not in said.lower():
            self.look("H15", "the greeting does not say the agent's name of the settings (\"%s\")" % name)
        if self.get(AGENT + "multilingual").lower() == "true":
            self.look("H13", "the multilingual switch is on. Who asked for it?")
        if self.second():
            self.look("H13", "second languages: %s. Is each one in the requirements, with its source?" % ", ".join(self.second()))
        there = self.get(BOOK)
        if not there:
            self.red("H0", "no link to a Flight Book (%s is empty). A book exists: write the link. There is none: the agent is %s" % (BOOK, MIGRATE))
        elif not self.book:
            self.unseen("H25", "is the link in %s the right Flight Book? Give --book with the sheet that you opened" % BOOK)
        elif book_state.book_id(there) != self.book:
            self.red("H25", "the link in %s opens another sheet than this agent's Flight Book: write the right link" % BOOK)
        directory, enabled = self.get(SET + "routing_directory"), self.get(SET + "transfer_call_enabled").lower() == "true"
        old_map = self.get(SET + "transfer_call_phone_numbers")
        if directory and directory not in ("{}", "[]") and not enabled:
            self.red("H17", "there is a routing directory, and transfers are switched off: every transfer is refused")
        if enabled and all(self.get(SET + n) in ("", "{}", "[]") for n in ("routing_directory", "transfer_call_phone_numbers")):
            self.look("H17", "transfers are switched on and no number was found. Ask the user: which number, for whom, at which hours?")
        if directory and directory not in ("{}", "[]") and old_map not in ("", "{}", "[]"):
            self.look("H17", "the routing directory and the old transfer map are both filled; the map should be empty")
        self.look("H18", "test mode is %s. On: texts, e-mails and transfers are only simulated" % (self.get(SET + "test_mode") or "empty"))
        mails = sorted(k for k, v in self.settings.items() if re.search(r"[\w.+-]+@[\w-]+\.\w", str(v)) and not k.startswith(PRIVATE)
                       and len(str(v)) < 300)
        if mails:
            self.look("H18", "%d settings hold an e-mail address; is each the right receiver? %s" % (len(mails), ", ".join(mails[:12])))
        if self.all is None:
            self.unseen("H3", "the list of all connectors was not given: is notification_timer there?")
        elif not any("notification_timer" in str(n) for n in self.all):
            self.red("H3", "the connector notification_timer is missing: timeouts, checks of silence and late results do not run")

    def second(self):
        return names(self.get(AGENT + "secondary_languages"))

    def languages(self):
        primary = self.get(AGENT + "primary_language")
        if not primary:
            return self.red("H13", "the agent has no primary language (%sprimary_language is empty)" % AGENT)
        if primary.lower() != "english":
            done, switch = parsed(self.value(TRANSLATED)), self.get(SET + "cv2_translate_directives").lower()
            parts = [done, done.get("sections") if isinstance(done.get("sections"), dict) else {}]
            if switch != "true":
                self.red("H29", "the agent speaks %s, and its instructions and waiting phrases reach it in English (cv2_translate_directives is %s)" % (primary, switch or "empty"))
            elif self.unread(TRANSLATED):
                self.unseen("H29", "the translation report was not read (%s): listen in a test call whether a fixed line comes in another language" % TRANSLATED)
            elif not done:
                self.red("H29", "there is no translation report: nobody knows whether the instructions are in %s" % primary)
            elif str(done.get("lang") or "").lower() != primary.lower():
                self.red("H29", "the instructions were translated into %s, the agent speaks %s" % (done.get("lang") or "no language", primary))
            elif done.get("complete") is not True or any(p.get("failed") or p.get("left") for p in parts):
                self.red("H29", "the translation is not complete: %s of the core texts, %d failed, %d waiting" % (
                    done.get("coverage") or "?", sum(len(listed(p.get("failed"))) for p in parts), sum(int(p.get("left") or 0) for p in parts)))
        spoken = [primary] + [n for n in self.second() if n.lower() != primary.lower()]
        lacks = {}
        for tools in (self.contract.native, self.contract.platform):
            for name, tool in tools.items():
                phrases = (tool.get("commit") or {}).get("phrases") if tool.get("enabled") is not False else None
                have = [k.lower() for k, v in phrases.items() if str(v or "").strip()] if isinstance(phrases, dict) else []
                for language in spoken if have else []:
                    if language.lower() not in have:
                        lacks.setdefault(language, []).append(name)
        for language, tools in lacks.items():
            (self.red if language == primary else self.look)("H29", "no phrase in %s before %s: the agent translates it itself, each time in another way" % (language, ", ".join(tools)))
        style = self.get(AGENT + "voice_speaking_style")
        if len(spoken) > 1 or primary.lower() != "english":
            silent = [n for n in spoken if n.lower() not in style.lower() and OWN_NAME.get(n.lower(), n.lower()) not in style.lower()]
            if silent:
                self.look("H30", "the speaking style does not name %s: it should say which languages the agent speaks, and which first" % ", ".join(silent))
        extra = [n for n in CODES if re.search(r"\b%s\b" % n, style, re.I) and n not in [s.lower() for s in spoken]]
        if extra:
            self.look("H30", "the speaking style names %s, which is not a language of this agent" % ", ".join(n.capitalize() for n in extra))
        gendered = [n for n in spoken if n.lower() in GENDERED]
        gender = self.get(AGENT + "gender").lower()
        if gendered and gender not in ("female", "male"):
            self.red("H30", "in %s \"I\" is feminine or masculine, and the agent has no gender (%sgender is %s)" % (", ".join(gendered), AGENT, gender or "empty"))
        if gendered and not SAYS_GENDER.search(style):
            self.look("H30", "the speaking style does not say that the agent speaks of itself as a woman or as a man; %s needs it" % ", ".join(gendered))
        for connector, got in self.voice.items():
            voice = str(got.get("%s_v2v_voice" % got.get("v2v_mode")) or "").strip()
            sounds = "female" if voice.lower() in FEMALE else "male" if voice.lower() in MALE else ""
            if gender in ("female", "male") and sounds and sounds != gender:
                self.red("H31", "%s speaks with the %s voice %s, and the agent is %s" % (connector, sounds, voice, gender))
            elif connector == VOICE[0]:
                self.look("H31", "the agent is called \"%s\", its gender is %s, its voice is %s (%s): do the three fit together?" % (
                    self.get(AGENT + "name"), gender or "empty", voice or "not read", sounds or "listen to it"))

    def heard(self):
        ran = when(self.report.get("ran"))
        calls, channels = [], {}
        for call in self.calls:
            rows = [(when(m.get("datetime")), m.get("role"), str(m.get("text") or "")) for m in listed(call.get("messages") if isinstance(call, dict) else None)
                    if isinstance(m, dict)]
            if rows:
                channels[str(call.get("id") or "a call")[:8]] = call
                calls.append((str(call.get("id") or "a call")[:8], sorted(rows, key=lambda r: r[0] or datetime.datetime.max)))
        if len(calls) < len(self.calls):
            self.look("H19", "%d of %d files hold no conversation: not checked" % (len(self.calls) - len(calls), len(self.calls)))
        if not self.calls:
            self.look("H19", "no conversation was given: the last calls are not checked")
        old = [c for c in calls if ran and any(d for d, _, _ in c[1]) and max(d for d, _, _ in c[1] if d) < ran]
        if old:
            self.look("H19", "%d of %d conversations are older than the last install (%s) and were left out: they show the agent of that day" % (len(old), len(calls), str(ran)[:10]))
        for name, rows in (c for c in calls if c not in old):
            self.heard_calls += 1
            self.one_call(name, rows)
            if channels[name].get("channel") == "text":
                self.one_chat(name, rows)
            else:
                self.one_number(name, channels[name], rows)
        if self.unsure:
            self.unseen("H55", "%d calls ask for a phone number, and nobody noted whether the call had brought one (%s): run caller_number.py mark with the list of "
                               "sessions, then this check again" % (len(self.unsure), ", ".join(self.unsure[:5])))
        if not self.heard_calls:
            self.gaps.append("H19")

    def one_call(self, name, rows):
        """What was said is never printed: it can hold a name or a number. The time leads to the place."""
        agent = [(d, t) for d, r, t in rows if r == "agent" and not INTERNAL.match(t)]
        if len(agent) > 2 and not any(r == "user" for _, r, _ in rows):
            self.red("H14", "call %s: %d lines of the agent and not one of the caller" % (name, len(agent)))
        for at, text in agent:
            if "[[" in text:
                self.red("H6", "call %s: a bracket [[ was said at %s" % (name, clock(at)))
            if not re.search(r"\w", text) or re.search(r"<(no speech|!--|/?\w+ alt=)", text) or SILENCE.fullmatch(text.strip(" .")):
                self.red("H5", "call %s: at %s the agent said something that is not speech" % (name, clock(at)))
            words = NO_DIGITS.search(text)
            if words and not DIGITS.search(text[words.end():]):
                self.red("H20", "call %s: at %s the agent said \"the last four digits\" and not the digits" % (name, clock(at)))
            for letter, word in LETTER.findall(text):
                self.letters.setdefault(letter.upper(), set()).add(word.lower())
        said = [t for _, t in agent]
        there = sum(1 for t in said if STILL_THERE.search(t))
        if there > 1:
            self.look("H19", "call %s: \"are you there\" %d times" % (name, there))
        again = [d for i, (d, t) in enumerate(agent) if len(t) > 25 and t in said[:i]]
        if again:
            self.look("H19", "call %s: the same line twice, again at %s" % (name, clock(again[0])))
        speech = [r for r in rows if r[0] and (r[1] == "user" or not INTERNAL.match(r[2]) or ENDED.match(r[2]))]
        waits = [((b[0] - a[0]).total_seconds() - len(b[2]) / SPOKEN, b) for a, b in zip(speech, speech[1:]) if waited(a, b)]
        if waits and max(waits)[0] >= SILENT_S:
            gap, (at, who, _) = max(waits)
            self.look("H4", "call %s: about %.0f s without a word before the %s's line at %s. Was that a tool?" % (name, gap, "caller" if who == "user" else "agent", clock(at)))
        closed = next((d for d, _, t in rows if d and CLOSED.match(t)), None)
        ends = [d for d, _, t in rows if d and ENDED.match(t) and closed and d <= closed]
        late = (closed - ends[-1]).total_seconds() if ends else 0  # a caller who rings again at once stays in the same session
        if late > QUEUED_S + 15 or late > 75 and AFTER_CALL not in self.settings:
            self.red("H11", "call %s closed %.0f s after it ended" % (name, late))
        elif late > 75:
            self.look("H11", "call %s closed %.0f s after it ended. Right only when a text was still waiting to go out" % (name, late))

    def one_chat(self, name, rows):
        for (_, asked, value), (at, role, answer) in zip(rows, rows[1:]):
            if asked == "user" and role == "agent" and TYPED.search(value) and TYPED.search(answer) and IS_RIGHT.search(answer):
                self.typed.append("%s at %s" % (name, clock(at)))
                return

    def spoken(self):
        """Words before a tool, counted in the calls: the text of the contract only says that they are planned."""
        if self.events is None:
            if any(m.get("text", "").startswith("System log: Tool called") for c in self.calls if isinstance(c, dict)
                   for m in listed(c.get("messages")) if isinstance(m, dict) and isinstance(m.get("text"), str)):
                self.unseen("H4", "tools were called, and nobody counted whether the agent spoke before them: give the events of the voice calls (--events), or listen to five calls and write the count. "
                                  "Only chats: write that")
            return
        ran, calls = when(self.report.get("ran")), {}
        for event in self.events:
            if moment(event.get("datetime")) and event.get("session_id"):
                key = event.get("external_event_id") or (event["datetime"], event.get("reference_idn"))
                kept = calls.setdefault(event["session_id"], {})
                if key not in kept or not kept[key].get("arguments"):  # each flow stores the event again; one copy may lack the tool's name
                    kept[key] = event
        for events in calls.values():
            events = sorted(events.values(), key=lambda e: moment(e["datetime"]))
            if not ran or moment(events[-1]["datetime"]) >= ran:
                self.turns(events)
        nameless, tools, waits = self.nameless, self.tools, self.waits
        if nameless:
            self.unseen("H4", "%d tool calls came without the tool's name: read tool_called again, alone, in smaller pages" % nameless)
        total, said = sum(len(v) for v in tools.values()), sum(sum(v) for v in tools.values())
        if not total:
            if not nameless:
                self.unseen("H4", "the events hold no tool call that needs words, with the speech around it, since the last install")
            return
        self.look("H4", "the agent spoke before %d of %d tool calls (%d%%)" % (said, total, 100 * said // total))
        if said < total:
            worst = sorted(((len(v) - sum(v), len(v), n) for n, v in tools.items() if not all(v)), reverse=True)
            text = "no words before the tool: %s%s" % (", ".join("%s %d of %d" % (n, quiet, all_) for quiet, all_, n in worst[:5]),
                                                      "; the caller waited up to %.1f s for a word" % max(waits) if waits else "")
            (self.red if total >= FEW and said < SAID * total else self.look)("H4", text)

    def turns(self, events):
        """One call: for each tool, did the agent start to speak after the caller's last words, or was it speaking at that moment?"""
        if not any(e.get("reference_idn") == "agent_speech_started" for e in events):
            return  # the speech of this call was not read
        ends = any(e.get("reference_idn") == "agent_speech_ended" for e in events)  # without them nobody knows how long the agent spoke
        heard = spoke = None
        speaking = False
        waiting = []
        for event in events:
            kind, at = event.get("reference_idn"), moment(event["datetime"])
            if kind == "user_speech_ended":
                heard, spoke = at, speaking
            elif kind == "agent_speech_started":
                self.waits += [(at - since).total_seconds() for since in waiting]
                spoke, speaking, waiting = True, ends, []
            elif kind == "agent_speech_ended":
                speaking = False
            elif kind == "tool_called" and heard:
                given = {a.get("name"): a.get("value") for a in listed(event.get("arguments")) if isinstance(a, dict)}
                name = str(given.get("name") or "")
                if not name:
                    self.nameless += 1
                elif not (QUIET_TOOL.match(name) or name in self.silent or self.may_listen(name) or urgent(name, given.get("parameters"))):
                    self.tools.setdefault(name, []).append(bool(spoke))
                    if not spoke:
                        waiting.append(heard)

    def may_listen(self, name):
        """The result of this tool can be an order to listen: the agent says its own line first."""
        tool = self.contract.native.get(name) or {}
        return "SILENT" in ((tool.get("answer_scheduling") or {}).get("when_result_has") or {}).values()

    def run(self):
        for step in (self.who_is_who, self.installed, self.words, self.words_written, self.base_sample, self.one_place, self.own_number, self.texts_seen, self.layouts, self.actions, self.timings, self.after_the_call, self.by_state, self.own_queue, self.sound, self.languages, self.facts, self.chat_widget,
                     self.heard, self.letter_table, self.two_channels, self.chat_promises, self.chat_version, self.spoken):
            step()
        order = {"RED": 0, "LOOK": 1}
        return sorted(dict.fromkeys(self.out), key=lambda f: (order[f[0]], int(re.search(r"\d+", f[1]).group(0))))


def when(text):
    try:
        return datetime.datetime.strptime(str(text)[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None


def strings(data, but=()):
    """Every text in a value, however deep, without the comments of the contract and the keys that are named."""
    if isinstance(data, str):
        return [data]
    parts = [v for k, v in data.items() if not str(k).startswith("_") and k not in but] if isinstance(data, dict) else data if isinstance(data, list) else ()
    return [s for part in parts for s in strings(part, but)]


def orders(data):
    """What the agent is told to do: the steps and questions, not the descriptions of values."""
    return dict.fromkeys(strings(data, ("description", "schema")))


def read_backs(text):
    """The sentences that order to read a value back."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text) if CONFIRMS.search(s) and VALUE.search(s) and not NO_ORDER.search(s)]


def contrast(color):
    """White on this colour, 1 to 21 (the WCAG formula)."""
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = (p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts)
    return 1.05 / (0.2126 * red + 0.7152 * green + 0.0722 * blue + 0.05)


def host(url):
    return re.sub(r"^www\.", "", re.split(r"[/?#:]", re.sub(r"^\s*\w+://", "", url.strip()))[0].lower())


def same_site(one, other):
    a, b = host(one), host(other)
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def moment(text):
    """The same with the parts of a second: the words and the tool are often less than a second apart."""
    at = when(text)
    part = re.match(r"\.(\d{1,6})", str(text)[19:])
    return at + datetime.timedelta(seconds=float("0." + part.group(1))) if at and part else at


def urgent(name, parameters):
    """An emergency: the tool's name says so, or a value that is set."""
    given = parsed(parameters)
    return bool(EMERGENCY.search(name) or any(EMERGENCY.search(value) if isinstance(value, str) else value is True and EMERGENCY.search(str(key))
                                              for key, value in (given.items() if isinstance(given, dict) else ())))


def events_of(answers):
    return [e for a in answers for e in listed(a.get("acts") if isinstance(a, dict) else a) if isinstance(e, dict)]


def clock(at):
    return at.strftime("%H:%M:%S") if at else "an unknown time"


def waited(before, line):
    """Was the pause before this line the agent's? After the agent's question the caller may think as long as they like."""
    (_, first, asked), (_, second, text) = before, line
    if ENDED.match(before[2]) or ENDED.match(text):
        return False
    if second == "user":
        return first == "user" or not asked.rstrip().endswith("?") and bool(HELLO.match(text) or STILL_THERE.search(text))
    return first == "user" or not asked.rstrip().endswith("?")


def contract_hash(text):
    if not re.fullmatch(r"null|[0-9a-f]{64}", text.strip().lower()):
        raise argparse.ArgumentTypeError("copy contract_sha256 as get_agent_contract gives it: 64 characters, or null")
    return text.strip().lower()


def record(at, red, sha):
    """What Knowledge Studio compares with the agent before test calls."""
    return json.dumps({"at": datetime.datetime.fromtimestamp(at, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "red": red,
                       "harness": stay_current.version(), "contract_sha256": None if sha == "null" else sha})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("settings")
    parser.add_argument("--connectors")
    parser.add_argument("--calls", nargs="*", default=[])
    parser.add_argument("--events", nargs="*")
    parser.add_argument("--silent", nargs="*", default=[])
    parser.add_argument("--agent", default="")
    parser.add_argument("--book", default="")
    parser.add_argument("--contract-sha256", type=contract_hash)
    parser.add_argument("--industry", default="")
    parser.add_argument("--no-sound", default="", metavar="REQUIREMENT")
    parser.add_argument("--name", default="")
    parser.add_argument("--role", default="")
    parser.add_argument("--instructions", nargs="*", default=[])
    parser.add_argument("--dialogs")
    parser.add_argument("--no-caller-id", default="", metavar="REQUIREMENT")
    parser.add_argument("--code", nargs="+", help="the code of the account's own projects, all except the template; none: it has no other project")
    parser.add_argument("--analysis", default="", metavar="REQUIREMENT", help="the requirement that asks for reports, summaries or statistics after the call")
    parser.add_argument("--new-agent", action="store_true", help="this project builds the agent now: the standards of a new agent are a RED")
    parser.add_argument("--chat", choices=("yes", "no"), help="do customers write to this agent in a web chat, by the Requirements?")
    args = parser.parse_args()
    if args.contract_sha256 and not args.agent:
        parser.error("--contract-sha256 needs --agent <IDN>: the record belongs to one agent, and its last install must be known")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    settings = values(load(args.settings))
    if not settings:
        sys.exit("%s holds no settings" % args.settings)
    connectors = load_object(args.connectors, "the connectors", "voice", "all", "chat")
    health = Health(settings, connectors, [load(p) for p in args.calls],
                    None if args.events is None else events_of([load(p) for p in args.events]), args.silent,
                    book_state.book_id(args.book) or args.book.strip() or book_state.load(args.agent).get("book", ""), args.industry, args.no_sound,
                    args.name.strip(), args.role.strip(), [load(p) for p in args.instructions],
                    {"yes": True, "no": False}.get(args.chat), parse_dialogs(load(args.dialogs)) if args.dialogs else None, args.no_caller_id.strip(),
                    args.analysis.strip(), args.new_agent, [] if args.code == ["none"] else args.code)
    found = health.run()
    code = finish(found, ". No known mistake found in the files.")
    print(OWED + "\n")
    if args.calls and not health.heard_calls:
        print("Not one of the given calls was checked, so there is no line for the log: take newer calls")
        return 1
    red = sum(1 for level, _ in found if level == "RED")
    at = int(min(time.time(), os.path.getmtime(args.settings)))  # the moment of the read: an old read proves nothing about a new install
    if args.agent:
        book_state.save(args.agent, book=health.book, health={
            "at": at, "red": red, "harness": stay_current.version(), "link": bool(health.book) and book_state.book_id(settings.get(BOOK) or "") == health.book})
    gaps = sorted(set(health.gaps), key=lambda point: int(point[1:]))
    if args.contract_sha256:
        # A hash beside a contract that nobody checked would make Studio silent.
        why = ("the installed contract was not read" if "H1" in gaps else
               "the contract was installed after these settings were read" if book_state.load(args.agent).get("installed", 0) > at else "")
        if why:
            print("No record for Knowledge Studio: %s. Read the settings and the contract again, then run this once more" % why)
        else:
            print("For update_attributes: %s" % json.dumps({"updates": [{"idn": RECORD, "value": record(at, red, args.contract_sha256)}]}))
    print("For the Implementation Log: Health check, <moment>: %d RED%s" % (red, "; not checked: " + ", ".join(gaps) if gaps else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())

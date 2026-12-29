#!/usr/bin/env python3
"""Health check of an agent that already exists: the known mistakes, looked up in what is installed now. It only reads files.

  python3 health_check.py settings.json [--connectors connectors.json] [--calls call1.json call2.json ...]

  settings.json    {"<setting>": "<value>", ...} of the agent, all settings, hidden ones too (a list of {"idn", "value"} works as well).
                   The four values Knowledge Studio hides (***) are read with the Newo MCP: contract, scenario texts, install report, layer
  connectors.json  {"voice": {"newo_voice_connector": {...}, "newo_voice_connector_web": {...}}, "all": ["program_timer/notification_timer", ...]}
                   Only named settings of the voice connectors, never the whole connector: it holds a key
  calls            answers of get_session (Newo MCP), one file for each conversation. They stay on this computer

Every line begins with the number of the checkpoint in skills/nfb-health-check/references/checkpoints.md.
RED is a known mistake. LOOK is decided by you. The exit code is 0 only without a RED line. Values of e-mails and numbers are never printed.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import re
import sys

from contract_forge import (CALENDAR, DAY, SCENARIO_MAX, SILENCE, STEP_MAX, UNSAID, Contract, finish, listed, load, objects,
                            unread_keys)

SET, PRIVATE, AGENT = "project_attributes_setting_", "project_attributes_private_dynamic_", "project_representative_agent_"
VOICE = ("newo_voice_connector", "newo_voice_connector_web")
AFTER_CALL, AFTER_GOODBYE = SET + "voice_session_close_after_call_s", SET + "voice_session_close_after_goodbye_s"
HEARS, SPEAKS = "genai_v2v_input_transcription_language_codes", "genai_v2v_speech_language_code"
STANDARD = {"background_sound_enabled": "True", "voice_filter_krisp_noise_suppression_level": "100"}
QUIET_TOOL = re.compile(r"^(record_|note_|tool_)", re.I)  # nobody waits for these; tool_ is the platform's half of a native tool
INTERNAL = re.compile(r"^\s*(→|System log:|Debug log:|\[STATE\])")
STILL_THERE = re.compile(r"(are you (still )?there|still with me|can you hear me)", re.I)
SILENT_S, SPOKEN = 6, 15  # seconds without a word; characters a second (the time of a line is the time when it was finished)
ENDED, CLOSED = re.compile(r"System log: The call ended"), re.compile(r"System log: Session ended")
RECORDED = re.compile(r"(may|will|might) be recorded|call is (being )?recorded", re.I)


def values(data):
    if isinstance(data, dict) and isinstance(data.get("attributes"), list):
        data = data["attributes"]
    if isinstance(data, list):
        data = {r["idn"]: r.get("value") for r in data if isinstance(r, dict) and "idn" in r}
    return data if isinstance(data, dict) else {}


def parsed(value):
    if isinstance(value, str) and value.strip()[:1] in ("{", "["):
        try:
            return json.loads(value)
        except ValueError:
            return {}
    return value if isinstance(value, (dict, list)) else {}


class Health:
    def __init__(self, settings, connectors, calls):
        self.settings, self.calls = settings, calls
        self.voice = {k: v for k, v in ((connectors or {}).get("voice") or {}).items() if k in VOICE}
        self.all = (connectors or {}).get("all")
        self.out = []
        self.layer = self.json(SET + "cv2_contract_org_layer")
        self.contract = Contract(self.json(PRIVATE + "cv2_contract"))
        self.texts = self.json(PRIVATE + "cv2_scenario_texts")
        self.report = self.json(PRIVATE + "cv2_install_report")

    def red(self, point, text):
        self.out.append(("RED", "%s  %s" % (point, text)))

    def look(self, point, text):
        self.out.append(("LOOK", "%s  %s" % (point, text)))

    def get(self, name):
        return str(self.settings.get(name) or "").strip()

    def json(self, name):
        value = self.get(name)
        if value == "***":
            sys.exit("%s is hidden (***). Read it with the Newo MCP (get_customer_attribute)." % name)
        found = parsed(value)
        return found if isinstance(found, dict) else {}

    def seconds(self, name, default):
        value = self.get(name)
        return float(value) if re.fullmatch(r"\d+(\.\d+)?", value) else default

    # ------------------------------------------------------------ the points

    def installed(self):
        if not self.contract.scenarios:
            return self.red("H1", "no installed contract in the settings: not an agent of this harness, or the value was not read")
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
            if not ((tool.get("commit") or target.get("commit") or {}).get("phrases")):
                self.look("H4", "%s has no words before the call. Does a step give them?" % name)
        own = json.dumps(self.layer, ensure_ascii=False)
        for name, scenario in self.contract.scenarios.items():
            for order in dict.fromkeys(m.group(0) for m in SILENCE.finditer(json.dumps(scenario, ensure_ascii=False))):
                self.red("H5", "%s orders silence (\"%s\"), from %s" % (name, order, "this agent's layer" if order in own else "the template"))
        greeting = " ".join(self.get(AGENT + n) for n in ("voice_greeting_phrase", "background", "communication_style"))
        for order in dict.fromkeys(m.group(0) for m in SILENCE.finditer(greeting)):
            self.red("H5", "the persona texts order silence (\"%s\")" % order)

    def texts_seen(self):
        body = json.dumps(self.texts, ensure_ascii=False) + self.get(PRIVATE + "voice_greeting_phrase")
        for name in dict.fromkeys(re.findall(r"\[\[\s*([\w.]+)", body)):
            if name not in self.settings:
                self.look("H6", "the texts use [[%s]] and no such setting was read: search the first instruction of a call for \"[[\"" % name)
            elif not self.get(name):
                self.red("H6", "the texts use [[%s]] and the setting is empty: the caller can hear the bracket" % name)
        for name, text in self.texts.items():
            size = len(str(text.get("body") or "") if isinstance(text, dict) else str(text))
            if size > 2 * SCENARIO_MAX:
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

    def sound(self):
        if not self.voice:
            return self.look("H13", "the voice connectors were not given, so the languages and the sound are not checked")
        for name in VOICE:
            got = self.voice.get(name)
            if got is None:
                self.look("H13", "%s was not read" % name)
                continue
            mode, model = str(got.get("v2v_mode")), str(got.get("genai_v2v_model"))
            if mode == "genai" and "2.5" not in model:
                empty = [key for key in (HEARS, SPEAKS) if not str(got.get(key) or "").strip()]
                if empty:
                    self.red("H13", "%s: %s empty, so the model guesses the language" % (name, " and ".join(empty)))
            if str(got.get("v2v_mode_user_stt")) not in ("None", "", "none"):
                self.red("H14", "%s: the caller is transcribed by %s; the standard is None" % (name, got.get("v2v_mode_user_stt")))
            for key, right in STANDARD.items():
                if key in got and not str(got.get(key)).startswith(right):
                    self.look("H14", "%s: %s is %s, the standard is %s" % (name, key, got.get(key), right))
        if len(self.voice) == 2:
            phone, web = (self.voice[n] for n in VOICE)
            other = sorted(k for k in set(phone) & set(web) if re.search("v2v|language|krisp|background", k) and phone[k] != web[k])
            if other:
                self.red("H14", "phone and web differ, so a web test proves nothing for the phone: %s" % ", ".join(other))

    def facts(self):
        said, ready = self.get(AGENT + "voice_greeting_phrase"), self.get(PRIVATE + "voice_greeting_phrase")
        if said and ready and said not in ready:
            self.red("H15", "the phone speaks an older greeting than the one in the settings: run the account setup")
        if RECORDED.search(said):
            self.look("H15", "the greeting itself speaks of recording, and the platform says it too: the caller hears it twice")
        name = self.get(AGENT + "name")
        if name and said and name.split()[-1].lower() not in said.lower():
            self.look("H15", "the greeting does not say the agent's name of the settings (\"%s\")" % name)
        language = self.get(AGENT + "primary_language")
        if language and language != "English" and self.get(SET + "cv2_translate_directives").lower() in ("", "false"):
            self.red("H13", "the agent speaks %s and its instructions are not translated" % language)
        if self.get(AGENT + "multilingual").lower() == "true":
            self.look("H13", "the multilingual switch is on. Who asked for it?")
        second = parsed(self.get(AGENT + "secondary_languages"))
        if isinstance(second, list) and second:
            self.look("H13", "second languages: %s. Is each one in the requirements and on both voice connectors?" % ", ".join(map(str, second)))
        directory, enabled = self.get(SET + "routing_directory"), self.get(SET + "transfer_call_enabled").lower() == "true"
        old_map = self.get(SET + "transfer_call_phone_numbers")
        if directory and directory not in ("{}", "[]") and not enabled:
            self.red("H17", "there is a routing directory, and transfers are switched off: every transfer is refused")
        if directory and directory not in ("{}", "[]") and old_map not in ("", "{}", "[]"):
            self.look("H17", "the routing directory and the old transfer map are both filled; the map should be empty")
        self.look("H18", "test mode is %s. On: texts, e-mails and transfers are only simulated" % (self.get(SET + "test_mode") or "empty"))
        mails = sorted(k for k, v in self.settings.items() if re.search(r"[\w.+-]+@[\w-]+\.\w", str(v)) and not k.startswith(PRIVATE)
                       and len(str(v)) < 300)
        if mails:
            self.look("H18", "%d settings hold an e-mail address; is each the right receiver? %s" % (len(mails), ", ".join(mails[:12])))
        if self.all is not None and not any("notification_timer" in str(n) for n in self.all):
            self.red("H3", "the connector notification_timer is missing: timeouts, checks of silence and late results do not run")

    def heard(self):
        for call in self.calls:
            rows = [(m.get("datetime"), m.get("role"), str(m.get("text") or "")) for m in listed(call.get("messages")) if isinstance(m, dict)]
            name = str(call.get("id") or "a call")[:8]
            agent = [t for _, r, t in rows if r == "agent" and not INTERNAL.match(t)]
            user = [t for _, r, t in rows if r == "user"]
            if len(agent) > 2 and not user:
                self.red("H14", "call %s: %d lines of the agent and not one of the caller" % (name, len(agent)))
            for text in agent:
                if "[[" in text:
                    self.red("H6", "call %s: a bracket [[ was said" % name)
                if not re.search(r"\w", text) or re.search(r"<(no speech|!--|/?\w+ alt=)", text) or SILENCE.fullmatch(text.strip(" .")):
                    self.red("H5", "call %s: the agent said something that is not speech (\"%s\")" % (name, text[:40]))
            there = sum(1 for t in agent if STILL_THERE.search(t))
            if there > 1:
                self.look("H19", "call %s: \"are you there\" %d times" % (name, there))
            again = [t for t in dict.fromkeys(agent) if len(t) > 25 and agent.count(t) > 1]
            if again:
                self.look("H19", "call %s: the same line twice (\"%s\")" % (name, again[0][:60]))
            speech = [(when(d), r, t) for d, r, t in rows if d and (r == "user" or ENDED.match(t) or not INTERNAL.match(t))]
            waits = [((b[0] - a[0]).total_seconds() - len(b[2]) / SPOKEN, a[2]) for a, b in zip(speech, speech[1:]) if a[1] == "user" and b[1] == "agent" and not ENDED.match(b[2])]
            if waits and max(waits)[0] >= SILENT_S:
                self.look("H4", "call %s: about %.0f s without a word after \"%s\". Was that a tool?" % (name, max(waits)[0], max(waits)[1][:50]))
            closed = next((when(d) for d, _, t in rows if CLOSED.match(t)), None)
            ends = [when(d) for d, _, t in rows if ENDED.match(t) and closed and when(d) <= closed]
            ended = ends[-1] if ends else None  # a caller who rings again at once stays in the same session
            if ended and closed and (closed - ended).total_seconds() > 75:
                self.red("H11", "call %s closed %.0f s after it ended" % (name, (closed - ended).total_seconds()))
        if not self.calls:
            self.look("H19", "no conversation was given: the last calls are not checked")

    def run(self):
        for step in (self.installed, self.words, self.texts_seen, self.actions, self.timings, self.sound, self.facts, self.heard):
            step()
        order = {"RED": 0, "LOOK": 1}
        return sorted(dict.fromkeys(self.out), key=lambda f: (order[f[0]], int(re.search(r"\d+", f[1]).group(0))))


def when(text):
    return datetime.datetime.strptime(str(text).replace("Z", "")[:19], "%Y-%m-%dT%H:%M:%S")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("settings")
    parser.add_argument("--connectors")
    parser.add_argument("--calls", nargs="*", default=[])
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    settings = values(load(args.settings))
    if not settings:
        sys.exit("%s holds no settings" % args.settings)
    calls = [c for c in (load(p) for p in args.calls) if isinstance(c, dict)]
    return finish(Health(settings, load(args.connectors), calls).run(), ". No known mistake found in the files.")


if __name__ == "__main__":
    sys.exit(main())

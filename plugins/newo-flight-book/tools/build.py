#!/usr/bin/env python3
"""The one build command: where the project stands, what is missing, what comes next. No step can be skipped.

The state is worked out from files in the project folder, not from memory, so it survives a compaction and a new session.

  python3 build.py start --idn <IDN> --org <organization_id> --name "Mia" --phone "+1 ..." --channel voice --language English \\
                         --yes "<the user's words>"       once, right after the agent was created
                                      a requirement asks for reports, a summary or statistics after each call: --analysis R-12 (also later)
  python3 build.py                    the nine steps, what is missing, the next command (the same as "status")
  python3 build.py read [--before] [--from-files]    reads the account: all settings, the installed contract, the voice connectors.
                                      --before also keeps this reading as the state before the install
                                      an agent without a build.json (a health check): --idn <IDN> --dir <private folder>
  python3 build.py layer              an agent made from a sample (samples.py start): checks the contract and writes contract/install.json;
                                      any other agent: the layer from contract/plan.json and contract/blocks.json
  python3 build.py plan-setting <idn> <value>      a setting that this install changes on purpose (a file: @path)
  python3 build.py result SDU-01 --grade "Success A" --session <ID> --build <install time> [--result-channel chat|voice] [--kind smoke|full] [--run-id <run column>]   one graded case
  python3 build.py aside "<start of a RED line>" --why "<the place that disproves it>"
  python3 build.py open install|test|full --why "<reason>"  opens a closed gate for one hour, with its reason
  python3 build.py no-test-caller --why "<reason>"  record the same decision as the Implementation Log
  python3 build.py handover           six lines for the next session, in HANDOVER.md
  Another folder than the current one: --dir projects/<business name>

Files, all in the project folder (saved answers may stay as they came):
  contract/dialogs.json     get_values of Sample Dialogs!A1:J          contract/plan.json    contract_forge.py read, then you
  contract/blocks.json      blocks.py pick, filled in                  contract/layer.json   build.py layer
  connection/, mock/, code/  the account's own projects beside the template (.nsl, .zip), for H57; none: an empty code/
  platform/                 build.py read. The Newo CLI is not signed in: "read" names the requests and the file names
  sheet/text.json, sheet/look.json     the two reads of book_check.py, after the install
  runs/*.json               chat_run.py run; the grades come in with chat_run.py cells

Secrets are never kept: a value whose name says key, token, secret or password is written as ***.
Standard library only. Python 3.8 or newer.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

from book_check import CASE, content, grid
from chat_run import SECOND_CALL, newo, two_calls
from contract_forge import CHAT_VERSION, case_id, chat_only, load, parse_dialogs, plan_errors, stored, undecided, values
from contract_tab import VOICE_SETTINGS
from health_check import ABOUT, AGENT, ANALYSIS, CHAT, CHAT_READS, CLOSE_AT_HANGUP, NO_ANALYSIS, PRIVATE, SET, VOICE
from samples import INDUSTRY, account_settings
import sound

HERE = pathlib.Path(__file__).resolve().parent
STATE = "build.json"
LAYER = SET + "cv2_contract_org_layer"
HIDDEN = {"contract": PRIVATE + "cv2_contract", "texts": PRIVATE + "cv2_scenario_texts", "report": PRIVATE + "cv2_install_report",
          "translation": PRIVATE + "cv2_translation_report", "greeting": PRIVATE + "voice_greeting_phrase", **CHAT_READS}
SECRET = re.compile(r"(api_?key|token|secret|password|passwd|credential|private_key|auth)", re.I)
OWN = (SET, AGENT, "project_business_", "project_attributes_faq")  # settings that a person writes; the rest is the platform's
ASKED_CONNECTOR = (*(name.replace("MODE", mode) for name in VOICE_SETTINGS for mode in ("genai", "grok", "openai")), "followup_phrase", "followup_final_phrase",
                   "voice_filter_krisp_noise_suppression_level")
GOOD, TARGET, SMOKE = ("Success A", "Success B"), 90, 3
STEPS = ("The agent and the yes", "Dialogs", "Contract plan and blocks", "Layer, and the state before", "Installed and checked",
         "Nothing was reset", "Smoke test", "Flight Book", "Full run on one build")
# To JSON with the YAML reader that the CLI brings along: Python has none
TO_JSON = """const fs=require('fs'),y=require('module').createRequire(fs.realpathSync(process.argv[1]))('js-yaml');
const s=y.DEFAULT_SCHEMA.extend([new y.Type('!enum',{kind:'scalar',construct:d=>d})]);
process.stdout.write(JSON.stringify(process.argv.slice(2).map(f=>y.load(fs.readFileSync(f,'utf8'),{schema:s}))));"""


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def when(text):
    """A time of the platform or of this script; without a zone it is UTC."""
    try:
        time = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
    return time if time.tzinfo else time.replace(tzinfo=datetime.timezone.utc)


def same(a, b):
    """Two values that mean the same: JSON in another layout counts as equal."""
    def bare(value):
        if isinstance(value, str) and value.strip()[:1] in ("{", "["):
            try:
                value = json.loads(value)
            except ValueError:
                pass
        return json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else str("" if value is None else value).strip()
    return bare(a) == bare(b)


class Project:
    def __init__(self, folder):
        self.folder = pathlib.Path(folder)
        self.state = self.json(STATE) or {}

    def path(self, name):
        return self.folder / name

    def json(self, name):
        try:
            return json.loads(self.path(name).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return None

    def write(self, name, data):
        path = self.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(str(path), 0o600)

    def save(self):
        self.write(STATE, self.state)

    def changed(self, name):
        """When the file was written, or nothing."""
        try:
            return datetime.datetime.fromtimestamp(self.path(name).stat().st_mtime, datetime.timezone.utc)
        except OSError:
            return None

    def settings(self, name="platform/settings.json"):
        found = dict(values(load(str(self.path(name))))) if self.path(name).exists() else {}
        for key, idn in HIDDEN.items():  # saved one by one: newo_request shows them as ***
            file = "platform/%s.json" % key
            if found and name == "platform/settings.json" and str(found.get(idn, "***")).strip() in ("***", "") and self.path(file).exists():
                found[idn] = stored(load(str(self.path(file))))
        return found

    def report(self, settings):
        found = settings.get(HIDDEN["report"])
        found = json.loads(found) if isinstance(found, str) and found.strip().startswith("{") else found
        return found if isinstance(found, dict) else {}

    def tool(self, script, *arguments):
        """(exit code, its lines) of a script of this folder."""
        done = subprocess.run([sys.executable, str(HERE / script)] + [str(a) for a in arguments], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        return done.returncode, [line for line in (done.stdout + "\n" + done.stderr).split("\n") if line.strip()]

    def reds(self, lines):
        """RED lines that nobody has set aside with a proof."""
        aside = [a["line"] for a in self.state.get("aside", [])]
        return [line for line in lines if line.startswith("RED") and not any(line[4:].strip().startswith(a) for a in aside)]


    def sampled(self):
        """Was this agent made from a sample of the library (samples.py start)?"""
        return self.path("contract/base.json").exists()

    def only_voice(self):
        """Why this agent has no text run; the card of its sample says it ("no_text_run"). Empty: it has one."""
        return (self.json("contract/base.json") or {}).get("no_text_run", "") if self.sampled() else ""

    def code(self):
        """The account's own projects beside the template: a connection, a mock, code written for this agent. An empty code/ says: none.
        A folder without .nsl goes along too: the check then says "not checked", never "none"."""
        found = [str(self.path(name)) for name in ("connection", "mock", "code") if any(f.is_file() for f in self.path(name).rglob("*"))]
        return found or (["none"] if self.path("code").is_dir() else [])

    def after_the_call(self):
        """A build that began with this rule: no analysis after a call, until a requirement asks for it."""
        asked = self.state.get("analysis")
        return {} if not asked else NO_ANALYSIS if asked == "off" else {ANALYSIS: "True", CLOSE_AT_HANGUP: "False"}

    def wanted(self):
        """The settings that this install has to leave behind: the analysis after a call, those of the sample, and those planned by hand."""
        return {**self.after_the_call(), **(account_settings(self.path("contract")) if self.sampled() else {}), **self.state.get("planned", {})}


# ---------------------------------------------------------------- the nine steps: each gives what is missing

def step_agent(p):
    lacks = [k for k in ("idn", "org", "name", "channel", "language") if not p.state.get(k)]
    if lacks:
        return ["not known: %s" % ", ".join(lacks)], "build.py start ..."
    return [] if p.state.get("yes") else ["the user's one yes to build, test and fix until %d%%" % TARGET], "build.py start --yes \"<their words>\""


def step_dialogs(p):
    if not p.path("contract/dialogs.json").exists():
        return ["contract/dialogs.json: the approved dialogs of the sheet"], "get_values Sample Dialogs!A1:J -> contract/dialogs.json"
    missing = []
    for dialog in parse_dialogs(load(str(p.path("contract/dialogs.json")))):
        spoken = [r for r in dialog["rows"] if r["who"] in ("agent", "user", "caller") and r["text"].strip()]
        if not spoken:
            missing.append("%s has no lines" % dialog["id"])
        elif [r for r in spoken if re.search(r"<[^<>\n]{2,80}>", r["text"])]:
            missing.append("%s still has a <...>" % dialog["id"])
        elif p.state.get("language") != "English" and not any(re.search(r"\([^()]{2,}\)", r["text"]) for r in spoken):
            missing.append("%s has no translation" % dialog["id"])
    return missing, "complete these dialogs (nfb-sample-dialogs) and save the tab again"


def step_base(p):
    """The contract comes from a sample: every difference has its dialog, every fact its source."""
    code, lines = p.tool("samples.py", "check", "--dir", p.folder)
    missing = p.reds(lines) if any(re.match(r"\d+ RED", line) for line in lines) else lines[-2:] or ["samples.py check gave no result"]
    return missing, "change contract/layer.json (settings.json, routing_directory.json) to the approved dialogs, each change with its line in contract/base.json (nfb-contract-forge)"


def step_plan(p):
    if p.sampled():
        return step_base(p)
    if not p.path("contract/plan.json").exists():
        return ["contract/base.json (an industry with samples) or contract/plan.json"], "samples.py pick contract/requirements.json; without a sample: contract_forge.py read contract/dialogs.json --contract platform/contract.json -o contract/plan.json"
    plan = p.json("contract/plan.json") or {}
    missing = ["plan: " + e for e in plan_errors(plan)] or ["plan, still open: " + e for e in undecided(plan)][:8]
    known = {d["id"] for d in parse_dialogs(load(str(p.path("contract/dialogs.json"))))}
    new = known - set(plan.get("dialogs", []))
    missing += ["the plan does not know %s: run read again" % ", ".join(sorted(new))] if new else []
    if not p.path("contract/blocks.json").exists():
        missing.append("contract/blocks.json: which ready blocks this agent uses")
    else:
        from blocks import undecided as open_facts
        missing += ["block " + e for e in open_facts(p.json("contract/blocks.json"))]
    return missing, "blocks.py list, blocks.py pick <names> -o contract/blocks.json; fill the plan (nfb-contract-forge)"


def pending(p, settings):
    """A layer, or the whole contract that a sample brings, that was built and is not the installed one."""
    layer, whole = p.json("contract/layer.json"), p.json("contract/industry.json") if p.sampled() else None
    return layer is not None and not (same(layer, settings.get(LAYER)) and (whole is None or same(whole, settings.get(INDUSTRY))))


def step_layer(p):
    built = p.changed("contract/layer.json")
    if not built:
        return ["contract/layer.json"], "build.py layer"
    sources = ("contract/dialogs.json", "contract/settings.json", "contract/routing_directory.json", "contract/industry.json") if p.sampled() else ("contract/plan.json", "contract/blocks.json", "contract/dialogs.json")
    newer = [n for n in sources if p.changed(n) and p.changed(n) > built]
    if newer:
        return ["%s changed after the layer was built" % ", ".join(newer)], "build.py layer"
    settings, before = p.settings(), p.settings("platform/settings.before.json")
    if not before:
        return ["the state before the install: without it nobody sees what the install resets"], "build.py read --before"
    if pending(p, settings) and p.report(before).get("ran") != p.report(settings).get("ran"):
        return ["the state before is older than the last install"], "build.py read --before"
    return [], ""


def step_installed(p):
    settings, before = p.settings(), p.settings("platform/settings.before.json")
    write = "write contract/install.json with update_attributes" if p.sampled() else "write contract/layer.json into %s" % LAYER
    install = "no call or chat is open: %s and run reinstall_agent (new hours or greeting: the account setup instead), then build.py read" % write
    if pending(p, settings):
        return ["contract/layer.json is not the installed layer yet"], install
    report = p.report(settings)
    if report.get("installed") is not True or when(report.get("ran")) <= when(p.report(before).get("ran")):
        return ["no install since the state before (last one: %s)" % (report.get("ran") or "unknown")], install
    p.write("platform/contract.json", settings.get(HIDDEN["contract"]))
    p.write("platform/texts.json", settings.get(HIDDEN["texts"]))
    p.write("platform/report.json", settings.get(HIDDEN["report"]))
    files = {n: p.path("platform/%s.json" % n) for n in ("contract", "texts", "report", "settings")}
    connectors = ["--connectors", p.path("platform/connectors.json")] if p.path("platform/connectors.json").exists() and p.state.get("channel") != "chat" else []
    built = (("samples.py", ("check", "--dir", p.folder)),) if p.sampled() else (
        ("contract_forge.py", ("check", p.path("contract/plan.json"), "--dialogs", p.path("contract/dialogs.json"),
                               "--layer", p.path("contract/layer.json"), *[x for n, f in files.items() for x in ("--" + n, f)])),
        ("blocks.py", ("check", p.path("contract/blocks.json"), "--contract", files["contract"], "--settings", files["settings"])),
    )
    checks = (
        *built,
        ("health_check.py", (files["settings"], *connectors, "--agent", p.state.get("idn") or "",
                             *(("--chat", "no" if p.state["channel"] == "voice" else "yes") if p.state.get("channel") else ()), *(("--book", p.state["book"]) if p.state.get("book") else ()),
                             *(("--code", *p.code()) if p.code() else ()),
                             *(("--new-agent",) if p.state.get("analysis") else ()),
                             *(("--analysis", p.state["analysis"]) if p.state.get("analysis", "off") != "off" else ()))),
    )
    found = []
    for script, args in checks:
        code, lines = p.tool(script, *args)
        summary = next((match for line in lines for match in [re.match(r"(\d+) RED, \d+ LOOK", line)] if match), None)
        reds = sum(line.startswith("RED ") for line in lines)
        if not summary or int(summary[1]) != reds or code != int(bool(reds)):
            found.append("%s did not complete: %s" % (script, " / ".join(lines[-2:]) or "no result"))
        else:
            found.extend(p.reds(lines))
    return found, "repair each line (nfb-contract-forge, nfb-health-check), or disprove it: build.py aside; then build.py read"


def resets(p):
    """[(setting, before, now)] that nobody planned."""
    settings, before, planned = p.settings(), p.settings("platform/settings.before.json"), p.wanted()
    out = []
    for idn in sorted(set(before) | set(planned)):
        if not idn.startswith(OWN) or idn == LAYER or "***" in (str(before.get(idn)), str(settings.get(idn))):
            continue
        want = planned.get(idn, before.get(idn))
        if not same(want, settings.get(idn)):
            out.append((idn, want, settings.get(idn)))
    return out


def step_reset(p):
    found = resets(p)
    if found:
        p.write("platform/restore.json", {"updates": [{"idn": idn, "value": "" if want is None else str(want)} for idn, want, _ in found]})
    return ["%s: should be %s, is %s" % (idn, short(want), short(value)) for idn, want, value in found], (
        "update_attributes with platform/restore.json (changed on purpose: build.py plan-setting), then build.py read")


def short(value):
    text = "empty" if value is None or not str(value).strip() else str(value).replace("\n", " ")
    return text if len(text) < 50 else "%s... (%d characters)" % (text[:40], len(text))


def step_book(p):
    ran = when(p.report(p.settings()).get("ran"))
    old = [n for n in ("sheet/text.json", "sheet/look.json") if not p.changed(n) or p.changed(n) < ran]
    if old:
        return ["%s: the Flight Book, read after the install" % ", ".join(old)], (
            "fill Contract Design (contract_tab.py, sheet_sync.py whole), then the two reads of book_check.py into sheet/")
    code, lines = p.tool("book_check.py", "check", p.path("sheet/text.json"), p.path("sheet/look.json"), "--report", p.path("platform/report.json"))
    return [] if code == 0 else [line for line in lines if line.startswith("FIX")] or lines[-3:], "repair the tabs, read them again"


def results(p, every_build=False):
    """The newest graded result of each case and channel: of the installed build, or of all builds."""
    ran, out = when(None if every_build else p.report(p.settings()).get("ran")), []
    for path in sorted(p.path("runs").glob("*.json")):
        run = load(str(path))
        out += [{"case": r["id"], "grade": r.get("grade"), "session": r.get("session"), "channel": run.get("channel", "chat"),
                 "kind": run.get("kind"), "customer": run.get("customer"), "build": run.get("build"), "at": run["started"],
                 "run_id": run.get("run_id") or run["started"], "reason": r.get("reason", "")}
                for r in run.get("results", [])]
    out += p.state.get("results", [])
    newest = {}
    for row in sorted(out, key=lambda r: when(r["at"])):
        if row.get("customer") != p.state.get("idn") or not row.get("customer") or not row.get("grade"):
            continue
        if every_build or (row.get("build") and when(row.get("build")) == ran and when(row["at"]) >= ran):
            name = case_id(row["case"])
            newest[name, row["channel"], row.get("kind"), row.get("run_id")] = {**row, "case": name}
    return list(newest.values())


def no_caller(p):
    """Why the automatic test caller cannot run, as recorded; projects from before 3.29 have the older name."""
    return p.state.get("no_test_caller") or p.state.get("no_assessor")


def versions_on(p):
    """The sandbox reads the words of a chat: the text run plays the (T) cases alone."""
    return p.state.get("channel") != "chat" and str(p.settings().get(CHAT_VERSION)).strip().lower() == "true"


NO_T = "the chat version is on and the book has no (T) dialog. No chat for customers: switch %s off, install, read the account again. A chat: write its (T) dialogs" % CHAT_VERSION


def step_smoke(p):
    """After the first install a few conversations and a call; after a fix only what was broken."""
    rows, here = {}, {}
    for row in sorted(results(p, True), key=lambda r: when(r["at"])):
        rows[row["case"], row["channel"]] = row
    for row in sorted(results(p), key=lambda r: when(r["at"])):
        here[row["case"], row["channel"]] = row
    bad = ["%s (%s): Fail, and not played again since" % key for key, row in rows.items() if row["grade"] == "Fail"]
    chat = [r for r in rows.values() if r["channel"] == "chat" and r["grade"] in GOOD + ("Fail",)]
    install = p.report(p.settings()).get("ran", "")
    chat_flag = " --chat-agent" if p.state.get("channel") == "chat" else ""
    run = ('chat_run.py run cases.json --customer %s --build "%s"%s --smoke 4 -o runs/smoke.json, or record the manual chats with '
           'build.py result --result-channel chat --kind smoke' % (p.state.get("idn"), install, chat_flag))
    cases = [dialog for dialog in parse_dialogs(load(str(p.path("contract/dialogs.json")))) if not two_calls(dialog)]
    if versions_on(p):
        cases = [case for case in cases if chat_only(case["id"])]
        chat = [r for r in chat if chat_only(r["case"])]
        if not cases:
            return bad + [NO_T], "nfb-build, references/settings.md"
    if p.only_voice():
        calls = [r for r in rows.values() if r["channel"] == "voice" and r["grade"] in GOOD + ("Fail",)]
        if not calls or not any(r["grade"] in GOOD + ("Fail",) for (_, line), r in here.items() if line == "voice"):
            return bad + ["no graded call on this build; there is no text run: %s" % p.only_voice()], (
                'start_assessor_run with one or two cases (or the user calls), then build.py result <case> --grade ... --session ... --build "%s" '
                '--result-channel voice --kind smoke' % install)
        return bad, "nfb-debug for the Fail, fix it, install, then call again"
    if len(chat) < min(SMOKE, len(cases)) or not any(r["grade"] in GOOD + ("Fail",) for r in here.values()):
        return bad + ["%d graded text conversations; %d results on this build" % (len(chat), len(here))], run
    if p.state.get("channel") != "chat" and not no_caller(p) and not any(
            r["channel"] == "voice" and r["grade"] in GOOD + ("Fail",) for r in rows.values()):
        return bad + ["no call yet: transfer, text message, the read-back of a number and a second language show only by voice"], (
            'start_assessor_run (Knowledge Studio plays the caller), then build.py result <case> --grade ... --session ... --build "%s" --kind smoke '
            '(it cannot run: build.py no-test-caller --why "...")' % install)
    return bad, "nfb-debug for the Fail, fix it, install, then retest the affected cases"


def step_full(p):
    dialogs = parse_dialogs(load(str(p.path("contract/dialogs.json"))))
    known = {d["id"] for d in dialogs}
    twice = {d["id"] for d in dialogs if two_calls(d)}  # one chat cannot show them: chat_run.py leaves them out
    if p.path("sheet/text.json").is_file():
        sheet = next((s for s in content(str(p.path("sheet/text.json"))) if s["properties"]["title"] == "Test Cases"), None)
        if sheet:
            cells = {}
            grid(sheet, cells)
            known = {case_id(match[0]) for (row, col), (text, _) in cells.items()
                     if row >= 9 and col == 1 for match in [CASE.match(text)] if match}
            twice |= {case_id(match[0]) for (row, col), (text, _) in cells.items() if row >= 9 and SECOND_CALL.search(text or "")
                      for match in [CASE.match((cells.get((row, 1)) or ("", ""))[0] or "")] if match}
    if not known:
        return ["the Flight Book has no approved test case IDs"], "save the current Test Cases tab again"
    install = p.report(p.settings()).get("ran", "")
    missing, rates, text_ready = [], [], False
    full = [row for row in sorted(results(p), key=lambda r: when(r["at"])) if row.get("kind") == "full" and row.get("run_id")]
    latest = {row["channel"]: row["run_id"] for row in full}
    rows = {(r["channel"], r["case"]): r for r in full if r["run_id"] == latest[r["channel"]]}
    for channel in ("voice",) if p.only_voice() else ("chat", "voice") if p.state.get("channel") != "chat" else ("chat",):
        required = {case for case in known if not case.endswith(("(p)", "(w)") if channel == "chat" else ("(T)",))}
        if channel == "chat" and versions_on(p):  # the sandbox reads the words of a chat
            required = {case for case in required if chat_only(case)}
            if not required:
                missing.append(NO_T)
                continue
        if channel == "chat" and p.state.get("channel") != "chat":  # the call shows it
            required -= twice
        done = {case: row["grade"] for (line, case), row in rows.items() if line == channel and case in required and row["grade"] in GOOD + ("Fail",)}
        needs_voice = {case for (line, case), row in rows.items() if line == channel == "chat" and p.state.get("channel") != "chat"
                       and row["grade"] == "BLOCKED" and row.get("reason", "").lower().startswith("needs voice") and not chat_only(case)}
        ungraded = required - done.keys() - needs_voice
        if ungraded:
            missing.append("%s cases without a full-run grade on this build: %s" % (channel, ", ".join(sorted(ungraded))))
        elif not done:
            missing.append("%s has no graded result on this build" % channel)
        by_hand = sorted(ungraded & twice)
        if done:
            good = sum(grade in GOOD for grade in done.values())
            if channel == "chat":
                text_ready = not ungraded and (len(done) - good) * 100 < 15 * len(done)
            rates.append("%s: %d%% (%d of %d)" % (channel, 100 * good // len(done), good, len(done)))
            if good * 100 < TARGET * len(done):
                missing.append("%s is below the build target of %d%%" % (rates[-1], TARGET))
    p.rate = ", ".join(rates)
    if p.only_voice():
        return missing, "the voice run (nfb-test), declared full when recording its grades with build.py result; there is no text run"
    if p.state.get("channel") == "chat":
        if by_hand and by_hand == sorted(ungraded):
            return missing, ('play both chats of %s by hand (nfb-test, references/run.md, 8.2), then build.py result <case> --result-channel chat --kind full '
                             '--build "%s" --run-id "%s" --session ... --grade ...' % (", ".join(by_hand), install, latest.get("chat", "<run column>")))
        return missing, 'chat_run.py run cases.json --customer %s --build "%s" --chat-agent -o runs/full.json' % (p.state.get("idn"), install)
    if no_caller(p) and text_ready and not any(line == "voice" for line, _ in rows):
        return missing, "invite the user's own calls under nfb-test §8.3 and record the voice results with build.py result"
    return missing, ('chat_run.py run cases.json --customer %s --build "%s" -o runs/full.json; then the voice run, '
                     "declared full when recording its grades" % (p.state.get("idn"), install))


CHECKS = (step_agent, step_dialogs, step_plan, step_layer, step_installed, step_reset, step_smoke, step_book, step_full)


def look(p):
    """(number of the open step from 1, what is missing, the next command); 10 when all is done."""
    p.rate = ""
    for number, check in enumerate(CHECKS, 1):
        try:
            missing, then = check(p)
        except SystemExit as error:  # a file that cannot be read says so itself
            missing, then = [str(error)], "save this file again"
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
            missing, then = ["%s could not validate the project files (%s)" % (STEPS[number - 1], type(error).__name__)], "read the current inputs again"
        if missing:
            return number, missing, then
    return len(CHECKS) + 1, [], "hand over (nfb-launch), or the next phase"


def gate(p, what, number):
    """Why an install or a test is closed; empty when it is open."""
    hour_ago = now() - datetime.timedelta(hours=1)
    if any(o["what"] == what and when(o.get("at")) > hour_ago for o in p.state.get("opened", [])):
        return ""
    needs = {"install": 5, "test": 7, "full": 9}[what]
    return "" if number >= needs else "%s is closed" % {"install": "The install", "test": "Testing", "full": "The full run"}[what]


def status(p):
    if not p.state:
        print("No %s in %s. A new agent: build.py start ... An agent without it is worked on by the stage skills alone." % (STATE, p.folder))
        return 1
    number, missing, then = look(p)
    print("%s · %s · %s" % (p.state.get("name"), p.state.get("idn"), p.state.get("phone") or "no phone"))
    print("\n".join("%d %-4s %s" % (i, "ok" if i < number else "NOW" if i == number else "", title) for i, title in enumerate(STEPS, 1)))
    if number > len(STEPS):
        print("All nine steps are done. %s" % p.rate)
        return 0
    print("\nStep %d of %d: %s. Not ready:" % (number, len(STEPS), STEPS[number - 1]))
    print("\n".join("  - " + m for m in missing[:12]) + ("\n  - and %d more" % (len(missing) - 12) if len(missing) > 12 else ""))
    print("Next: %s" % then)
    closed = [g for g in (gate(p, "install", number), gate(p, "test", number), gate(p, "full", number)) if g]
    print("; ".join(closed) + "." if closed else "Everything is open.")
    return 1


# ---------------------------------------------------------------- the commands

def read_account(p, before, from_files=False):
    idn, cli = p.state.get("idn"), shutil.which("newo")
    if from_files:
        settings = p.settings()
        if not settings or str(settings.get(HIDDEN["report"], "***")).strip() == "***":
            sys.exit("Read the current settings and the unmasked install report into platform/ first.")
        return save_account(p, settings, before)
    if not cli or not newo(["auth", "status", "--json"]).get("signed_in"):
        print("""The Newo CLI is not signed in. Save these answers as they come, then run build.py again:
  platform/settings.json   newo_request GET /api/v1/bff/customer/attributes, query {"include_hidden": true},
                           max_chars 200000 (organization_id %s).
                           If paged, save the combined attributes as {"attributes": [...]}.
  platform/contract.json, texts.json, report.json   get_agent_contract of Knowledge Studio, max_chars 200000,
                           part contract, scenario_texts and install_report
  platform/greeting.json, translation.json   the same tool, part greeting and translation_report. "not_found" is an answer
                           too: save it, the agent has none
  platform/contract_chat.json, texts_chat.json, report_chat.json   an agent with a web chat: part contract_chat, scenario_texts_chat
                           and install_report_chat
  platform/connectors.json   only the settings that health_check.py names, never a whole connector
  then run build.py read --from-files (add --before to keep a snapshot for the next install)""" % p.state.get("org"))
        return 1
    with tempfile.TemporaryDirectory() as folder:  # the pulled files hold secrets: they go away with it
        for what in (["pull", "--only", "attributes"], ["pull-integrations"]):
            subprocess.run([cli] + what + ["--customer", idn], cwd=folder, capture_output=True, timeout=300)
        root = pathlib.Path(folder) / "newo_customers" / idn
        files = [root / "attributes.yaml"] + sorted(root.glob("integrations/*/connectors/*/*.yaml"))
        done = subprocess.run(["node", "-e", TO_JSON, cli] + [str(f) for f in files], capture_output=True, text=True, encoding="utf-8")
        if done.returncode:
            sys.exit("The account %s was not read: %s" % (idn, (done.stderr.strip().split("\n") or ["no answer"])[-1][:200]))
        data = json.loads(done.stdout)
    settings = {a["idn"]: "***" if SECRET.search(a["idn"]) and a.get("value") else a.get("value") for a in data[0]["attributes"]}
    voice = {c["connector_idn"]: {s["idn"]: s.get("value") for s in c.get("settings") or []
                                  if s["idn"] in ASKED_CONNECTOR or re.fullmatch(r"\w+_v2v_voice", s["idn"])}
             for c in data[1:] if c.get("connector_idn") in VOICE}
    chat = {c["connector_idn"]: {s["idn"]: s.get("value") for s in c.get("settings") or [] if s["idn"] in CHAT}
            for c in data[1:] if c.get("integration_idn") == "newo_chat" and c.get("connector_idn")}
    p.write("platform/connectors.json", {"voice": voice, "chat": chat, "all": ["%s/%s" % (c.get("integration_idn"), c.get("connector_idn")) for c in data[1:]]})
    return save_account(p, settings, before)


def save_account(p, settings, before):
    settings = {idn: "***" if SECRET.search(idn) and value else value for idn, value in settings.items()}
    p.write("platform/settings.json", settings)
    p.write("platform/contract.json", settings.get(HIDDEN["contract"]))
    layer = settings.get(LAYER) or {}
    if isinstance(layer, str) and layer.lstrip().startswith("{"):
        layer = json.loads(layer)
    if not isinstance(layer, dict):
        sys.exit("Read the unmasked account layer before building its replacement.")
    p.write("platform/live_layer.json", layer)
    if before:
        p.write("platform/settings.before.json", settings)
        p.state["planned"] = {}
        p.save()
    print("%d settings and %d voice connectors of %s read%s; last install %s" % (
        len(settings), len((p.json("platform/connectors.json") or {}).get("voice", {})), p.state.get("idn"), ", kept as the state before" if before else "", p.report(settings).get("ran") or "unknown"))
    return 0


def make_install(p):
    """From a sample: the layer is edited by hand, so this only checks it and writes what goes into the account."""
    code, lines = p.tool("samples.py", "check", "--dir", p.folder)
    print("\n".join(lines))
    if code and (p.reds(lines) or not any(re.match(r"\d+ RED", line) for line in lines)):
        return 1
    layer, live = p.json("contract/layer.json"), p.json("platform/live_layer.json") or {}
    lost = sorted(k for k in live if not k.startswith("_") and k not in layer)
    if lost:
        print("LOOK the account has a layer already; these parts of it go away with the install: %s" % ", ".join(lost))
    settings = {**p.after_the_call(), **account_settings(p.path("contract")), LAYER: json.dumps(layer, ensure_ascii=False)}
    p.write("contract/layer.json", layer)
    there = p.settings()
    new = sorted(k for k in settings if there and k not in there)
    p.write("contract/install.json", {"updates": [{"idn": k, "value": v} for k, v in settings.items() if k not in new]})
    print("Written: contract/install.json, %d settings with the layer, for one update_attributes" % (len(settings) - len(new)))
    if new:  # update_attributes writes nothing at all when it does not know one of the names
        p.write("contract/create.json", [{"idn": k, "value": settings[k]} for k in new])
        print("LOOK %d settings are not in the account yet; create each once with POST /api/v1/customer/attributes (contract/create.json): %s" % (len(new), ", ".join(new)))
    elif not there:
        print("LOOK platform/settings.json is missing: build.py read first, so that the settings the account does not have yet are known")
    print("The sound behind the voice: contract/voice.json into both voice connectors, update_connector_settings")
    return 0


def make_layer(p):
    if p.sampled():
        return make_install(p)
    contract, live, out = p.path("platform/contract.json"), p.path("platform/live_layer.json"), p.path("contract/layer.json")
    if not contract.exists():
        sys.exit("platform/contract.json is missing: build.py read")
    with tempfile.TemporaryDirectory() as folder:
        candidate = pathlib.Path(folder) / out.name
        code, lines = p.tool("contract_forge.py", "layer", p.path("contract/plan.json"), "--contract", contract,
                             *(["--layer", live] if live.exists() else []), "-o", candidate)
        print("\n".join(lines))
        if code or not candidate.is_file():
            return 1
        code, lines = p.tool("blocks.py", "layer", p.path("contract/blocks.json"), "--contract", contract, "--layer", candidate, "-o", candidate)
        print("\n".join(lines))
        if code:
            return code
        p.write("contract/layer.json", load(str(candidate)))
    here = p.settings()
    fits = sound.fitting(*(here.get(k) for k in ABOUT[:3])) or sound.fitting(here.get(ABOUT[3]))
    p.write("contract/voice.json", {sound.ON: "True", sound.TRACK: (fits or ["call_center"])[0], sound.VOLUME: "low"})
    print("%sThe sound behind the voice: contract/voice.json into both voice connectors, update_connector_settings" % (
        "" if fits else "LOOK the settings do not say what the business is, so this is the sound of an office: python3 sound.py \"<industry>\". "))
    return 0


def handover(p):
    number, missing, then = look(p)
    rows = [r for r in results(p) if r["grade"]]
    bad = [r["case"] for r in rows if r["grade"] == "Fail"]
    lines = ["Agent: %s · %s · %s · test agent, %s, %s" % tuple(p.state.get(k) or "-" for k in ("name", "idn", "phone", "channel", "language")),
             "Ready: %s" % ("; ".join(STEPS[:number - 1]) or "nothing yet"),
             "Installed: %s" % (p.report(p.settings()).get("ran") or "nothing"),
             "Broken: %s" % (", ".join(bad) or "no Fail on this build"),
             "Next: step %s. %s" % (min(number, len(STEPS)), then),
             "The user's yes: %s" % ((p.state.get("yes") or {}).get("words") or "not given yet")]
    p.path("HANDOVER.md").write_text("\n".join("%d. %s" % row for row in enumerate(lines, 1)) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nWritten: HANDOVER.md. A new session in this folder starts with: Continue %s" % (p.state.get("name") or "the agent"))
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="status", choices=(
        "start", "status", "read", "layer", "plan-setting", "result", "aside", "open", "handover", "no-test-caller"))
    parser.add_argument("words", nargs="*")
    parser.add_argument("--dir", default=".")
    parser.add_argument("--before", action="store_true")
    parser.add_argument("--from-files", action="store_true")
    parser.add_argument("--build", help="ran timestamp of the install tested")
    parser.add_argument("--result-channel", choices=("chat", "voice"), default="voice")
    parser.add_argument("--run-id", help="one shared run column ID for manually recorded full-run results")
    for name in ("idn", "org", "name", "phone", "language", "yes", "why", "session", "book", "analysis"):
        parser.add_argument("--" + name)
    parser.add_argument("--channel", choices=("voice", "chat", "both"))
    parser.add_argument("--grade", choices=GOOD + ("Fail", "NOT RUN", "BLOCKED", "RETEST"))
    parser.add_argument("--kind", choices=("smoke", "full"), default="full")
    args = parser.parse_args()
    p = Project(args.dir)
    if args.command == "start":
        if not p.state:
            p.state["analysis"] = "off"  # only a new build: an agent that exists keeps what it has
        for key in ("idn", "org", "name", "phone", "language", "channel", "book", "analysis"):
            if getattr(args, key):
                p.state[key] = getattr(args, key)
        if args.yes:
            p.state["yes"] = {"words": args.yes, "at": now().isoformat(timespec="seconds")}
        p.save()
        return status(p) and 0
    if args.command == "status":
        return status(p)
    if args.command == "read" and args.idn and not p.state:  # a health check: read this agent, start no build
        p.state = {"idn": args.idn, "org": args.org}
        return read_account(p, False, args.from_files)
    if args.command == "read" and args.idn and args.idn != p.state.get("idn"):
        sys.exit("This folder belongs to %s. Read %s into a folder of its own: --dir" % (p.state.get("idn"), args.idn))
    if not p.state:
        sys.exit("No %s here: build.py start ..." % STATE)
    if args.command == "read":
        return read_account(p, args.before, args.from_files) or (status(p) and 0)
    if args.command == "layer":
        return make_layer(p) or (status(p) and 0)
    if args.command == "handover":
        return handover(p)
    if args.command == "plan-setting":
        if len(args.words) != 2:
            parser.error("plan-setting <idn> <value or @file>")
        idn, value = args.words
        p.state.setdefault("planned", {})[idn] = pathlib.Path(value[1:]).read_text(encoding="utf-8") if value.startswith("@") else value
    elif args.command == "result":
        if len(args.words) != 1 or not args.grade or not args.session or not args.build:
            parser.error("result <case> --grade ... --session <session ID> --build <install time>")
        if args.kind == "full" and not (args.run_id or "").strip():
            parser.error("a full-run grade needs --run-id <run column>")
        installed = p.report(p.settings()).get("ran")
        if not installed or when(args.build) != when(installed):
            parser.error("--build must match the ran timestamp of the current install report")
        p.state.setdefault("results", []).append({"case": case_id(args.words[0]), "grade": args.grade, "session": args.session,
                                                  "channel": args.result_channel, "customer": p.state["idn"], "build": installed,
                                                  "kind": args.kind, "run_id": args.run_id, "reason": args.why or "", "at": now().isoformat(timespec="seconds")})
    elif args.command == "no-test-caller":
        if not args.why or not args.why.strip():
            parser.error("no-test-caller --why <reason>")
        p.state["no_test_caller"] = args.why.strip()
    else:
        if len(args.words) != 1 or not args.why:
            parser.error("%s <what> --why \"<reason>\"" % args.command)
        if args.command == "aside":
            p.state.setdefault("aside", []).append({"line": args.words[0], "why": args.why})
        elif args.words[0] in ("install", "test", "full"):
            p.state.setdefault("opened", []).append({"what": args.words[0], "why": args.why, "at": now().isoformat(timespec="seconds")})
        else:
            parser.error("open install, test or full")
        print("Write it into the Implementation Log too: %s, %s" % (args.words[0], args.why))
    p.save()
    return status(p) and 0


if __name__ == "__main__":
    sys.exit(main())

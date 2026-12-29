#!/usr/bin/env python3
"""The one build command: where the project stands, what is missing, what comes next. No step can be skipped.

The state is worked out from files in the project folder, not from memory, so it survives a compaction and a new session.

  python3 build.py start --idn <IDN> --org <organization_id> --name "Mia" --phone "+1 ..." --channel voice --language English \\
                         --yes "<the user's words>"       once, right after the agent was created
  python3 build.py                    the nine steps, what is missing, the next command (the same as "status")
  python3 build.py read [--before]    reads the account: all settings, the installed contract, the voice connectors.
                                      --before also keeps this reading as the state before the install
  python3 build.py layer              the layer from contract/plan.json and contract/blocks.json
  python3 build.py plan-setting <idn> <value>      a setting that this install changes on purpose (a file: @path)
  python3 build.py result SDU-01 --grade "Success A" --session <ID> [--kind smoke|full]     a graded phone or web call
  python3 build.py aside "<start of a RED line>" --why "<the place that disproves it>"
  python3 build.py open install|test|full --why "<reason>"  opens a closed gate for one hour, with its reason
  python3 build.py handover           six lines for the next session, in HANDOVER.md
  Another folder than the current one: --dir projects/<business name>

Files, all in the project folder (saved answers may stay as they came):
  contract/dialogs.json     get_values of Sample Dialogs!A1:J          contract/plan.json    contract_forge.py read, then you
  contract/blocks.json      blocks.py pick, filled in                  contract/layer.json   build.py layer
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

from chat_run import newo
from contract_forge import load, parse_dialogs, plan_errors, undecided
from health_check import AGENT, PRIVATE, SET, VOICE, values

HERE = pathlib.Path(__file__).resolve().parent
STATE = "build.json"
LAYER = SET + "cv2_contract_org_layer"
HIDDEN = {"contract": PRIVATE + "cv2_contract", "texts": PRIVATE + "cv2_scenario_texts", "report": PRIVATE + "cv2_install_report",
          "translation": PRIVATE + "cv2_translation_report", "greeting": PRIVATE + "voice_greeting_phrase"}
SECRET = re.compile(r"(api_?key|token|secret|password|passwd|credential|private_key|auth)", re.I)
OWN = (SET, AGENT, "project_business_", "project_attributes_faq")  # settings that a person writes; the rest is the platform's
ASKED_CONNECTOR = ("v2v_mode", "genai_v2v_model", "genai_v2v_input_transcription_language_codes", "genai_v2v_speech_language_code",
                   "v2v_mode_user_stt", "followup_enabled", "followup_phrase", "followup_final_phrase", "background_sound_enabled",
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
        for key, idn in HIDDEN.items():  # read one by one with the Newo MCP, when Knowledge Studio hides them
            file = "platform/%s.json" % key
            if found and name == "platform/settings.json" and str(found.get(idn, "***")).strip() in ("***", "") and self.path(file).exists():
                found[idn] = load(str(self.path(file)))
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


def step_plan(p):
    if not p.path("contract/plan.json").exists():
        return ["contract/plan.json"], "contract_forge.py read contract/dialogs.json --contract platform/contract.json -o contract/plan.json"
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
    """A layer that was built and is not the installed one."""
    layer = p.json("contract/layer.json")
    return layer is not None and not same(layer, settings.get(LAYER))


def step_layer(p):
    built = p.changed("contract/layer.json")
    if not built:
        return ["contract/layer.json"], "build.py layer"
    newer = [n for n in ("contract/plan.json", "contract/blocks.json", "contract/dialogs.json") if p.changed(n) and p.changed(n) > built]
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
    install = ("no call or chat is open: write contract/layer.json into %s and run reinstall_agent (new hours or greeting: the account setup "
               "instead), then build.py read" % LAYER)
    if pending(p, settings):
        return ["contract/layer.json is not the installed layer yet"], install
    report = p.report(settings)
    if report.get("installed") is not True or when(report.get("ran")) <= when(p.report(before).get("ran")):
        return ["no install since the state before (last one: %s)" % (report.get("ran") or "unknown")], install
    p.write("platform/contract.json", settings.get(HIDDEN["contract"]))
    p.write("platform/texts.json", settings.get(HIDDEN["texts"]))
    p.write("platform/report.json", settings.get(HIDDEN["report"]))
    files = {n: p.path("platform/%s.json" % n) for n in ("contract", "texts", "report", "settings")}
    _, lines = p.tool("contract_forge.py", "check", p.path("contract/plan.json"), "--dialogs", p.path("contract/dialogs.json"), "--layer",
                      p.path("contract/layer.json"), *[x for n, f in files.items() for x in ("--" + n, f)])
    found = p.reds(lines) or ([] if any(re.match(r"\d+ RED", line) for line in lines) else ["the contract check did not run: " + line for line in lines[-2:]])
    _, lines = p.tool("blocks.py", "check", p.path("contract/blocks.json"), "--contract", files["contract"], "--settings", files["settings"])
    found += p.reds(lines)
    connectors = ["--connectors", p.path("platform/connectors.json")] if p.path("platform/connectors.json").exists() and p.state.get("channel") != "chat" else []
    _, lines = p.tool("health_check.py", files["settings"], *connectors)
    found += p.reds(lines)
    return found, "repair each line (nfb-contract-forge, nfb-health-check), or disprove it: build.py aside; then build.py read"


def resets(p):
    """[(setting, before, now)] that nobody planned."""
    settings, before, planned = p.settings(), p.settings("platform/settings.before.json"), p.state.get("planned", {})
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
            "fill Contract Design (contract_tab.py), then the two reads of book_check.py into sheet/")
    code, lines = p.tool("book_check.py", "check", p.path("sheet/text.json"), p.path("sheet/look.json"), "--report", p.path("platform/report.json"))
    return [] if code == 0 else [line for line in lines if line.startswith("FIX")] or lines[-3:], "repair the tabs, read them again"


def results(p, every_build=False):
    """The newest graded result of each case and channel: of the installed build, or of all builds."""
    ran, out = when(None if every_build else p.report(p.settings()).get("ran")), []
    for path in sorted((p.folder / "runs").glob("*.json")) if (p.folder / "runs").is_dir() else []:
        run = json.loads(path.read_text(encoding="utf-8"))
        out += [{"case": r["id"], "grade": r.get("grade"), "session": r.get("session"), "channel": run.get("channel", "chat"), "kind": run.get("kind"),
                 "at": run["started"]} for r in run.get("results", [])]
    out += p.state.get("results", [])
    newest = {}
    for row in sorted(out, key=lambda r: when(r["at"])):
        if when(row["at"]) > ran:
            newest[row["case"], row["channel"]] = row
    return list(newest.values())


def step_smoke(p):
    """After the first install a few conversations and a call; after a fix only what was broken."""
    rows, here = [r for r in results(p, True) if r["grade"]], [r for r in results(p) if r["grade"]]
    bad = ["%s (%s): Fail, and not played again since" % (r["case"], r["channel"]) for r in rows if r["grade"] == "Fail"]
    run = "chat_run.py run cases.json --customer %s --smoke 4 -o runs/smoke.json, then show, grades, cells" % p.state.get("idn")
    if len(rows) < SMOKE or not here:
        return bad + ["%d graded conversations, %d of them on this build" % (len(rows), len(here))], run
    if p.state.get("channel") != "chat" and not any(r["channel"] != "chat" for r in rows):
        return bad + ["no call yet: transfer, text message, the read-back of a number and a second language show only by voice"], (
            "start_assessor_run with one or two cases, then build.py result <case> --grade ... --session ... --kind smoke")
    return bad, "nfb-debug for the Fail, fix it, build.py read --before, install, then only these cases: chat_run.py run ... --failed <run>"


def step_full(p):
    known = [d["id"] for d in parse_dialogs(load(str(p.path("contract/dialogs.json"))))]
    rows = {}
    for row in results(p):  # voice counts before text
        if row["grade"] and (row["case"] not in rows or row["channel"] != "chat"):
            rows[row["case"]] = row
    left = [i for i in known if i not in rows]
    run = "chat_run.py run cases.json --customer %s -o runs/full.json; then the voice run" % p.state.get("idn")
    if left:
        return ["not graded on this build: %s" % ", ".join(left)], run
    counted = [r for r in rows.values() if r["grade"] in GOOD + ("Fail",)]
    good = sum(r["grade"] in GOOD for r in counted)
    rate = 100 * good // max(1, len(counted))
    text = "" if any(r["channel"] != "chat" for r in counted) or p.state.get("channel") == "chat" else ", text only"
    p.rate = "%d%% (%d of %d cases on one build%s)" % (rate, good, len(counted), text)
    missing = [] if rate >= TARGET else ["%s, the target is %d%%" % (p.rate, TARGET)]
    return missing + (["no case was played by voice yet"] if text else []), "fix the Fails by class (nfb-debug), then one more full run"


CHECKS = (step_agent, step_dialogs, step_plan, step_layer, step_installed, step_reset, step_smoke, step_book, step_full)


def look(p):
    """(number of the open step from 1, what is missing, the next command); 10 when all is done."""
    p.rate = ""
    for number, check in enumerate(CHECKS, 1):
        try:
            missing, then = check(p)
        except SystemExit as error:  # a file that cannot be read says so itself
            missing, then = [str(error)], "save this file again"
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

def read_account(p, before):
    idn, cli = p.state.get("idn"), shutil.which("newo")
    if not cli or not newo(["auth", "status", "--json"]).get("signed_in"):
        print("""The Newo CLI is not signed in. Save these answers as they come, then run build.py again:
  platform/settings.json   newo_request GET /api/v1/bff/customer/attributes?include_hidden=true   (organization_id %s)
  platform/contract.json, texts.json, report.json, translation.json, greeting.json   Newo MCP get_customer_attribute, one each:
    %s
  platform/connectors.json   only the settings that health_check.py names, never a whole connector
  before an install also: copy platform/settings.json to platform/settings.before.json""" % (p.state.get("org"), "\n    ".join(HIDDEN.values())))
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
    p.write("platform/connectors.json", {"voice": voice, "all": ["%s/%s" % (c.get("integration_idn"), c.get("connector_idn")) for c in data[1:]]})
    p.write("platform/settings.json", settings)
    p.write("platform/contract.json", settings.get(HIDDEN["contract"]))
    p.write("platform/live_layer.json", json.loads(settings.get(LAYER) or "{}") if str(settings.get(LAYER) or "").strip()[:1] in ("{", "") else {})
    if before:
        p.write("platform/settings.before.json", settings)
        p.state["planned"] = {}
        p.save()
    print("%d settings and %d voice connectors of %s read%s; last install %s" % (
        len(settings), len(voice), idn, ", kept as the state before" if before else "", p.report(settings).get("ran") or "unknown"))
    return 0


def make_layer(p):
    contract, live, out = p.path("platform/contract.json"), p.path("platform/live_layer.json"), p.path("contract/layer.json")
    if not contract.exists():
        sys.exit("platform/contract.json is missing: build.py read")
    code, lines = p.tool("contract_forge.py", "layer", p.path("contract/plan.json"), "--contract", contract, *(["--layer", live] if live.exists() else []), "-o", out)
    print("\n".join(lines))
    if not out.exists() or code:
        return 1
    code, lines = p.tool("blocks.py", "layer", p.path("contract/blocks.json"), "--contract", contract, "--layer", out, "-o", out)
    print("\n".join(lines))
    return code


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
        "start", "status", "read", "layer", "plan-setting", "result", "aside", "open", "handover"))
    parser.add_argument("words", nargs="*")
    parser.add_argument("--dir", default=".")
    parser.add_argument("--before", action="store_true")
    for name in ("idn", "org", "name", "phone", "language", "yes", "why", "session"):
        parser.add_argument("--" + name)
    parser.add_argument("--channel", choices=("voice", "chat", "both"))
    parser.add_argument("--grade", choices=GOOD + ("Fail", "NOT RUN", "BLOCKED", "RETEST"))
    parser.add_argument("--kind", choices=("smoke", "full"), default="full")
    args = parser.parse_args()
    p = Project(args.dir)
    if args.command == "start":
        for key in ("idn", "org", "name", "phone", "language", "channel"):
            if getattr(args, key):
                p.state[key] = getattr(args, key)
        if args.yes:
            p.state["yes"] = {"words": args.yes, "at": now().isoformat(timespec="seconds")}
        p.save()
        return status(p) and 0
    if args.command == "status":
        return status(p)
    if not p.state:
        sys.exit("No %s here: build.py start ..." % STATE)
    if args.command == "read":
        return read_account(p, args.before) or (status(p) and 0)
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
        if len(args.words) != 1 or not args.grade or not args.session:
            parser.error("result <case> --grade ... --session <session ID>")
        p.state.setdefault("results", []).append({"case": args.words[0], "grade": args.grade, "session": args.session, "channel": "voice",
                                                  "kind": args.kind, "at": now().isoformat(timespec="seconds")})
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

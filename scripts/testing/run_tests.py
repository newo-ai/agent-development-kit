#!/usr/bin/env python3
"""Run the test plan's chat cases in the agent's sandbox and record each result.

The assistant drives the run: it reads a case, plays the caller turn by turn, judges the agent's
replies against the case's expected behaviour, and records the verdict. This script keeps the run
state, records MCP exchanges and keeps transcripts on the partner's machine.

    python scripts/testing/run_tests.py start --agent-dir work/<agent> --account <IDN> --connector <IDN> --test-mode off
    python scripts/testing/run_tests.py next   --agent-dir work/<agent>
    python scripts/testing/run_tests.py record --agent-dir work/<agent> --item T001 --user "Hi" --reply "Hi"
    python scripts/testing/run_tests.py result --agent-dir work/<agent> --item T001 --status pass
    python scripts/testing/run_tests.py status --agent-dir work/<agent>
    python scripts/testing/run_tests.py finish --agent-dir work/<agent>

Statuses: pass, fail, blocked (could not run: error, timeout, missing precondition), skipped (the
case does not apply to this agent), needs-call (a phone call must show it), not-run.
Call items get needs-call at start: Assessor runs are not supported yet (see assessor_runner.py).
A run lives in <agent-dir>/testing/runs/<run id>/: results.json and transcripts/ (conversation
text, test data only; it stays on this machine and never goes into a repository or an issue).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_yaml, now, private_dir, read_json, stdout_utf8, write_json  # noqa: E402

import yaml  # noqa: E402

STATUSES = ["pass", "fail", "blocked", "skipped", "needs-call", "not-run"]
SEVERITIES = ["critical", "major", "minor"]


def runs_dir(agent_dir: Path) -> Path:
    return agent_dir / "testing" / "runs"


def current_run(agent_dir: Path) -> Path:
    marker = runs_dir(agent_dir) / "CURRENT"
    if not marker.exists():
        sys.exit("no run started: use `run_tests.py start` first")
    return runs_dir(agent_dir) / marker.read_text(encoding="utf-8").strip()


def load_run(agent_dir: Path) -> tuple[Path, dict]:
    folder = current_run(agent_dir)
    return folder, read_json(folder / "results.json")


def save_run(folder: Path, run: dict) -> None:
    write_json(folder / "results.json", run)


def find_item(run: dict, key: str) -> dict:
    for item in run["items"]:
        if item["key"] == key or str(item.get("id")) == key:
            return item
    sys.exit(f"no item {key} in this run")


def cmd_start(a) -> int:
    plan_path = a.agent_dir / "testing" / "test-plan.yaml"
    if not plan_path.exists():
        sys.exit("no testing/test-plan.yaml: build it first (build_test_plan.py)")
    plan = load_yaml(plan_path) or {}
    priorities = {p.strip() for p in a.priority.split(",")} if a.priority else None
    runners = {r.strip() for r in a.runner.split(",")}
    if "assessor" in runners:
        print("Assessor runs are not supported yet: call items are kept as needs-call. "
              "See scripts/testing/assessor_runner.py.")
    marker = runs_dir(a.agent_dir) / "CURRENT"
    if marker.exists():
        previous = marker.read_text(encoding="utf-8").strip()
        previous_run = read_json(runs_dir(a.agent_dir) / previous / "results.json")
        if not previous_run.get("finished") and not a.force:
            sys.exit(f"current run {previous} is unfinished; finish it or use --force to start another")
    base_id = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    run_id = base_id
    suffix = 2
    while (runs_dir(a.agent_dir) / run_id).exists():
        run_id = f"{base_id}-{suffix}"
        suffix += 1
    folder = runs_dir(a.agent_dir) / run_id
    items = []
    for item in plan.get("items") or []:
        entry = {k: item.get(k) for k in ("key", "id", "title", "source", "file", "group", "priority",
                                          "kind", "runner", "when", "assessor", "covers", "placeholders", "severity",
                                          "action_real")}
        selected = item["runner"] in runners and (not priorities or item["priority"] in priorities)
        entry["plan_severity"] = item.get("severity")
        if not selected:
            entry.update(status="not-run", summary="Outside the selected runners.")
        elif item["runner"] == "sandbox" and item.get("action_real") and a.skip_actions:
            entry.update(status="skipped", skip_reason="real-action",
                         summary="Real action: needs test mode on or a confirmed test account.")
        elif item["runner"] == "call":
            entry.update(status="needs-call", summary="Needs a phone call. Assessor runs are not supported "
                         "yet; make the call by hand or wait for Assessor support.")
        elif item["runner"] == "system":
            entry.update(status="not-run", summary="Checked in another system by a person; record it with "
                         "`result` when done.")
        else:
            entry.update(status="not-run", summary="")
        entry.update(selected=selected, sessions=[], turns=0, severity=None,
                     expected="", actual="")
        items.append(entry)
    if any(i["runner"] == "sandbox" and i["selected"] and i.get("action_real") is None
           for i in items):
        sys.exit("The plan has no action_real field on some sandbox items: it predates the "
                 "real-action check. Rebuild it with build_test_plan.py.")
    if (any(i["runner"] == "sandbox" and i["selected"] and i.get("action_real")
            and i["status"] != "skipped" for i in items)
            and a.test_mode != "on" and not a.test_account_confirmed):
        sys.exit("Real action cases need --test-mode on or --test-account-confirmed; "
                 "phone-number test mode does not cover chat. Use --skip-actions to skip them.")
    if any(i["runner"] == "sandbox" and i["selected"] and i["status"] != "skipped"
           for i in items) and not a.connector:
        sys.exit("--connector is required when the run has sandbox items")
    (folder / "transcripts").mkdir(parents=True)
    run = {
        "format": "adk-test-results/1", "run_id": run_id, "agent": a.agent_dir.resolve().name,
        "industry": plan.get("industry"), "environment": "sandbox", "started": now(), "finished": None,
        "plan": {"file": "testing/test-plan.yaml", "created": plan.get("created"),
                 "items_total": len(plan.get("items") or []), "priorities": sorted(priorities or []),
                 "p0_total": sum(1 for i in plan.get("items") or [] if i.get("priority") == "P0")},
        "account": a.account, "connector": a.connector,
        "account_checked": False, "account_confirmed_by_person": True,
        "test_mode": a.test_mode,
        "items": items,
    }
    save_run(folder, run)
    (runs_dir(a.agent_dir) / "CURRENT").write_text(run_id, encoding="utf-8")
    todo = sum(1 for i in items if i["status"] == "not-run"
               and i["runner"] == "sandbox" and i.get("selected", True))
    print(f"run {run_id}: {len(items)} items, {todo} to run in the sandbox, "
          f"{sum(1 for i in items if i['status'] == 'needs-call')} need a call")
    if run["test_mode"] == "on":
        print("NOTE: test mode is on for the whole account (live reading). Say so to the person "
              "before testing (AGENTS.md rule 10).")
    return 0


def cmd_next(a) -> int:
    folder, run = load_run(a.agent_dir)
    pending = [i for i in run["items"] if i["status"] == "not-run"
               and i["runner"] == "sandbox" and i.get("selected", True)]
    if not pending:
        print("nothing left to run in the sandbox: use `status`, then `finish`")
        return 0
    item = pending[0]
    print(f"# {item['key']} {item['id']} [{item['priority']}] {item['title']}")
    if item.get("action_real"):
        print("REAL ACTION: ask the person for a yes before this case.")
    print(f"# when: {item['when']}  source: {item['source']}  file: {item['file']}")
    if item["placeholders"]:
        print("# fill from the agent's settings before the first turn: " + ", ".join(item["placeholders"]))
    if item["source"] == "library":
        case = load_yaml(ROOT / item["file"]) or {}
    elif item["source"] == "custom":
        case = load_yaml(a.agent_dir / item["file"]) or {}
    else:
        plan = load_yaml(a.agent_dir / "testing" / "test-plan.yaml") or {}
        case = next((p for p in plan.get("items") or [] if p["key"] == item["key"]), {})
        case = {"criterion": item["covers"], "behavior": item["title"], "check": case.get("steps_text", "")}
    print(yaml.safe_dump(case, sort_keys=False, allow_unicode=True, width=110))
    print(f"send_message(customer_idn={run['account']!r}, connector_idn={run['connector']!r}, "
          "text=<first caller turn>); omit actor_external_id to start a new conversation")
    print(f"search_conversations(customer_idn={run['account']!r}, "
          f"connector={'sandbox/' + run['connector']!r}, from_datetime=<send time>)")
    print(f"get_session(customer_idn={run['account']!r}, session_id=<session id>)")
    return 0


def cmd_record(a) -> int:
    folder, run = load_run(a.agent_dir)
    item = find_item(run, a.item)
    if a.reply_file:
        path = a.reply_file
        if not path.is_absolute():
            agent_path = a.agent_dir / path
            path = agent_path if agent_path.exists() else path
        path = path.resolve()
        if not path.is_relative_to(a.agent_dir.resolve()):
            sys.exit("--reply-file must be inside the agent directory")
        reply = path.read_text(encoding="utf-8")
    else:
        reply = a.reply or ""
    if a.new:
        item.pop("actor_id", None)
    if a.actor_id:
        item["actor_id"] = a.actor_id
    if a.session_id and a.session_id not in item["sessions"]:
        item["sessions"].append(a.session_id)
    item["turns"] += 1
    turn = {"at": now(), "caller": a.user, "agent": reply, "timed_out": bool(a.no_reply),
            "event_id": a.event_id, "error": None}
    with (folder / "transcripts" / f"{item['key']}.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(turn, ensure_ascii=False) + "\n")
    save_run(folder, run)
    if a.no_reply:
        print("No reply: check search_logs with the event id. A flow error means blocked; "
              "no error or no logs also means blocked: no reply, cause unknown. "
              "Do not send the next turn; retry the case with --new.")
        return 0
    if not item.get("actor_id"):
        print("WARNING: the next turn cannot continue this conversation without an actor. "
              "Find the actor with search_conversations or start the case again with --new.")
        return 0
    actor = repr(item["actor_id"])
    print(f"Next: send_message(customer_idn={run['account']!r}, connector_idn={run['connector']!r}, "
          f"text=<next caller turn>, actor_external_id={actor})")
    return 0


def cmd_result(a) -> int:
    folder, run = load_run(a.agent_dir)
    item = find_item(run, a.item)
    if a.status == "fail" and not (a.expected and a.actual):
        sys.exit("a fail needs --expected and --actual (one sentence each, no caller data)")
    if a.status in ("skipped", "blocked") and not a.summary:
        sys.exit(f"{a.status} needs --summary: why (for skipped, the partner's reason it does not apply)")
    item.pop("skip_reason", None)
    if a.trial is None:
        item.pop("trials", None)
        item.update(status=a.status, summary=a.summary or "", expected=a.expected or "", actual=a.actual or "",
                    severity=a.severity if a.status == "fail" else None)
    else:
        if a.status not in ("pass", "fail", "blocked", "not-run"):
            sys.exit("a trial status must be pass, fail, blocked or not-run")
        trials = [t for t in item.get("trials", []) if t["trial"] != a.trial]
        trials.append({"trial": a.trial, "status": a.status, "sessions": a.session, "summary": a.summary or ""})
        item["trials"] = sorted(trials, key=lambda t: t["trial"])
        required = 3 if item.get("plan_severity") == "critical" or item.get("priority") == "P0" else 1
        required_trials = [t for t in trials if t["trial"] <= required]
        if any(t["status"] == "fail" for t in trials):
            item["status"] = "fail"
        elif len(required_trials) == required and all(t["status"] == "pass" for t in required_trials):
            item["status"] = "pass"
        else:
            item["status"] = "not-run"
        if a.status == "fail":
            item.update(expected=a.expected, actual=a.actual, severity=a.severity, summary=a.summary or "")
        elif item["status"] != "fail":
            item.update(expected="", actual="", severity=None, summary=a.summary or "")
    if a.session:
        item["sessions"] = sorted(set(item["sessions"]) | set(a.session))
    item["recorded"] = now()
    save_run(folder, run)
    print(f"{item['key']} {item['id']}: {item['status']}")
    return 0


def counts(run: dict) -> dict:
    return {s: sum(1 for i in run["items"] if i["status"] == s) for s in STATUSES}


def cmd_status(a) -> int:
    folder, run = load_run(a.agent_dir)
    c = counts(run)
    print(f"run {run['run_id']}: " + ", ".join(f"{k} {v}" for k, v in c.items() if v))
    for p in ("P0", "P1", "P2", "P3"):
        items = [i for i in run["items"] if i["priority"] == p]
        if items:
            done = sum(1 for i in items if i["status"] not in ("not-run",))
            fails = sum(1 for i in items if i["status"] == "fail")
            print(f"  {p}: {done}/{len(items)} recorded, {fails} fail")
    return 0


def cmd_finish(a) -> int:
    folder, run = load_run(a.agent_dir)
    run["finished"] = now()
    save_run(folder, run)
    print(f"run {run['run_id']} finished: " + ", ".join(f"{k} {v}" for k, v in counts(run).items() if v))
    print(f"report: python scripts/testing/render_report.py --agent-dir {a.agent_dir}")
    return 0


def main() -> int:
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "next", "record", "result", "status", "finish"):
        p = sub.add_parser(name)
        p.add_argument("--agent-dir", type=Path, required=True)
        if name == "start":
            p.add_argument("--force", action="store_true",
                           help="start even if the current run is unfinished")
            p.add_argument("--priority", help="only these priorities, e.g. P0,P1")
            p.add_argument("--account", required=True,
                           help="person-confirmed account IDN; script cannot check it")
            p.add_argument("--test-mode", required=True, choices=("off", "on", "phones"),
                           help="test mode read live just before the run")
            p.add_argument("--test-account-confirmed", action="store_true",
                           help="the person confirmed a test account covers actions")
            p.add_argument("--skip-actions", action="store_true",
                           help="skip sandbox items that can take real actions")
            p.add_argument("--connector", help="sandbox connector IDN; required for sandbox items")
            p.add_argument("--runner", default="sandbox",
                           help="runners: sandbox (default), call, system; others stay not-run")
        if name == "record":
            p.add_argument("--item", required=True)
            p.add_argument("--user", required=True, help="caller turn sent through MCP")
            replies = p.add_mutually_exclusive_group(required=True)
            replies.add_argument("--reply", help="agent reply")
            replies.add_argument("--reply-file", type=Path,
                                 help="UTF-8 file inside agent dir; relative paths try agent dir first, then CWD")
            replies.add_argument("--no-reply", action="store_true", help="record that no reply arrived")
            p.add_argument("--session-id")
            p.add_argument("--actor-id", help="user_actor_id or actor_external_id returned by send_message")
            p.add_argument("--event-id", help="event ID returned by send_message")
            p.add_argument("--new", action="store_true", help="clear the prior actor for a new conversation")
        if name == "result":
            p.add_argument("--item", required=True)
            p.add_argument("--status", required=True, choices=STATUSES)
            p.add_argument("--summary", help="one sentence: what happened")
            p.add_argument("--expected", help="for a fail: what should have happened")
            p.add_argument("--actual", help="for a fail: what happened instead")
            p.add_argument("--severity", choices=SEVERITIES, default="major")
            p.add_argument("--trial", type=int, choices=range(1, 4), help="trial number (1 to 3)")
            p.add_argument("--session", action="append", default=[], help="session id (repeatable)")
    a = ap.parse_args()
    private_dir(a.agent_dir)  # transcripts and results never land in a tracked folder
    return {"start": cmd_start, "next": cmd_next, "record": cmd_record, "result": cmd_result,
            "status": cmd_status, "finish": cmd_finish}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

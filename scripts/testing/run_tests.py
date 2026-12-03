#!/usr/bin/env python3
"""Run the test plan's chat cases in the agent's sandbox and record each result.

The assistant drives the run: it reads a case, plays the caller turn by turn, judges the agent's
replies against the case's expected behaviour, and records the verdict. This script keeps the run
state, talks to the sandbox through the newo CLI, and keeps transcripts on the partner's machine.

    python scripts/testing/run_tests.py start  --agent-dir work/<agent> --account <IDN> [--priority P0,P1]
    python scripts/testing/run_tests.py next   --agent-dir work/<agent>
    python scripts/testing/run_tests.py say    --agent-dir work/<agent> --item T001 "caller's message"
    python scripts/testing/run_tests.py result --agent-dir work/<agent> --item T001 --status pass --summary "..."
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
import re
import shutil
import subprocess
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


def newo_profile(agent_dir: Path) -> str | None:
    """The account the CLI opens from this folder (IDN only), or None when it cannot tell."""
    newo = shutil.which("newo")
    if not newo:
        return None
    try:
        # `newo profile` prints text ("Customer IDN: C_..."); --json is not supported by every version.
        cp = subprocess.run([newo, "profile"], capture_output=True, text=True, timeout=60,
                            cwd=agent_dir, encoding="utf-8", errors="replace")
    except (subprocess.TimeoutExpired, OSError):
        return None
    m = re.search(r"Customer IDN:\s*(\S+)", cp.stdout or "")
    return m.group(1) if m else None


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
    run_id = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    folder = runs_dir(a.agent_dir) / run_id
    (folder / "transcripts").mkdir(parents=True)
    items = []
    for item in plan.get("items") or []:
        if priorities and item["priority"] not in priorities:
            continue
        entry = {k: item.get(k) for k in ("key", "id", "title", "source", "file", "group", "priority",
                                          "kind", "runner", "when", "assessor", "covers", "placeholders")}
        if item["runner"] == "call" and "call" not in runners:
            entry.update(status="needs-call", summary="Needs a phone call. Assessor runs are not supported "
                         "yet; make the call by hand or wait for Assessor support.")
        elif item["runner"] == "system" and "system" not in runners:
            entry.update(status="not-run", summary="Checked in another system by a person; record it with "
                         "`result` when done.")
        else:
            entry.update(status="not-run", summary="")
        entry.update(sessions=[], turns=0, severity=None, expected="", actual="")
        items.append(entry)
    profile_path = a.agent_dir / "testing" / "agent-profile.json"
    profile = read_json(profile_path) if profile_path.exists() else {}
    account = newo_profile(a.agent_dir)
    if not a.account:
        sys.exit(f"account from `newo profile` in {a.agent_dir}: {account or 'unknown'}. Say it back to the "
                 "person; after their yes, start again with --account <that IDN>.")
    if account and account != a.account:
        sys.exit(f"--account {a.account} is not the account this folder opens ({account}): stop and check")
    if not account:
        print("WARNING: `newo profile` could not tell the account; going on with the IDN the person confirmed.")
    run = {
        "format": "adk-test-results/1", "run_id": run_id, "agent": a.agent_dir.resolve().name,
        "industry": plan.get("industry"), "environment": "sandbox", "started": now(), "finished": None,
        "plan": {"file": "testing/test-plan.yaml", "created": plan.get("created"),
                 "items_total": len(plan.get("items") or []), "priorities": sorted(priorities or []),
                 "p0_total": sum(1 for i in plan.get("items") or [] if i.get("priority") == "P0")},
        "account_checked": account is not None, "account_confirmed_by_person": True,
        "test_mode": (profile.get("flags") or {}).get("test_mode"),
        "items": items,
    }
    save_run(folder, run)
    (runs_dir(a.agent_dir) / "CURRENT").write_text(run_id, encoding="utf-8")
    todo = sum(1 for i in items if i["status"] == "not-run" and i["runner"] == "sandbox")
    print(f"run {run_id}: {len(items)} items, {todo} to run in the sandbox, "
          f"{sum(1 for i in items if i['status'] == 'needs-call')} need a call")
    if run["test_mode"]:
        print("NOTE: test mode is on for the whole account (agent-profile.json). Say so to the person "
              "before testing (AGENTS.md rule 10).")
    return 0


def cmd_next(a) -> int:
    folder, run = load_run(a.agent_dir)
    pending = [i for i in run["items"] if i["status"] == "not-run" and i["runner"] == "sandbox"]
    if not pending:
        print("nothing left to run in the sandbox: use `status`, then `finish`")
        return 0
    item = pending[0]
    print(f"# {item['key']} {item['id']} [{item['priority']}] {item['title']}")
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
    return 0


def cmd_say(a) -> int:
    folder, run = load_run(a.agent_dir)
    item = find_item(run, a.item)
    newo = shutil.which("newo")
    if not newo:
        sys.exit("the newo CLI is not installed (npm i -g newo), or not on PATH")
    args = [newo, "sandbox", "--json", "--timeout", str(a.timeout)]
    if item.get("actor_id") and not a.new:
        args += ["--actor", item["actor_id"]]
    if a.customer:
        args += ["--customer", a.customer]
    args += ["--stdin"]
    try:
        cp = subprocess.run(args, input=a.message, capture_output=True, text=True, timeout=a.timeout + 60,
                            cwd=a.agent_dir, encoding="utf-8", errors="replace")
        data = json.loads(cp.stdout or "{}")
    except subprocess.TimeoutExpired:
        data = {"timed_out": True, "response": ""}
    except json.JSONDecodeError:
        data = {"error": (cp.stderr or cp.stdout or "").strip()[-400:], "response": ""}
    if a.new or not item.get("actor_id"):
        item["actor_id"] = data.get("actor_id") or item.get("actor_id")
    session = data.get("session_id") or data.get("chat_session_id")
    if session and session not in item["sessions"]:
        item["sessions"].append(session)
    item["turns"] += 1
    reply = data.get("response")
    if isinstance(reply, list):
        reply = "\n".join(str(r.get("text", r)) if isinstance(r, dict) else str(r) for r in reply)
    turn = {"at": now(), "caller": a.message, "agent": reply or "", "timed_out": bool(data.get("timed_out")),
            "event_id": data.get("external_event_id") or data.get("agent_external_event_id"),
            "error": data.get("error")}
    with (folder / "transcripts" / f"{item['key']}.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(turn, ensure_ascii=False) + "\n")
    save_run(folder, run)
    if turn["error"]:
        print(f"ERROR from the sandbox: {turn['error']}")
        return 1
    if turn["timed_out"]:
        print("TIMEOUT: no reply in time. Look again with `newo logs --event-id` before you judge; "
              "a timeout is `blocked`, not `fail`.")
    print(f"AGENT: {turn['agent']}")
    if session:
        print(f"(session {session})")
    return 0


def cmd_result(a) -> int:
    folder, run = load_run(a.agent_dir)
    item = find_item(run, a.item)
    if a.status == "fail" and not (a.expected and a.actual):
        sys.exit("a fail needs --expected and --actual (one sentence each, no caller data)")
    if a.status in ("skipped", "blocked") and not a.summary:
        sys.exit(f"{a.status} needs --summary: why (for skipped, the partner's reason it does not apply)")
    item.update(status=a.status, summary=a.summary or "", expected=a.expected or "", actual=a.actual or "",
                severity=a.severity if a.status == "fail" else None)
    if a.session:
        item["sessions"] = sorted(set(item["sessions"]) | set(a.session))
    item["recorded"] = now()
    save_run(folder, run)
    print(f"{item['key']} {item['id']}: {a.status}")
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
    for name in ("start", "next", "say", "result", "status", "finish"):
        p = sub.add_parser(name)
        p.add_argument("--agent-dir", type=Path, required=True)
        if name == "start":
            p.add_argument("--priority", help="only these priorities, e.g. P0,P1")
            p.add_argument("--account", help="the account IDN the person confirmed (start without it to see it)")
            p.add_argument("--runner", default="sandbox",
                           help="what this run covers: sandbox (default), call, system; assessor: not yet")
        if name == "say":
            p.add_argument("--item", required=True)
            p.add_argument("message")
            p.add_argument("--new", action="store_true", help="start a new conversation for this item")
            p.add_argument("--customer", help="account IDN, when the folder's default is not the one to test")
            p.add_argument("--timeout", type=int, default=120)
        if name == "result":
            p.add_argument("--item", required=True)
            p.add_argument("--status", required=True, choices=STATUSES)
            p.add_argument("--summary", help="one sentence: what happened")
            p.add_argument("--expected", help="for a fail: what should have happened")
            p.add_argument("--actual", help="for a fail: what happened instead")
            p.add_argument("--severity", choices=SEVERITIES, default="major")
            p.add_argument("--session", action="append", default=[], help="session id (repeatable)")
    a = ap.parse_args()
    private_dir(a.agent_dir)  # transcripts and results never land in a tracked folder
    return {"start": cmd_start, "next": cmd_next, "say": cmd_say, "result": cmd_result,
            "status": cmd_status, "finish": cmd_finish}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

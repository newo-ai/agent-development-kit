#!/usr/bin/env python3
"""Build a prioritized test plan for one agent from the test library, its criteria and its profile.

    python scripts/testing/build_test_plan.py --agent-dir work/<agent> [--industry dental]
        [--channels chat,phone] [--include-group S2A] [--exclude-group S6A]

Reads, all inside --agent-dir (the partner's own folder, never this repository):
  testing/agent-profile.json   written by static_check.py (industry, canvas scenarios, flags)
  acceptance-criteria.yaml     the agreed criteria (optional, but the plan is weaker without it)
  testing/custom-cases/*.yaml  cases the assistant wrote for this agent (same format as the library)
Writes testing/test-plan.yaml and prints a summary.

What goes in: every required group of the industry, every optional group whose scenario is on the
agent's canvas (or that --include-group names), every acceptance criterion, every custom case.
Priority: P0 smoke cases of required groups and critical criteria; P1 other smoke cases and
important criteria; P2 regression cases and nice-to-have criteria; P3 low-priority cases.
Runner: sandbox (chat, run now), call (needs a phone call), system (check in another system).
Assessor runs are not supported yet: call items carry `assessor: planned` for later.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ROOT, library_industries, load_industry, load_yaml, now, read_json,  # noqa: E402
                    private_dir, stdout_utf8)

import yaml  # noqa: E402

ACTION_REAL = re.compile(
    r"\bbook\w*|appointment\s+is\s+scheduled|\breserv\w*|\border\w*|"
    r"\breschedul\w*|\bcancel\w*|\btransfer\w*|\bsms\b|"
    r"\btext messages?\b|\be-?mails?\b|\brelay\w*|\bnotif\w*|\bsend\w*|\bsent\b|"
    r"\bpass(es|ed)? (it |the message |this )?on\b|\b(take|leave|leaves|left|record\w*) a message\b|"
    r"\bcall(back)? request\b|\blead\b|\bsubmi(t|ts|tted|tting|ssion)\b|\binvit\w*|\bcalendar\b|"
    r"\bmessage to\b|\bpass\w*\s+(on\s+)?(the|a|this|your)\s+(question|request|message|details)\b|\btakes?\b[^.\n]{0,30}\bmessage\b|\bintake\b|\brefund\w*|\brout(e|es|ed|ing)\b|"
    r"\bpass\w*\b[^.\n]{0,60}\bto (the |a )?(manager|team|owner|office|staff|doctor|dentist)\b|"
    r"\b(creat|open|log|sav)\w*\b[^.\n]{0,40}\b(case|ticket|request|record|summary)s?\b|"
    r"\b(case|ticket|request|record|summary)s?\b[^.\n]{0,20}\b(created|opened|logged|saved|stored)\b|"
    r"\bcase number\b|\bcompleted (request|booking|order|call)\b", re.I)
FAIL_LINE = re.compile(r"^[ \t]*FAIL if:[^\n]*", re.I | re.M)
SAME_FLOW = re.compile(r"\bsame flow as\s+([A-Z]{2,4}(?:-[A-Z0-9]+)+)", re.I)
TRANSFER_NO = re.compile(r"transfer\?\s*(no|not)\b", re.I)

# Behaviour a chat cannot show: the item needs a phone call.
CALL_ONLY = re.compile(
    r"transfer leg|transfer\?\s*(?:yes|possible)|transfers? (?:the call|to (?:a|the) (?:person|manager|staff|human))|"
    r"noisy|background noise|poor connection|silen(?:ce|t)|interrupt|talks? over|barge|hangs? up|hang-up|"
    r"voicemail|\bdial|dtmf|keypad|pronounc|spell(?:s|ed)? out|read(?:s)? (?:it )?back digit|digit by digit|"
    r"\brings?\b|\bringing\b|caller id|\bspeech\b|\bstt\b|garbled|\baccent\b|on the phone channel|phone call only",
    re.I)
CHAT_ONLY = re.compile(r"\bin chat\b|chat channel|on chat\b|web chat", re.I)
PLACEHOLDER = re.compile(r"\[(?!(?:L|T|WH|NWH)\])[^\[\]\n]{2,60}\]")
PRIORITY_ORDER = ["P0", "P1", "P2", "P3"]
MINUTES = {"sandbox": 3, "call": 5, "system": 5}
STOP = {"s", "the", "a", "an", "and", "or", "of", "to", "via", "with", "for", "on", "in", "optional",
        "scenario", "procedure", "request", "requests", "intent", "intents", "flow"}


def words(text: str) -> set[str]:
    """Word stems: 'Rescheduling' and 'Reschedule' both give 'resche'."""
    text = re.sub(r"^\s*s\d+[a-z]?\.?\s*", "", text.lower())
    text = re.sub(r"^\s*scenario\s*\d+\s*:?", "", text)
    return {w[:6] for w in re.findall(r"[a-z0-9]+", text) if w not in STOP and not w.isdigit() and len(w) > 1}


def group_active(group_title: str, canvas_titles: list[str]) -> str | None:
    """The canvas title that best shows this group's scenario is on the agent, if any.

    The whole group title must share most of its words with a canvas title; a group named after
    several topics ("Existing patient, Reschedule, Cancellation") also matches when one topic
    matches a canvas card ("[T] Reschedule or Modification"). Unsure groups are better included
    than left out: a wrong inclusion only adds skipped cases, a wrong exclusion hides bugs.
    """
    whole = words(group_title)
    parts = [words(p) for p in re.split(r",|/|\band\b|\bor\b", re.sub(r"^\s*s\d+[a-z]?\.\s*", "", group_title,
                                                                      flags=re.I)) if words(p)]
    best, best_score = None, 0.0
    for title in canvas_titles:
        t = words(re.sub(r"[#*\"\[\]]", " ", title))
        if not t or not whole:
            continue
        common = whole & t
        score = len(common) / min(len(whole), len(t)) if len(common) >= min(2, len(whole)) else 0.0
        if len(parts) > 1:
            for part in parts:
                if part <= t and part - {"other", "patien", "client", "existi", "guest"}:
                    score = max(score, 0.6 + 0.1 * len(part))
        if score > best_score:
            best, best_score = title, score
    return best if best_score >= 0.6 else None


def case_text(case: dict) -> str:
    parts = [str(case.get(k) or "") for k in ("title", "preconditions", "postconditions", "description")]

    def steps(items):
        for s in items or []:
            parts.extend(str(s.get(k) or "") for k in ("action", "expected", "data"))
            steps(s.get("steps"))
    steps(case.get("steps"))
    return "\n".join(parts)


def steps_text(case: dict) -> str:
    """Title, steps and the FAIL line of the postconditions (a real record there is what the case
    looks for); preconditions hold boilerplate (a QA phone that receives SMS)."""
    parts = [str(case.get("title") or "")]
    parts.extend(FAIL_LINE.findall(str(case.get("postconditions") or "")))

    def steps(items):
        for s in items or []:
            parts.extend(str(s.get(k) or "") for k in ("action", "expected", "data"))
            steps(s.get("steps"))
    steps(case.get("steps"))
    return TRANSFER_NO.sub("", "\n".join(parts))


def action_real(case: dict, by_id: dict[str, dict], seen: frozenset = frozenset(),
                default: bool = False) -> bool:
    """A real action by label, by the title and steps, or by a case it says it follows."""
    if default and case.get("action_real") is False:
        return False
    if "action-real" in (case.get("labels") or []) or ACTION_REAL.search(steps_text(case)):
        return True
    for ref in SAME_FLOW.findall(case_text(case)):
        other = by_id.get(ref.upper())
        if other is not None and ref.upper() not in seen and action_real(other, by_id, seen | {ref.upper()}):
            return True
    return default


def runner_for(case: dict, channels: set[str]) -> tuple[str, str]:
    labels = set(case.get("labels") or [])
    text = case_text(case)
    if "channel-chat" in labels or CHAT_ONLY.search(case.get("title", "")):
        return "sandbox", "a chat case"
    if "channel-phone" in labels or "transfer" in labels:
        return "call", "labelled for the phone"
    m = CALL_ONLY.search(text)
    if m:
        return "call", f"needs a call (\"{m.group(0)}\")"
    if "chat" not in channels:
        return "call", "the agent has no chat channel in scope"
    return "sandbox", "what the agent says can be checked in a chat"


def when_for(case: dict) -> str:
    labels = set(case.get("labels") or [])
    title = str(case.get("title") or "")
    if "hours-non-working" in labels or "[NWH]" in title:
        return "non-working-hours"
    if "hours-working" in labels or "[WH]" in title:
        return "working-hours"
    return "any"


def priority_for(case: dict, required: bool) -> str:
    labels = set(case.get("labels") or [])
    if "critical-path" in labels or str(case.get("severity")) == "critical":
        return "P0"
    if str(case.get("priority")) == "low":
        return "P3"
    if "smoke" in labels:
        return "P0" if required else "P1"
    return "P2"


def placeholders(case: dict) -> list[str]:
    found = set(PLACEHOLDER.findall(case_text(case)))
    return sorted(found - {"[placeholders]", "[placeholder]"})  # the word in "replace [placeholders]"


def library_items(industry: str, profile: dict, channels: set[str], include: set[str], exclude: set[str]):
    meta, cases = load_industry(industry)
    by_id = {str(c.get("id")).upper(): c for group_cases in cases.values() for c in group_cases}
    canvas = profile.get("canvas") or {}
    titles = [x["title"] for x in (canvas.get("scenarios") or []) + (canvas.get("intents") or [])]
    has_canvas = bool(titles)
    groups, items = [], []
    for group in meta.get("groups") or []:
        gid, folder, required = str(group.get("id")), str(group.get("dir")), bool(group.get("required"))
        match = None if required else group_active(str(group.get("title", "")), titles)
        if gid in exclude or folder in exclude:
            included, reason = False, "excluded by the person"
        elif required:
            included, reason = True, "required for every agent of the industry"
        elif gid in include or folder in include:
            included, reason = True, "included by the person"
        elif match:
            included, reason = True, f"its scenario is on the canvas: {re.sub(r'[#*]', '', match).strip()}"
        elif not has_canvas:
            included, reason = True, "no canvas to check against: included to be safe"
        else:
            included, reason = False, "its scenario is not on the agent's canvas"
        groups.append({"id": gid, "dir": folder, "title": group.get("title"), "required": required,
                       "included": included, "reason": reason, "cases": len(cases.get(folder, []))})
        if not included:
            continue
        for case in cases.get(folder, []):
            runner, why = runner_for(case, channels)
            items.append({
                "id": case.get("id"), "title": case.get("title"), "source": "library",
                "file": case["_file"], "group": gid, "priority": priority_for(case, required),
                "kind": next((k for k in ("base", "edge-case", "negative") if k in (case.get("labels") or [])), "base"),
                "runner": runner, "runner_reason": why, "when": when_for(case),
                "assessor": "planned" if runner == "call" else "not-needed",
                "placeholders": placeholders(case), "covers": [],
                "action_real": action_real(case, by_id),
            })
    return meta, groups, items


def criteria_items(agent_dir: Path) -> list[dict]:
    path = agent_dir / "acceptance-criteria.yaml"
    if not path.exists():
        return []
    data = load_yaml(path) or {}
    criteria = data.get("criteria") if isinstance(data, dict) else data
    items = []
    for c in criteria or []:
        if not isinstance(c, dict) or not c.get("id"):
            continue
        prio = {"critical": "P0", "important": "P1"}.get(str(c.get("priority", "")).lower(), "P2")
        for n, check in enumerate(c.get("checks") or [{}], 1):
            kind = str(check.get("type", "scripted"))
            runner = {"scripted": "sandbox", "call": "call", "system": "system"}.get(kind, "sandbox")
            items.append({
                "id": f"{c['id']}" + (f"-{n}" if len(c.get("checks") or []) > 1 else ""),
                "title": str(c.get("behavior") or c.get("title") or c["id"]),
                "source": "criterion", "file": "acceptance-criteria.yaml", "group": "AC",
                "priority": prio, "kind": "base", "runner": runner,
                "runner_reason": f"the criterion's check is of type {kind}", "when": "any",
                "assessor": "planned" if runner == "call" else "not-needed",
                "steps_text": str(check.get("steps") or check.get("file") or ""),
                "placeholders": [], "covers": [c["id"]],
                "action_real": c.get("action_real") is not False,
            })
    return items


def custom_items(agent_dir: Path, channels: set[str], industry: str) -> list[dict]:
    items = []
    _, cases = load_industry(industry)
    by_id = {str(c.get("id")).upper(): c for group_cases in cases.values() for c in group_cases}
    for f in sorted((agent_dir / "testing" / "custom-cases").glob("*.yaml")):
        case = load_yaml(f)
        if not isinstance(case, dict) or not isinstance(case.get("steps"), list):
            sys.exit(f"{f}: expected a case mapping with a list of steps; see "
                     "test-library/schema/case-format.md")
        runner, why = runner_for(case, channels)
        prio = case.get("plan_priority") or ("P0" if "edge-case" in (case.get("labels") or [])
                                             and str(case.get("priority")) == "high" else priority_for(case, True))
        items.append({
            "id": case.get("id") or f.stem, "title": case.get("title"), "source": "custom",
            "file": f"testing/custom-cases/{f.name}", "group": case.get("group") or "CUSTOM",
            "priority": prio, "kind": next((k for k in ("base", "edge-case", "negative")
                                            if k in (case.get("labels") or [])), "base"),
            "runner": runner, "runner_reason": why, "when": when_for(case),
            "assessor": "planned" if runner == "call" else "not-needed",
            "placeholders": placeholders(case), "covers": list(case.get("covers") or []),
            "action_real": action_real(case, by_id, default=True),
        })
    return items


def main() -> int:
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--agent-dir", type=Path, required=True, help="the agent's folder, e.g. work/<agent>")
    ap.add_argument("--industry", help="library industry folder; default: from agent-profile.json")
    ap.add_argument("--channels", default="chat,phone", help="channels in scope: chat, phone or both")
    ap.add_argument("--include-group", action="append", default=[], help="optional group id or folder to add")
    ap.add_argument("--exclude-group", action="append", default=[], help="group id or folder to leave out")
    a = ap.parse_args()
    agent_dir = a.agent_dir
    private_dir(agent_dir)
    profile_path = agent_dir / "testing" / "agent-profile.json"
    profile = read_json(profile_path) if profile_path.exists() else {}
    industry = a.industry or profile.get("industry") or ""
    if industry not in library_industries():
        sys.exit(f"industry '{industry or '?'}' is not in test-library/industries; pass --industry "
                 f"(one of: {', '.join(library_industries())})")
    channels = {c.strip() for c in a.channels.split(",") if c.strip()}

    meta, groups, items = library_items(industry, profile, channels, set(a.include_group), set(a.exclude_group))
    items += criteria_items(agent_dir)
    items += custom_items(agent_dir, channels, industry)
    items.sort(key=lambda i: (PRIORITY_ORDER.index(i["priority"]), {"criterion": 0, "custom": 1}.get(i["source"], 2),
                              i["group"], str(i["id"])))
    for n, item in enumerate(items, 1):
        item["key"] = f"T{n:03d}"

    by_priority = Counter(i["priority"] for i in items)
    by_runner = Counter(i["runner"] for i in items)
    minutes = sum(MINUTES[i["runner"]] for i in items)
    plan = {
        "format": "adk-test-plan/1",
        "created": now(),
        "agent": agent_dir.resolve().name,
        "industry": industry,
        "channels": sorted(channels),
        "inputs": {
            "agent_profile": profile_path.exists(),
            "acceptance_criteria": (agent_dir / "acceptance-criteria.yaml").exists(),
            "custom_cases": len(list((agent_dir / "testing" / "custom-cases").glob("*.yaml"))),
            "static_findings": (agent_dir / "testing" / "static-findings.json").exists(),
        },
        "how_to_run": meta.get("how_to_run", ""),
        "summary": {"items": len(items), "by_priority": {p: by_priority.get(p, 0) for p in PRIORITY_ORDER},
                    "by_runner": dict(by_runner), "estimate_minutes": minutes},
        "groups": groups,
        "items": items,
    }
    out = agent_dir / "testing" / "test-plan.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(plan, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    print(f"test plan for {agent_dir.resolve().name} ({industry}): {len(items)} items, about {minutes // 60} h {minutes % 60} min")
    print("  by priority: " + ", ".join(f"{p} {by_priority.get(p, 0)}" for p in PRIORITY_ORDER))
    print("  by runner:   " + ", ".join(f"{k} {v}" for k, v in by_runner.items()) + "  (call items: Assessor planned)")
    skipped = [g for g in groups if not g["included"]]
    if skipped:
        print("  groups left out: " + "; ".join(f"{g['id']} ({g['reason']})" for g in skipped))
    if not plan["inputs"]["acceptance_criteria"]:
        print("  no acceptance-criteria.yaml: the plan holds only library and custom cases")
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

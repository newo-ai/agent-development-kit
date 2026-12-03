#!/usr/bin/env python3
"""Static check of an agent export: contradictions and gaps found without talking to the agent.

    python scripts/testing/static_check.py --export <export.zip | pulled folder> --out work/<agent>/testing

Reads a `newo export` ZIP or a `newo pull` folder (read-only; a ZIP is unpacked under --out and
deleted afterwards unless --keep-unpacked). Writes:
  static-findings.json  every finding: rule, severity, where (attribute IDN or canvas item), fix
  agent-profile.json    facts the test plan needs: industry, canvas scenarios and intents, flags
Never prints or saves an attribute value: findings name attribute IDNs, counts and yes/no facts.
The comparison with the customer's requirements is done afterwards by the assistant
(skill run-static-checks), and added to the same findings file.

Optional: --lint runs `newo lint` on the scripts of custom and customized projects.
Exit code: 0 when no critical finding, 1 when there is one, 2 when the export cannot be read.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import private_dir  # noqa: E402
from common import (CANVAS_IDN, INDUSTRY_MAP, SECRET_IDN, Export, ExportError, stdout_utf8,  # noqa: E402
                    canvas_items, now, open_export, write_json)

SEVERITIES = ["critical", "major", "minor", "info"]
# Projects that ship with the platform; their code is Newo's, not the agent's customization.
STOCK_PROJECTS = {"naf", "assessor", "outbound", "lead_nurturing", "vibe", "agent_creator"}

PHONE_ATTRS_TRANSFER = [
    "project_business_working_hour_escalation_phone",
    "project_business_non_working_hour_escalation_phone",
    "project_attributes_setting_transfer_call_phone_numbers",
]
PHONE_ATTRS_SELF = ["project_business_public_phone", "project_representative_agent_voice_phone_number"]
REQUIRED = {
    "project_business_name": "business name",
    "project_business_time_zone": "time zone",
    "project_business_working_hours": "working hours",
}
LANGUAGE_ATTRS = ["project_business_language_primary", "project_representative_agent_primary_language"]
PLACEHOLDER_PATTERNS = [
    ("an unfilled [PLACEHOLDER]", re.compile(r"\[(?!(?:L|T|WH|NWH)\])[A-Z][A-Z0-9 _/-]{2,40}\]")),
    ("a TBD / TODO / FIXME note", re.compile(r"\b(?:TBD|TODO|FIXME|lorem ipsum)\b", re.I)),
    ("an <insert ...> or <your ...> placeholder", re.compile(r"<\s*(?:insert|your|enter|add)\b[^>]{0,40}>", re.I)),
]
LINK_URL_ATTR = re.compile(r"_(?:appointment|reservation|booking|order|scheduling)_url$")
TEMPLATE_ATTR = re.compile(r"template|compiled|instruction|criteria|prompt|schema|guidance", re.I)
OUTBOUND = re.compile(r"outbound|campaign|follow[- ]?up|feedback|reminder|no[- ]show|chat response|"
                      r"upcoming appointment", re.I)


def card_name(title: str) -> str:
    """'## **Scenario 3:** "Make a Large Reservation"' -> 'make a large reservation'."""
    t = re.sub(r"[#*`\"']", "", title).strip().lower()
    t = re.sub(r"^scenario\s*[\w.]+\s*:\s*", "", t)
    return re.sub(r"\s+procedure$", "", t).strip()


def named_in_body(target_idn: str, body: str) -> bool:
    """Does a card's text send the conversation to this card (by IDN or by its readable name)?"""
    text = (body or "").lower()
    if not text:
        return True  # no text to judge by: treat the link as live
    words = re.sub(r"^(?:scenario|procedure|intent)_(?:[a-z]+_)?", "", target_idn.lower()).replace("_", " ")
    return target_idn.lower() in text or (len(words) > 4 and words in text)


def languages(e: Export) -> list[str]:
    """Primary language first, then the secondary ones; empty lists ("[]") ignored."""
    primary = [v for v in (e.value(i).strip() for i in LANGUAGE_ATTRS) if v and v not in ("[]", "null")][:1]
    raw = e.value("project_representative_agent_secondary_languages").strip()
    try:
        secondary = [str(x) for x in json.loads(raw)] if raw.startswith("[") else [raw] if raw else []
    except ValueError:
        secondary = [s.strip() for s in raw.strip("[]").split(",") if s.strip()]
    return primary + [s for s in secondary if s and s not in primary]


def digits(value: str) -> set[str]:
    """Phone numbers in a value, as their last 10 digits (enough to compare, not to dial)."""
    found = set()
    for raw in re.findall(r"\+?\d[\d ().-]{6,}\d", value or ""):
        d = re.sub(r"\D", "", raw)
        if len(d) >= 7:
            found.add(d[-10:])
    return found


def public_text_attrs(export: Export):
    """Attributes a person filled in: not private/compiled, not secret-like, readable text."""
    for idn, attr in export.attributes.items():
        if "_private_" in idn or SECRET_IDN.search(idn) or attr.get("unreadable"):
            continue
        if "json" in attr.get("value_type", "").lower():
            continue
        value = attr.get("value")
        if isinstance(value, str) and value.strip():
            yield idn, value


class Report:
    def __init__(self):
        self.findings: list[dict] = []

    def add(self, rule: str, severity: str, title: str, detail: str, where: list[str] | str, fix: str):
        self.findings.append({
            "id": f"S-{len(self.findings) + 1:03d}", "rule": rule, "severity": severity,
            "source": "rule", "title": title, "detail": detail,
            "where": [where] if isinstance(where, str) else where, "fix": fix,
        })


# ---------------------------------------------------------------- rules

def check_safety(e: Export, r: Report) -> None:
    if e.flag("project_attributes_setting_test_mode"):
        r.add("test-mode-on", "major", "Test mode is on for the whole account",
              "Every caller on every channel gets simulated bookings, orders, transfers, SMS and "
              "e-mails where the integration supports it: a real customer can hear \"you are booked\" "
              "while nothing is booked.",
              "project_attributes_setting_test_mode",
              "If the account takes real calls, switch it off and add only the testers' numbers to "
              "project_attributes_setting_test_mode_phone_numbers (AGENTS.md rule 10).")

    own = set().union(*(digits(e.value(i)) for i in PHONE_ATTRS_SELF))
    loops = [i for i in PHONE_ATTRS_TRANSFER if digits(e.value(i)) & own]
    if loops:
        r.add("transfer-loop", "critical", "A transfer number points back to the agent",
              "A transfer or escalation number equals the business's public number or the agent's own "
              "number: the transferred call comes back to the agent and loops.",
              loops, "Set a line where a person answers. Never the public number that forwards to the "
              "agent, never the AI phone number.")

    transfer_on = e.flag("project_attributes_setting_transfer_call_enabled")
    numbers = [i for i in PHONE_ATTRS_TRANSFER[:2] if digits(e.value(i))]
    if transfer_on and not numbers and not digits(e.value(PHONE_ATTRS_TRANSFER[2])):
        r.add("transfer-without-number", "critical", "Transfers are on, but there is no number to transfer to",
              "Call transfer is enabled and neither escalation number nor a per-scenario transfer number "
              "holds a phone number.", PHONE_ATTRS_TRANSFER + ["project_attributes_setting_transfer_call_enabled"],
              "Fill the working-hours and non-working-hours escalation numbers, or switch transfers off and "
              "use message-taking.")
    elif transfer_on and len(numbers) == 1:
        missing = [i for i in PHONE_ATTRS_TRANSFER[:2] if i not in numbers]
        r.add("transfer-one-period", "minor", "Only one of the two escalation numbers is set",
              "Transfers are on and only one of the working-hours / non-working-hours escalation numbers "
              "holds a number: callers in the other period cannot be transferred.", missing,
              "Fill the missing number if transfers are expected in that period; otherwise note it as "
              "intended in the build notes.")
    if transfer_on and not e.value("project_attributes_setting_transfer_call_criteria").strip():
        r.add("transfer-without-criteria", "minor", "Transfers are on, but no rule says when to transfer",
              "project_attributes_setting_transfer_call_criteria is empty.",
              "project_attributes_setting_transfer_call_criteria",
              "Describe when the agent transfers (who asks, which topics, which hours).")


def check_completeness(e: Export, r: Report) -> None:
    for idn, label in REQUIRED.items():
        if idn in e.attributes and not e.value(idn).strip():
            r.add("required-empty", "major", f"The {label} is empty", f"{idn} has no value.", idn,
                  f"Fill the {label} from the requirements.")
    if not any(e.value(i).strip() for i in LANGUAGE_ATTRS if i in e.attributes) and \
            any(i in e.attributes for i in LANGUAGE_ATTRS):
        r.add("required-empty", "major", "The agent's language is empty",
              "Neither primary language attribute holds a value.",
              [i for i in LANGUAGE_ATTRS if i in e.attributes], "Set the primary language.")

    tz = e.value("project_business_time_zone").strip()
    if tz:
        try:
            from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
            try:
                ZoneInfo(tz)
            except (ZoneInfoNotFoundError, ValueError):
                r.add("time-zone-unknown", "major", "The time zone is not a known time zone name",
                      "project_business_time_zone does not name an IANA time zone (for example "
                      "America/New_York): working hours may be applied in the wrong zone.",
                      "project_business_time_zone", "Use the IANA name of the business's time zone.")
        except ImportError:
            pass

    hits: dict[str, list[str]] = {}
    for idn, value in public_text_attrs(e):
        if TEMPLATE_ATTR.search(idn):
            continue  # templates and instructions use [VARIABLES] on purpose
        for label, pattern in PLACEHOLDER_PATTERNS:
            if pattern.search(value):
                hits.setdefault(label, []).append(idn)
    for label, idns in hits.items():
        r.add("placeholder-left", "major", f"Customer-facing text still holds {label}",
              f"{len(idns)} attribute(s) hold text that looks unfinished; the agent may say it to a caller.",
              sorted(idns), "Replace the placeholder with the business's real value, or remove it.")

    insecure = [idn for idn, value in public_text_attrs(e)
                if not idn.startswith("agent_creator_")  # where the agent was built from, not sent to callers
                and re.search(r"\bhttp://(?!localhost)", value)]
    if insecure:
        r.add("insecure-link", "minor", "A link uses http:// instead of https://",
              "Links sent to callers by SMS or chat should use https.", sorted(insecure),
              "Change the link to https:// (check that it opens).")

    scenario_titles = [i.title for i in canvas_items(e) or [] if i.kind == "scenarios"]
    via_link = [t for t in scenario_titles if re.search(r"via (?:website )?link", t, re.I)]
    link_attrs = [i for i in e.attributes if LINK_URL_ATTR.search(i)]
    if via_link and link_attrs and not any(e.value(i).strip() for i in link_attrs):
        r.add("link-scenario-without-link", "major", "A \"via Link\" scenario is active, but no link is set",
              f"The canvas has {len(via_link)} scenario(s) that send a link, and every booking / "
              "order / reservation link attribute is empty: the agent has nothing to send.",
              link_attrs, "Fill the link attribute, or remove the scenario from the canvas.")

    faq = e.value("project_attributes_faq").strip()
    if "project_attributes_faq" in e.attributes and not faq and not e.akb_files:
        r.add("no-knowledge", "minor", "The agent has no FAQ and no knowledge base articles",
              "Questions beyond the settings (parking, policies, prices) will get no answer.",
              "project_attributes_faq", "Add the business's FAQ (docs/06-knowledge.md).")

    unreadable = sorted(i for i, a in e.attributes.items() if a.get("unreadable"))
    if unreadable:
        r.add("export-unreadable", "info", "Some attributes could not be read from the export",
              f"{len(unreadable)} attribute(s) are not valid YAML in the export file; the checks above "
              "skipped them.", unreadable, "Read them on the platform if a check depends on them.")


def check_canvas(e: Export, r: Report, profile: dict) -> None:
    items = canvas_items(e)
    if items is None:
        r.add("no-canvas", "info", "No Workflow Builder canvas in the export",
              f"{CANVAS_IDN} is empty or unreadable: the conversation logic cannot be checked statically.",
              CANVAS_IDN, "Check that the agent was created with the Workflow Builder; otherwise skip.")
        return
    # A mention names a card by its own IDN or by the library card it came from (origin_idn).
    alias = {}
    for i in items:
        alias[(i.kind, i.idn)] = (i.kind, i.idn)
        if i.origin_idn:
            alias.setdefault((i.kind, i.origin_idn), (i.kind, i.idn))
    index = set(alias)
    reached: Counter = Counter()
    missing, stale, duplicates = [], [], []
    for item in items:
        seen = set()
        for m in item.mentions:
            key = (str(m.get("type")), str(m.get("item_idn")))
            edge = (*key, m.get("relation", "step"), m.get("intent_id", ""))
            if edge in seen:
                duplicates.append(f"{item.kind}:{item.title or item.idn}")
            seen.add(edge)
            if key not in index:
                place = f"{item.kind}:{item.title or item.idn} -> {key[0]}:{key[1]}"
                (missing if named_in_body(key[1], item.body) else stale).append(place)
            else:
                reached[alias[key]] += 1
    if stale:
        r.add("canvas-stale-link", "minor", "A canvas item keeps a link to a card that is gone",
              "The link is left in the card's metadata only; its text does not send the conversation there, "
              "so callers are not affected. It can confuse the next edit.", stale,
              "Remove the old link in the Workflow Builder, or add the card back if it is still wanted.")
    if missing:
        r.add("canvas-missing-target", "critical", "A canvas item points to something that does not exist",
              "An intent, scenario or procedure names a scenario or procedure that is not on the canvas: "
              "the conversation breaks when it gets there.", missing,
              "In the Workflow Builder, point it to an existing card or add the missing card "
              "(skill adjust-scenarios).")
    if duplicates:
        r.add("canvas-duplicate-link", "minor", "A canvas item names the same target twice",
              "Duplicate links make the compiled instructions longer and less stable.", sorted(set(duplicates)),
              "Remove the duplicate link in the Workflow Builder.")
    # Cards are also reached by name from another card's text ("follow the X procedure"), and
    # outbound / follow-up scenarios are started by a campaign, not by an intent.
    bodies = [(i.idn, i.body.lower()) for i in items]

    def named_elsewhere(card) -> bool:
        name = card_name(card.title)
        return len(name) >= 6 and any(name in body for idn, body in bodies if idn != card.idn)

    orphans = [f"{i.kind}:{i.title or i.idn}" for i in items
               if i.kind in ("scenarios", "procedures") and not reached[(i.kind, i.idn)]
               and not OUTBOUND.search(i.title) and not named_elsewhere(i)]
    if orphans:
        r.add("canvas-unreachable", "major", "A scenario or procedure is never reached",
              "No intent, scenario or procedure leads to it: callers can never get there, or it is a "
              "leftover the agent does not need.", orphans,
              "Connect it to the intent that should start it, or remove it.")
    titles = Counter((i.kind, i.title.strip().lower()) for i in items if i.title.strip())
    same = [f"{k[0]}:{named_title}" for k, n in titles.items() if n > 1
            for named_title in [k[1]]]
    if same:
        r.add("canvas-duplicate-title", "minor", "Two canvas cards have the same title",
              "The agent and the person editing it cannot tell them apart.", same,
              "Rename or merge the cards.")
    intents_without = [i.title or i.idn for i in items if i.kind == "intent_types" and not i.mentions
                       and not re.search(r"\b(?:spam|test|other|finish|goodbye)\b", i.title, re.I)]
    if intents_without:
        r.add("intent-without-target", "info", "An intent type starts no scenario or procedure",
              "Its card names no scenario or procedure. That is fine for intents answered from the "
              "instructions alone; check the ones that should start a flow.", intents_without,
              "Link the intent to its scenario if it should start one.")
    profile["canvas"] = {
        "scenarios": [{"title": i.title, "from_library": i.from_library} for i in items if i.kind == "scenarios"],
        "procedures": [{"title": i.title, "from_library": i.from_library} for i in items if i.kind == "procedures"],
        "intents": [{"title": i.title, "from_library": i.from_library} for i in items if i.kind == "intent_types"],
        "custom_cards": sum(1 for i in items if i.from_library is False),
    }


def check_projects(e: Export, r: Report, profile: dict, lint: bool, workdir: Path) -> None:
    customized = [p for p in e.projects.values() if p.auto_update is False]
    custom = [p for p in e.projects.values() if p.idn.lower() not in STOCK_PROJECTS and p.layout != "registry-link"]
    profile["projects"] = [{"idn": p.idn, "layout": p.layout, "auto_update": p.auto_update,
                            "version": p.version, "scripts": len(p.scripts)} for p in e.projects.values()]
    if customized:
        r.add("auto-update-off", "major", "Automatic updates are off for a project",
              "A project's code was changed on the account and its automatic updates are off: Newo fixes "
              "no longer reach it, and the change is lost on the next update.",
              [p.idn for p in customized], "Follow docs/04-naf-change-policy.md: keep the change as a "
              "setting or a separate project where possible.")
    if custom:
        r.add("custom-project", "info", "The agent runs its own project(s)",
              "Custom code (an integration or module) is not covered by the standard test cases: the test "
              "plan needs cases for it.", [p.idn for p in custom],
              "Add acceptance criteria and cases for what the project does (skill plan-tests).")
    if not lint:
        return
    targets = customized + [p for p in custom if p not in customized]
    paths = [str(s) for p in targets for s in p.scripts if s.suffix in (".nsl", ".nslg", ".guidance", ".jinja")]
    if not paths:
        return
    newo = shutil.which("newo")
    if not newo:
        r.add("lint-skipped", "info", "The code lint did not run", "The newo CLI is not installed.", [],
              "Install it (npm i -g newo) and run the check again with --lint.")
        return
    try:
        cp = subprocess.run([newo, "lint", *paths, "--reporter", "json"], capture_output=True, text=True,
                            timeout=600, cwd=workdir, encoding="utf-8", errors="replace")
        data = json.loads(cp.stdout or "{}")
    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError) as error:
        r.add("lint-skipped", "info", "The code lint did not finish", type(error).__name__, [],
              "Run `newo lint` on the project folder by hand.")
        return
    issues = data.get("diagnostics") or data.get("results") or data.get("issues") or []
    by_rule: Counter = Counter()
    where: dict[str, set] = {}
    for d in issues if isinstance(issues, list) else []:
        sev = str(d.get("severity", "")).lower()
        key = (str(d.get("rule") or d.get("code") or "?"), "major" if sev.startswith("err") else "minor")
        by_rule[key] += 1
        f = str(d.get("file") or d.get("path") or "")
        where.setdefault(key[0], set()).add(Path(f).name if f else "?")
    for (rule, sev), n in by_rule.most_common():
        r.add("lint", sev, f"Code lint: {rule}", f"{n} occurrence(s) in custom or customized project code.",
              sorted(where.get(rule, []))[:20], "Fix in the project's code, or ask the project's owner.")


def build_profile(e: Export) -> dict:
    raw_industry = e.value("project_business_industry").strip()
    return {
        "export": {"kind": e.kind, "name": e.name},
        "industry_raw": raw_industry,
        "industry": INDUSTRY_MAP.get(raw_industry, ""),
        "time_zone_set": bool(e.value("project_business_time_zone").strip()),
        "languages": languages(e),
        "flags": {
            "test_mode": e.flag("project_attributes_setting_test_mode"),
            "test_mode_phone_numbers": len(digits(e.value("project_attributes_setting_test_mode_phone_numbers"))),
            "transfer_enabled": e.flag("project_attributes_setting_transfer_call_enabled"),
            "booking_enabled": e.flag("project_attributes_setting_booking_enabled"),
            "cancellation_enabled": e.flag("project_attributes_setting_booking_cancellation_enabled"),
            "sms_send_enabled": e.flag("project_attributes_setting_sms_send_information_enabled"),
            "session_report_enabled": e.flag("project_attributes_setting_session_ended_report_enabled"),
        },
        "booking_type": e.value("project_attributes_setting_booking_type").strip(),
        "link_attributes_filled": sorted(i for i in e.attributes if LINK_URL_ATTR.search(i) and e.value(i).strip()),
        "knowledge": {"faq_chars": len(e.value("project_attributes_faq")), "akb_files": len(e.akb_files)},
    }


def main() -> int:
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--export", type=Path, required=True, help="newo export ZIP or newo pull folder")
    ap.add_argument("--out", type=Path, required=True, help="folder for the results, e.g. work/<agent>/testing")
    ap.add_argument("--lint", action="store_true", help="also run newo lint on custom project code")
    ap.add_argument("--keep-unpacked", action="store_true", help="keep the unpacked ZIP under --out")
    a = ap.parse_args()
    private_dir(a.out)  # the unpacked export holds secrets: never in a tracked folder
    a.out.mkdir(parents=True, exist_ok=True)
    unpacked = a.out / "export"
    try:
        export = open_export(a.export, a.out)
    except Exception as error:  # noqa: BLE001 - whatever failed, no unpacked secrets stay behind
        if a.export.is_file():
            shutil.rmtree(unpacked, ignore_errors=True)
        print(f"cannot read the export: {error}", file=sys.stderr)
        return 2
    report = Report()
    try:
        profile = build_profile(export)
        check_safety(export, report)
        check_completeness(export, report)
        check_canvas(export, report, profile)
        check_projects(export, report, profile, a.lint, a.out)
    finally:
        if export.kind == "zip" and not a.keep_unpacked:
            shutil.rmtree(export.root, ignore_errors=True)
    if not profile["industry"]:
        report.add("industry-unknown", "info", "The industry does not match a test library folder",
                   "project_business_industry has no folder in test-library/industries; the test plan "
                   "will ask which industry's cases to use (fallback: general).", "project_business_industry",
                   "Pick the closest industry when the plan asks.")
    report.findings.sort(key=lambda f: (SEVERITIES.index(f["severity"]), f["rule"]))
    for n, f in enumerate(report.findings, 1):
        f["id"] = f"S-{n:03d}"
    summary = {s: sum(1 for f in report.findings if f["severity"] == s) for s in SEVERITIES}
    write_json(a.out / "static-findings.json", {
        "format": "adk-static-findings/1", "created": now(), "export": profile["export"],
        "summary": summary, "findings": report.findings})
    write_json(a.out / "agent-profile.json", {"format": "adk-agent-profile/1", "created": now(), **profile})
    print(f"static check: {len(report.findings)} finding(s): " + ", ".join(f"{v} {k}" for k, v in summary.items()))
    for f in report.findings:
        print(f"  {f['id']} [{f['severity']}] {f['title']} ({len(f['where'])} place(s))")
    print(f"written: {a.out / 'static-findings.json'}, {a.out / 'agent-profile.json'}")
    return 1 if summary["critical"] else 0


if __name__ == "__main__":
    sys.exit(main())

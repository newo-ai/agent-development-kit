#!/usr/bin/env python3
"""Render a test run as one self-contained HTML page (and a Markdown copy) anyone can open.

    python scripts/testing/render_report.py --agent-dir work/<agent> [--run <run id>]

Reads the run's results.json, the test plan and the static findings from <agent-dir>/testing/.
Writes, next to results.json:
  report.html  one file, no internet needed, no external scripts or fonts: open it in any browser,
               attach it to an e-mail, or print it to PDF. Filters work in the browser.
  report.md    the same content as text, for a review or a ticket.
The report holds no transcripts and no caller data: titles, verdicts, one-sentence summaries,
session IDs and attribute IDNs only.
"""
from __future__ import annotations

import argparse
import html
import sys
import yaml
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_yaml, read_json, stdout_utf8  # noqa: E402

PRIORITIES = ["P0", "P1", "P2", "P3"]
STATUS_ORDER = ["fail", "blocked", "needs-call", "not-run", "skipped", "pass"]
STATUS_LABEL = {"pass": "Pass", "fail": "Fail", "blocked": "Blocked", "skipped": "Skipped",
                "needs-call": "Needs a call", "not-run": "Not run"}
SEV_ORDER = ["critical", "major", "minor", "info"]
PRIORITY_LABEL = {"P0": "P0 · must pass", "P1": "P1 · important", "P2": "P2 · regression", "P3": "P3 · low"}


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def open_skip(item: dict) -> bool:
    return item.get("status") == "skipped" and (
        item.get("skip_reason") == "real-action" or
        ("skip_reason" not in item and item.get("summary") ==
         "Real action: needs test mode on or a confirmed test account.") or
        ((item.get("priority") in ("P0", "P1") or item.get("plan_severity") == "critical")
         and not str(item.get("summary") or "").strip()))


def verdict(run: dict, findings: list[dict]) -> tuple[str, str, list[str]]:
    """Decide readiness from every planned item and the configuration findings."""
    items = run["items"]
    reasons = []
    omitted = max(0, (run.get("plan") or {}).get("items_total", len(items)) - len(items))
    if omitted:
        reasons.append(f"{omitted} planned item(s) left out of this run")
    for status in ("not-run", "needs-call", "blocked"):
        count = sum(i.get("status") == status for i in items)
        if count:
            reasons.append(f"{count} item(s) {STATUS_LABEL[status].lower()}")
    skipped = sum(open_skip(i) for i in items)
    if skipped:
        reasons.append(f"{skipped} skipped item(s) still open")
    unfinished = sum(i.get("status") not in STATUS_ORDER for i in items)
    if unfinished:
        reasons.append(f"{unfinished} item(s) without a final status")
    important = sum(i.get("priority") in ("P0", "P1") and i.get("status") == "fail" for i in items)
    if important:
        reasons.append(f"{important} P0 or P1 item(s) failed")
    critical = sum(i.get("status") == "fail" and i.get("severity") == "critical" for i in items)
    if critical:
        reasons.append(f"{critical} critical failure(s)")
    static = sum(f.get("severity") == "critical" for f in findings)
    if static:
        reasons.append(f"{static} critical static finding(s) in the configuration")
    if reasons:
        return "not-ready", "Not ready for the customer's acceptance test", reasons
    failures = sum(i.get("status") == "fail" for i in items)
    notes = [f"{failures} lower-priority failure(s) to fix or accept as known limitations"] if failures else []
    return "ready", "Ready for the customer's acceptance test", notes or ["all required items passed or were skipped"]


def trial_count(item: dict) -> str:
    trials = item.get("trials") or []
    if not trials:
        return ""
    required = 3 if item.get("plan_severity") == "critical" or item.get("priority") == "P0" else 1
    passed = sum(t.get("status") == "pass" and t.get("trial", 0) <= required for t in trials)
    return f"{passed}/{required} trials"


def test_mode(run: dict) -> str:
    value = run.get("test_mode")
    return value if value in ("off", "on", "phones") else "unknown"


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1b1f24;--muted:#5d6670;--line:#e3e6ea;--accent:#3b5bdb;
--pass:#2f9e44;--fail:#e03131;--blocked:#e8590c;--call:#7048e8;--skip:#868e96;--notrun:#adb5bd;
--crit:#c92a2a;--major:#e8590c;--minor:#f08c00;--info:#1c7ed6;--chip:#eef1f4}
@media (prefers-color-scheme:dark){:root{--bg:#121417;--card:#1b1e22;--ink:#e9ecef;--muted:#9aa4ae;
--line:#2c3137;--chip:#262a30;--accent:#748ffc}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 12px}
.meta{color:var(--muted);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:12px 0}
.verdict{border-left:6px solid var(--muted)}.verdict.ready{border-left-color:var(--pass)}
.verdict.not-ready{border-left-color:var(--fail)}.verdict.incomplete{border-left-color:var(--blocked)}
.verdict b{font-size:20px;display:block;margin-bottom:4px}.verdict ul{margin:6px 0 0;padding-left:20px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}
.tile .n{font-size:28px;font-weight:700;line-height:1.1}.tile .l{color:var(--muted);font-size:13px}
.bar{display:flex;height:14px;border-radius:7px;overflow:hidden;background:var(--chip);margin:6px 0 2px}
.bar span{display:block;height:100%}
.row{display:grid;grid-template-columns:150px 1fr 140px;gap:12px;align-items:center;margin:8px 0}
.row .c{color:var(--muted);font-size:13px;text-align:right}
.s-pass{background:var(--pass)}.s-fail{background:var(--fail)}.s-blocked{background:var(--blocked)}
.s-needs-call{background:var(--call)}.s-skipped{background:var(--skip)}.s-not-run{background:var(--notrun)}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:13px;color:var(--muted)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:600;color:#fff;white-space:nowrap}
.sev-critical{background:var(--crit)}.sev-major{background:var(--major)}.sev-minor{background:var(--minor)}
.sev-info{background:var(--info)}.chip{background:var(--chip);color:var(--ink);font-weight:500}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.03em}
.fail-card h3{margin:0 0 6px;font-size:15px}.ea{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:8px}
.ea div{background:var(--chip);border-radius:8px;padding:8px 10px}.ea small{display:block;color:var(--muted);font-size:12px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}
.filters select,.filters input{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}
.filters input{flex:1;min-width:160px}code{font-size:12px;background:var(--chip);padding:1px 5px;border-radius:4px;word-break:break-all}
.muted{color:var(--muted)}.wrap{overflow-x:auto}
footer{margin-top:32px;color:var(--muted);font-size:12px}
@media (max-width:640px){.row{grid-template-columns:1fr}.row .c{text-align:left}.ea{grid-template-columns:1fr}}
@media print{body{background:#fff}.filters{display:none}.card,.tile{break-inside:avoid}}
"""

JS = """
(function(){var f={s:'',p:'',r:'',q:''};var rows=[].slice.call(document.querySelectorAll('#items tbody tr'));
function apply(){var n=0;rows.forEach(function(tr){var ok=(!f.s||tr.dataset.s===f.s)&&(!f.p||tr.dataset.p===f.p)
&&(!f.r||tr.dataset.r===f.r)&&(!f.q||tr.textContent.toLowerCase().indexOf(f.q)>=0);tr.style.display=ok?'':'none';if(ok)n++});
document.getElementById('shown').textContent=n+' of '+rows.length+' shown'}
['s','p','r','q'].forEach(function(k){var el=document.getElementById('f-'+k);el.addEventListener('input',function(){
f[k]=k==='q'?el.value.trim().toLowerCase():el.value;apply()})});apply()})();
"""


def bar(counter: Counter, total: int) -> str:
    if not total:
        return '<div class="bar"></div>'
    parts = "".join(f'<span class="s-{s}" style="width:{counter[s] * 100 / total:.2f}%" '
                    f'title="{esc(STATUS_LABEL[s])}: {counter[s]}"></span>'
                    for s in ["pass", "fail", "blocked", "needs-call", "skipped", "not-run"] if counter[s])
    return f'<div class="bar">{parts}</div>'


def read_fix_log(path: Path, run_id: str) -> list[dict] | None:
    """Return the selected run's validated cycle history, or ignore a malformed log."""
    try:
        data = load_yaml(path)
        if not isinstance(data, dict) or data.get("format") != "adk-fix-log/1":
            return None
        cycles = data.get("cycles") if "cycles" in data else [data]
        if not isinstance(cycles, list):
            return None
        selected = None
        matches = 0
        for cycle in cycles:
            if not isinstance(cycle, dict) or not isinstance(cycle.get("baseline_run"), str):
                return None
            iterations = cycle.get("iterations")
            if not isinstance(iterations, list):
                return None
            cutoff = 0 if cycle["baseline_run"] == run_id else None
            for index, item in enumerate(iterations):
                if (not isinstance(item, dict) or type(item.get("n")) is not int
                        or not 1 <= item["n"] <= 1000):
                    return None
                if not all(isinstance(item.get(k), str) for k in ("run", "verdict")):
                    return None
                if item["verdict"] not in ("REGRESSED", "FULLY_GREEN", "BLOCKED", "IMPROVED", "UNCHANGED"):
                    return None
                changes = item.get("changes")
                if not isinstance(changes, list) or not all(
                    isinstance(c, dict) and all(isinstance(c.get(k), str) for k in ("where", "summary"))
                    for c in changes
                ):
                    return None
                if item["run"] == run_id:
                    if cutoff is not None:
                        return None
                    cutoff = index + 1
            if cutoff is not None:
                matches += 1
                selected = iterations[:cutoff]
        return selected if matches == 1 else None
    except (OSError, UnicodeError, yaml.YAMLError, ValueError, TypeError, RecursionError):
        return None


def md_cell(value) -> str:
    return html.escape(str(value), quote=True).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def render_html(run: dict, plan: dict, static: dict | None, profile: dict, iterations: list[dict] | None = None) -> str:
    items = run["items"]
    findings = (static or {}).get("findings") or []
    state, headline, reasons = verdict(run, findings)
    c = Counter(i["status"] for i in items)
    executed = c["pass"] + c["fail"]
    rate = f"{c['pass'] * 100 / executed:.0f}%" if executed else "–"
    out = [f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
           f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
           f"<title>Test report: {esc(run['agent'])}</title><style>{CSS}</style></head><body><main>"]
    out.append(f"<h1>Test report: {esc(run['agent'])}</h1><div class='meta'>Industry: {esc(run.get('industry'))}"
               f" · Run {esc(run['run_id'])} · {esc(run.get('environment'))} · started {esc(run.get('started'))}"
               f" · finished {esc(run.get('finished') or 'not finished')}</div>")
    out.append(f"<div class='card verdict {state}'><b>{esc(headline)}</b>"
               f"<ul>{''.join(f'<li>{esc(r)}</li>' for r in reasons)}</ul>"
               "<div class='meta' style='margin-top:8px'>Rule: planned items must be recorded; "
               "P0, P1 and critical items must pass or be skipped by the partner with a reason; "
               "skips made by the script stay open.</div></div>")
    out.append(f"<div class='card'>Test mode: {esc(test_mode(run))}</div>")
    tiles = [("Pass rate", rate, "of items run"), *[(STATUS_LABEL[s], c[s], "") for s in
             ["pass", "fail", "blocked", "needs-call", "skipped", "not-run"]],
             ("Config findings", len(findings), "static check")]
    out.append("<div class='tiles'>" + "".join(
        f"<div class='tile'><div class='n'>{esc(n)}</div><div class='l'>{esc(l)}"
        f"{(' · ' + esc(sub)) if sub else ''}</div></div>" for l, n, sub in tiles) + "</div>")

    out.append("<h2>By priority</h2><div class='card'>")
    for p in PRIORITIES:
        sub = [i for i in items if i["priority"] == p]
        if not sub:
            continue
        pc = Counter(i["status"] for i in sub)
        out.append(f"<div class='row'><div>{esc(PRIORITY_LABEL[p])}</div>{bar(pc, len(sub))}"
                   f"<div class='c'>{pc['pass']}/{len(sub)} pass · {pc['fail']} fail</div></div>")
    out.append("<div class='legend'>" + "".join(f"<span><i class='s-{s}'></i>{esc(STATUS_LABEL[s])}</span>"
               for s in ["pass", "fail", "blocked", "needs-call", "skipped", "not-run"]) + "</div></div>")

    fails = sorted((i for i in items if i["status"] == "fail"),
                   key=lambda i: (PRIORITIES.index(i["priority"]), SEV_ORDER.index(i.get("severity") or "minor")))
    out.append(f"<h2>Failures ({len(fails)})</h2>")
    if not fails:
        out.append("<div class='card muted'>No failures.</div>")
    for i in fails:
        sessions = " ".join(f"<code>{esc(s)}</code>" for s in i.get("sessions") or [])
        out.append(f"<div class='card fail-card'><h3><span class='pill sev-{esc(i.get('severity') or 'major')}'>"
                   f"{esc(i.get('severity') or 'major')}</span> <span class='pill chip'>{esc(i['priority'])}</span> "
                   f"{esc(i['id'])} · {esc(i['title'])}</h3><div class='muted'>{esc(i.get('summary'))}</div>"
                   f"<div class='ea'><div><small>Expected</small>{esc(i.get('expected'))}</div>"
                   f"<div><small>Actual</small>{esc(i.get('actual'))}</div></div>"
                   f"{'<div class=meta style=margin-top:8px>Sessions: ' + sessions + '</div>' if sessions else ''}</div>")

    out.append(f"<h2>Configuration findings ({len(findings)})</h2>")
    if static is None:
        out.append("<div class='card muted'>The static check did not run for this agent.</div>")
    elif not findings:
        out.append("<div class='card muted'>No findings.</div>")
    else:
        out.append("<div class='card wrap'><table><thead><tr><th>Severity</th><th>Finding</th><th>Where</th>"
                   "<th>What to do</th></tr></thead><tbody>")
        for f in findings:
            where = ", ".join(f.get("where") or [])
            out.append(f"<tr><td><span class='pill sev-{esc(f['severity'])}'>{esc(f['severity'])}</span></td>"
                       f"<td><b>{esc(f['title'])}</b><div class='muted'>{esc(f.get('detail'))}</div>"
                       f"<div class='meta'>{esc(f.get('id'))} · {esc(f.get('source', 'rule'))}</div></td>"
                       f"<td><code>{esc(where[:400])}</code></td><td>{esc(f.get('fix'))}</td></tr>")
        out.append("</tbody></table></div>")

    open_items = [i for i in items if i["status"] in ("needs-call", "not-run", "blocked") or open_skip(i)]
    out.append(f"<h2>Still open ({len(open_items)})</h2><div class='card'>"
               "<p class='muted' style='margin-top:0'>Items that need a phone call wait for a person to call, or for "
               "Assessor support (automated test calls), which the ADK does not run yet. Blocked items could "
               "not run: fix the cause and run them again. Action items skipped by the script stay open "
               "until run with test mode on or a test account, or skipped by the partner with a reason.</p>")
    if open_items:
        out.append("<div class='wrap'><table><thead><tr><th>Key</th><th>Item</th><th>Priority</th><th>Status</th>"
                   "<th>Assessor</th></tr></thead><tbody>")
        for i in sorted(open_items, key=lambda i: (PRIORITIES.index(i["priority"]), i["key"])):
            out.append(f"<tr><td>{esc(i['key'])}</td><td>{esc(i['id'])} · {esc(i['title'])}</td>"
                       f"<td>{esc(i['priority'])}</td><td>{esc(STATUS_LABEL[i['status']])}</td>"
                       f"<td>{'planned' if i.get('assessor') == 'planned' else '–'}</td></tr>")
        out.append("</tbody></table></div>")
    out.append("</div>")

    groups = plan.get("groups") or []
    if groups:
        out.append("<h2>Coverage by scenario group</h2><div class='card wrap'><table><thead><tr><th>Group</th>"
                   "<th>In plan</th><th>Why</th><th>Result</th></tr></thead><tbody>")
        for g in groups:
            gi = [i for i in items if i["group"] == g["id"] and i["source"] == "library"]
            gc = Counter(i["status"] for i in gi)
            result = f"{gc['pass']}/{len(gi)} pass, {gc['fail']} fail" if gi else "–"
            out.append(f"<tr><td>{esc(g['title'])}</td><td>{'yes' if g['included'] else 'no'}</td>"
                       f"<td class='muted'>{esc(g['reason'])}</td><td>{esc(result)}</td></tr>")
        crit = [i for i in items if i["source"] == "criterion"]
        if crit:
            cc = Counter(i["status"] for i in crit)
            out.append(f"<tr><td>Acceptance criteria</td><td>yes</td><td class='muted'>from "
                       f"acceptance-criteria.yaml</td><td>{cc['pass']}/{len(crit)} pass, {cc['fail']} fail</td></tr>")
        out.append("</tbody></table></div>")

    if iterations is not None:
        out.append("<h2>Iterations</h2><div class='card wrap'><table><thead><tr>"
                   "<th>Iteration</th><th>Run</th><th>Verdict</th><th>Changes</th>"
                   "<th>Where and summary</th></tr></thead><tbody>")
        for iteration in iterations:
            changes = iteration["changes"]
            details = "<br>".join(f"{esc(c['where'])}: {esc(c['summary'])}" for c in changes)
            out.append(f"<tr><td>{iteration['n']}</td><td>{esc(iteration['run'])}</td>"
                       f"<td>{esc(iteration['verdict'])}</td><td>{len(changes)}</td><td>{details}</td></tr>")
        out.append("</tbody></table></div>")

    out.append(f"<h2>All items ({len(items)})</h2><div class='card'><div class='filters'>"
               "<select id='f-s'><option value=''>All statuses</option>" +
               "".join(f"<option value='{s}'>{STATUS_LABEL[s]}</option>" for s in STATUS_ORDER) + "</select>"
               "<select id='f-p'><option value=''>All priorities</option>" +
               "".join(f"<option>{p}</option>" for p in PRIORITIES) + "</select>"
               "<select id='f-r'><option value=''>All runners</option><option>sandbox</option><option>call</option>"
               "<option>system</option></select><input id='f-q' type='search' placeholder='Search id or title'>"
               "<span id='shown' class='meta' style='align-self:center'></span></div><div class='wrap'>"
               "<table id='items'><thead><tr><th>Key</th><th>Item</th><th>Priority</th><th>Runner</th>"
               "<th>Status</th><th>Summary</th></tr></thead><tbody>")
    for i in sorted(items, key=lambda i: (PRIORITIES.index(i["priority"]), STATUS_ORDER.index(i["status"]), i["key"])):
        out.append(f"<tr data-s='{esc(i['status'])}' data-p='{esc(i['priority'])}' data-r='{esc(i['runner'])}'>"
                   f"<td>{esc(i['key'])}</td><td><b>{esc(i['id'])}</b> {esc(i['title'])}"
                   f"<div class='meta'>{esc(i['source'])} · {esc(i['group'])} · {esc(i.get('when'))}</div></td>"
                   f"<td>{esc(i['priority'])}</td><td>{esc(i['runner'])}</td>"
                   f"<td><span class='pill s-{esc(i['status'])}'>{esc(STATUS_LABEL[i['status']])}</span></td>"
                   f"<td class='muted'>{esc(i.get('summary'))} {esc(trial_count(i))}</td></tr>")
    out.append("</tbody></table></div></div>")
    out.append(f"<footer>Made by scripts/testing/render_report.py from {esc(run['run_id'])}/results.json, "
               f"testing/test-plan.yaml{', testing/static-findings.json' if static is not None else ''}. "
               "No transcripts are included; summaries are written to hold no caller data. Test cases: "
               "test-library/ of the Newo Agent "
               f"Development Kit.</footer></main><script>{JS}</script></body></html>")
    return "".join(out)


def render_md(run: dict, plan: dict, static: dict | None, iterations: list[dict] | None = None) -> str:
    items = run["items"]
    findings = (static or {}).get("findings") or []
    state, headline, reasons = verdict(run, findings)
    c = Counter(i["status"] for i in items)
    lines = [f"# Test report: {run['agent']}", "",
             f"Run {run['run_id']} · industry {run.get('industry')} · {run.get('environment')} · "
             f"finished {run.get('finished') or 'not finished'}", "",
             "No callers' personal data in this file. Session ids are fine.", "",
             "## Result", "", f"**{headline}**", ""] + [f"- {r}" for r in reasons] + [
             "", "- Items: " + ", ".join(f"{STATUS_LABEL[s].lower()} {c[s]}" for s in STATUS_ORDER if c[s]),
             f"- Configuration findings: {len(findings)}", f"- Test mode: {test_mode(run)}", "", "## By priority", "",
             "| Priority | Items | Pass | Fail | Open |", "|---|---|---|---|---|"]
    for p in PRIORITIES:
        sub = [i for i in items if i["priority"] == p]
        if sub:
            pc = Counter(i["status"] for i in sub)
            lines.append(f"| {p} | {len(sub)} | {pc['pass']} | {pc['fail']} | "
                         f"{pc['needs-call'] + pc['not-run'] + pc['blocked'] + sum(open_skip(i) for i in sub)} |")
    trial_items = [i for i in items if trial_count(i)]
    if trial_items:
        lines += ["", "## Trials", ""] + [f"- {i['key']} {i['id']}: {trial_count(i)}" for i in trial_items]
    lines += ["", "## Failures", ""]
    for i in [i for i in items if i["status"] == "fail"] or []:
        lines += [f"- **{i['id']}** ({i['priority']}, {i.get('severity')}) {i['title']}",
                  f"  - Expected: {i.get('expected')}", f"  - Actual: {i.get('actual')}",
                  f"  - Sessions: {', '.join(i.get('sessions') or []) or '-'}"]
    if not any(i["status"] == "fail" for i in items):
        lines.append("- none")
    lines += ["", "## Configuration findings", ""]
    lines += [f"- [{f['severity']}] {f['title']} ({', '.join(f.get('where') or [])[:200]})" for f in findings] or ["- none"]
    lines += ["", "## Still open", ""]
    lines += ["Action items skipped by the script stay open until run with test mode on or a test",
              "account, or skipped by the partner with a reason.", ""]
    open_items = [i for i in items if i["status"] in ("needs-call", "not-run", "blocked") or open_skip(i)]
    lines += [f"- {i['key']} {i['id']} ({i['priority']}): {STATUS_LABEL[i['status']]}"
              + (" · Assessor planned" if i.get("assessor") == "planned" else "") for i in open_items] or ["- none"]
    if iterations is not None:
        lines += ["", "## Iterations", "", "| Iteration | Run | Verdict | Changes | Where and summary |",
                  "|---|---|---|---|---|"]
        for iteration in iterations:
            changes = iteration["changes"]
            details = "; ".join(f"{md_cell(c['where'])}: {md_cell(c['summary'])}" for c in changes)
            lines.append(f"| {iteration['n']} | {md_cell(iteration['run'])} | {md_cell(iteration['verdict'])} | "
                         f"{len(changes)} | {details} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    stdout_utf8()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--agent-dir", type=Path, required=True)
    ap.add_argument("--run", help="run id; default: the current run")
    a = ap.parse_args()
    runs = a.agent_dir / "testing" / "runs"
    if a.run:
        run_id = a.run
    elif (runs / "CURRENT").exists():
        run_id = (runs / "CURRENT").read_text(encoding="utf-8").strip()
    else:
        sys.exit("no run found: run the tests first (python scripts/testing/run_tests.py start ...)")
    folder = runs / run_id
    run = read_json(folder / "results.json")
    plan = load_yaml(a.agent_dir / "testing" / "test-plan.yaml") or {}
    static_path = a.agent_dir / "testing" / "static-findings.json"
    static = read_json(static_path) if static_path.exists() else None
    profile_path = a.agent_dir / "testing" / "agent-profile.json"
    profile = read_json(profile_path) if profile_path.exists() else {}
    iterations = read_fix_log(a.agent_dir / "testing" / "fix-log.yaml", run_id)
    (folder / "report.html").write_text(render_html(run, plan, static, profile, iterations), encoding="utf-8")
    (folder / "report.md").write_text(render_md(run, plan, static, iterations), encoding="utf-8")
    state, headline, _ = verdict(run, (static or {}).get("findings") or [])
    print(f"{headline}\nwritten: {folder / 'report.html'}\n         {folder / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

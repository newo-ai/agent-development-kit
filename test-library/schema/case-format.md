# Formats

All files a test run writes go in the agent's folder, `work/<agent>/testing/`, never into this
repository. That folder is ignored by git.

## Test case (`test-library/industries/<ind>/<group>/<id>.yaml`)

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable id: industry prefix, group, number (`DNT-S0-01`, `CMN-03`). |
| `title` | yes | One line. `[WH]` / `[NWH]` = inside / outside working hours. |
| `labels` | yes | See [labels.yaml](labels.yaml). |
| `priority` | yes | `high`, `medium` or `low` in the source library; the plan turns it into P0-P3. |
| `severity` | yes | `critical` or `normal`: how bad a failure is for the business. |
| `group` | yes | Group id from `industry.yaml` (`S0`, `CMN`). |
| `applies_to` | no | Which agents the case is for. |
| `description` | no | Scenario under test, the library item it is based on, how to read the steps. |
| `preconditions` | yes | What to note and set up before the run. |
| `postconditions` | no | `FAIL if:` conditions and `Check after the call:` items (session log, SMS, report). |
| `steps` | yes | List of `{n, action, expected}`; optional `data` (input values, `Transfer? ...`). |

Custom cases of one agent (`work/<agent>/testing/custom-cases/*.yaml`) use the same fields.
They default to `action_real: true`; set `action_real: false` only after deciding the case
cannot cause a real action.

## Agent snapshot (`testing/snapshot/`)

The agent's configuration read through the Newo Customer MCP, secrets masked:
[snapshot-format.md](snapshot-format.md).

## Agent profile (`testing/agent-profile.json`, format `adk-agent-profile/2`)

Written by `static_check.py` from the snapshot. It keeps a few setting values: the industry value,
language names and booking type, plus canvas card titles, flags, counts and projects. The `read`
object records optional file coverage. The profile stays in `work/` like the snapshot; the plan
builder reads it. Findings name canvas cards by title.

## Static findings (`testing/static-findings.json`, format `adk-static-findings/2`)

```json
{"format": "adk-static-findings/2", "snapshot": {"customer_idn": "C_XX_EXAMPLE", "taken": "..."},
 "summary": {"critical": 1, "major": 2, "minor": 0, "info": 3},
 "findings": [{"id": "S-001", "rule": "transfer-loop", "severity": "critical", "source": "rule",
   "title": "...", "detail": "...", "where": ["project_business_working_hour_escalation_phone"], "fix": "..."}]}
```

`source` is `rule` for findings of the script and `review` for findings the assistant adds after
reading the configuration against `requirements.md` and `acceptance-criteria.yaml`. `where`
names attributes, canvas items or files, never values.

## Test plan (`testing/test-plan.yaml`, format `adk-test-plan/1`)

- `summary`: number of items by priority and by runner, an estimate in minutes.
- `groups`: every group of the industry, whether it is included and why.
- `items`: one per case or criterion check:

| Field | Meaning |
|---|---|
| `key` | `T001`... in run order. |
| `id`, `title`, `file` | The case, or the criterion id from `acceptance-criteria.yaml`. |
| `source` | `library`, `criterion` or `custom`. |
| `priority` | `P0` must pass (blocks UAT), `P1` important, `P2` regression, `P3` low. |
| `runner` | `sandbox` (chat, the assistant runs it), `call` (a phone call), `system` (check another system). |
| `action_real` | Whether the case can book, order, transfer, send or change a real record. |
| `when` | `any`, `working-hours` or `non-working-hours`. |
| `assessor` | `planned` for call items Assessor could run later; `not-needed` otherwise. |
| `placeholders` | `[placeholders]` to fill before the run. |

## Results (`testing/runs/<run id>/results.json`, format `adk-test-results/1`)

One file per run, plus `report.html` and `report.md` from `render_report.py` on request. Each item
has
`status`:

| Status | Meaning |
|---|---|
| `pass` | What the case asks for happened (checked in logs or the other system, not only in words). |
| `fail` | The agent answered and the answer or result is wrong. Needs `expected`, `actual`, `severity`. |
| `blocked` | Could not run: timeout, tool error, missing test data. Not a failure of the agent. |
| `skipped` | Does not apply to this agent (decided by the partner). |
| `needs-call` | A phone call is needed; not made yet. |
| `not-run` | Not started. |

`sessions` holds session ids for each item. Transcripts are kept next to the run in
`transcripts/` on the partner's machine only; the report never includes them.

The report's verdict is **ready** only when every planned item is recorded or skipped,
no P0 or P1 item failed or remains open, and there is no critical failure or critical static
finding. Otherwise it is **not ready**, with counts of open items. Lower-priority failures must
be fixed or accepted as known limitations. `needs-call` is open until recorded. A P0, P1 or
critical item skipped without a partner reason stays open. An action item skipped by the script
stays open until run with test mode on or a test account, or skipped by the partner with a reason.

`test_mode` records the live `off`, `on` or `phones` selection at the start; older runs show
`unknown`. Optional `trials` hold trial number, status, sessions and summary. Critical cases
need three passed trials and other cases one; any failed trial fails the item.
The partner decides.

`summary`, `expected` and `actual` are free text typed by the person or the assistant and go into
the shareable report: describe behaviour ("the agent booked without reading back the number"),
never a caller's name, number or health details.

## Fix log (`testing/fix-log.yaml`, format `adk-fix-log/1`)

```yaml
format: adk-fix-log/1
baseline_run: run-001
iterations:
  - n: 1
    run: run-002
    verdict: IMPROVED
    changes:
      - failure: T001
        where: project_example_setting
        level: setting
        summary: clarified the opening hours
        undo: restore the previous hours
        approved_in_plan: true
    passed: [T001, T002]
    failed: [T003]
blocked: []
```

`baseline_run` identifies the run that found the failures. `run` identifies the iteration's new
run; `verdict` is `REGRESSED`, `FULLY_GREEN`, `BLOCKED`, `IMPROVED` or `UNCHANGED`. `passed` and
`failed` hold case IDs; `blocked` lists remaining blocked case IDs and a short reason. Record the
old value in the undo summary before the change, using short plain words only. Keep exact restore
material safely on the person's machine when needed. Never put secrets, caller data or transcripts
in this log. Reports include only iteration number, run, verdict, change count, `where` and `summary`.


For multiple fix cycles, use `cycles:`, a list of objects each containing `baseline_run`,
`iterations`, and `blocked` in the same shape as above. The single-cycle shape remains valid.
Each iteration number `n` is an integer from 1 through 1000. A report for a baseline shows its
cycle with no iterations; a report for an iteration shows only that cycle's iterations through
that run. A run outside every cycle has no iteration section. BLOCKED also ends the loop when every remaining failure is a blocked item.

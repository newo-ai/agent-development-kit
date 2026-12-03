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

## Agent profile (`testing/agent-profile.json`, format `adk-agent-profile/1`)

Written by `static_check.py` from a `newo export` ZIP or a `newo pull` folder. It holds no
attribute values: the industry, languages, yes/no flags (test mode, transfer, booking, SMS),
counts of knowledge and canvas items, and the list of projects. The plan builder reads it.

## Static findings (`testing/static-findings.json`, format `adk-static-findings/1`)

```json
{"format": "adk-static-findings/1", "export": "zip", "summary": {"critical": 1, "major": 2, "minor": 0, "info": 3},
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
| `when` | `any`, `working-hours` or `non-working-hours`. |
| `assessor` | `planned` for call items Assessor could run later; `not-needed` otherwise. |
| `placeholders` | `[placeholders]` to fill before the run. |

## Results (`testing/runs/<run id>/results.json`, format `adk-test-results/1`)

One file per run, plus `report.html` and `report.md` from `render_report.py`. Each item has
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

The report's verdict:

- **not ready**: a P0 item failed, a critical failure, or a critical static finding;
- **incomplete**: P0 items are not run, blocked, waiting for a call, or left out of the run by a
  priority filter, or no P0 item passed;
- **ready**: otherwise. P0 items skipped as not applicable are listed by id for the partner to
  confirm.

The partner decides.

`summary`, `expected` and `actual` are free text typed by the person or the assistant and go into
the shareable report: describe behaviour ("the agent booked without reading back the number"),
never a caller's name, number or health details.

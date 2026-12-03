---
name: run-tests
description: Test the built agent against its test plan and every acceptance criterion with sandbox chat tests, calls and checks in the other systems, fix what fails, and write test-report.md plus a visual HTML report. Use after the build, or when a partner asks "test the agent", "run the tests", "run the test plan", "is it ready for the customer".
---

# Test the agent

Stage: [03-test](../../delivery/03-test/README.md). Follow its steps; this skill adds how to run
them and how to judge a result. Produces `work/<agent-name>/tests/` (scenario files) and
`work/<agent-name>/test-report.md` from [the template](../../delivery/03-test/templates/test-report.md).

## Before you start

- Read `acceptance-criteria.yaml` and `build-notes.md`. If the build notes show critical
  health-check findings or a failed smoke test, say so and let the partner decide.
- **On the MCP path** (the default): the account check is the customer and its IDN from
  `get_customers`, said back once per session
  ([AGENTS.md, section 4](../../AGENTS.md#4-how-you-reach-the-platform)).
- **On the CLI path** (only for saved `newo test` files, CI, export or backup): work in the
  agent's folder, `work/<agent-name>/`, and run the [setup check](../../docs/setup-check.md) there
  (rules: [README.md, "Set up"](../../README.md#set-up)). Repeat `newo profile` before every change
  you make while fixing.
- Test data: for each criterion that books or changes something in another system, a test
  account, test mode that covers it, or the live-test procedure agreed in discovery. Otherwise
  test only what reads. Turning test mode on is a change: ask first, note it, and list it in the
  report to switch off before go-live.

## 1. Plan the checks

- **Static check first:** [run-static-checks](../run-static-checks/SKILL.md). A critical finding
  (a transfer loop, a broken canvas link) is fixed before any conversation is run.
- **Test plan:** [plan-tests](../plan-tests/SKILL.md) builds `testing/test-plan.yaml` from the
  [test library](../../test-library/README.md) of the agent's industry and the acceptance
  criteria, with priorities P0-P3 and a runner for each item.
- Write the checks the stage page describes (scripted chat test, call, other system, hard cases)
  for what the plan does not cover. Show the plan; write the files after a "yes".

## 2. Run

- **Test plan in the sandbox** (CLI path; the assistant runs it): before the first message, read
  test mode ([AGENTS.md, rule 10](../../AGENTS.md#3-rules-always)) and say whether it is on.
  Every command runs from the repository root and needs `--agent-dir`:

  ```bash
  python scripts/testing/run_tests.py start  --agent-dir work/<agent> --account <IDN> [--priority P0,P1]
  python scripts/testing/run_tests.py next   --agent-dir work/<agent>
  python scripts/testing/run_tests.py say    --agent-dir work/<agent> --item T001 --new "first message"
  python scripts/testing/run_tests.py say    --agent-dir work/<agent> --item T001 "next message"
  python scripts/testing/run_tests.py result --agent-dir work/<agent> --item T001 --status pass --summary "..."
  python scripts/testing/run_tests.py status --agent-dir work/<agent>
  python scripts/testing/run_tests.py finish --agent-dir work/<agent>
  ```

  1. `start` without `--account` only prints the account from `newo profile` in the agent's
     folder. Say it back; after the person's "yes", run `start` again with `--account <IDN>`. It
     stops if the IDN differs from the folder's account. It marks call items `needs-call` and
     system items `not-run`.
  2. `next` shows the next sandbox case and its `[placeholders]`. Fill them from the agent's
     settings; use only QA data (QA names, `555-01xx` numbers, `@example.com`).
  3. Play the caller with `say`: `--new` on the first turn of a case, without it for each next
     turn. It runs `newo sandbox` and prints the agent's reply and the session id.
  4. Judge each step against its `expected` (step 3 below), then `result` with
     `--status pass|fail|blocked|skipped` and a one-sentence `--summary` (for `skipped`, the
     partner's reason the case does not apply; a P0 skipped without one keeps the verdict open). A fail also needs
     `--expected`, `--actual` and `--severity critical|major|minor`; add `--session <id>`. These
     texts go into the shareable report: describe behaviour, never callers' data.
  5. `status` shows what is left; `finish` closes the run.

  Run P0 first. Run each critical case three times (`--new` each time) before you pass it.
  `say` keeps the turns in `testing/runs/<run>/transcripts/` inside the agent's folder, which git
  ignores; the scripts refuse a folder elsewhere in the repository. Test data only; never copy
  them anywhere else.
- **Call items** (`needs-call`): a person calls, as described under "Calls" below. Record each
  result with `python scripts/testing/run_tests.py result --agent-dir work/<agent> --item <key> ...`.
- **Assessor** (automated test calls) is not supported by the ADK yet. Call items carry
  `assessor: planned`, and `scripts/testing/assessor_runner.py` marks the interface; it exits
  with "not supported". Until then the calls are made by hand.

- **Through the MCP** (the default): run each chat check as a practice chat through the MCP's
  sandbox connector **(to confirm: how a sandbox connector is named in `get_connectors`)**.
  - Start a new conversation for every run **(to confirm: how the MCP starts one)**.
  - Send each turn with `send_message`. Read the reply with `search_conversations`; if it is not
    there yet, look again for up to a minute before you mark the check "Not tested".
  - Check whether a tool ran: the conversation's events (`search_conversations`) and its logs
    (`search_logs`).
  - Run each critical check three times, each in a new conversation, as with `newo test`. Keep
    each run's `session_id` for the report.
  - Judge as in step 3, and note in the report that the check ran through the MCP. Keep each
    check's turns and expectations in `tests/` so the same checks can be run again after a fix.
- **Saved `newo test` files** (CLI; when the partner keeps them or runs CI):
  `newo test tests/<file>.yaml --json`. Read the JSON, not only the exit code: exit 1 covers a
  failed turn, a timeout, skipped turns and a setup error alike. Do not save the JSON in `work/`:
  it holds the conversation text.
- **Calls:** you cannot call. Give the person each call check's `steps`, ask when and from which
  number they called, then find that conversation among the newest ones with
  `search_conversations` and read its logs with `search_logs` **(to confirm: the filters for the
  newest conversations)**. On the CLI path: `newo session <session_id> --json` and
  `newo logs --session-id <id>`. Not `newo conversations`: it downloads the whole history. If
  more than one conversation matches, the check is not tested.
- **Assessor** only if the account already uses it. Run the
  [voice readiness check](../../docs/testing/voice-tests.md#check-readiness-before-an-automated-call)
  before scheduling, then [grade the required behavior](../../docs/testing/voice-tests.md#grade-the-required-behavior).
- After a publish, wait 2 to 5 minutes before testing.

## 3. Judge what happened, not what was said

- **Pass:** what the criterion asks for happened. "I booked it for you" is not a booking. If
  the criterion has a `system` check, only the other system counts: the booking, the record, the
  SMS is there. Otherwise the run's logs must show the tool ran and succeeded
  (`newo logs --session-id <id>`; the tool is named in `build-notes.md`, "Covered by"). Logs
  arrive late: look again after a minute before you say the tool did not run.
- **Fail:** the agent answered, and the answer or the result is wrong.
- **Not tested:** a timeout, a skipped turn, an error of the test tool, no logs. Not a fail of the
  agent: run it again, but if the check books or sends something, first look whether the first
  run already did it, so it does not happen twice. If it repeats, look in the logs; an empty reply
  with no error often means a change was not published.
- Repeat calls from the same phone reuse the caller: wait about five minutes between them, or a
  result may carry over from the previous call.

Keep the `session_id` of every failure. Conversation text stays where the tools keep it (the
platform, and `run_tests.py`'s git-ignored `transcripts/` in the agent's folder); never copy it
into a report, an issue or any other file.

## 4. Fix and re-run

Find the cause ([debugging](../../docs/debugging/README.md)) and fix it with the partner's "yes"
([improve and fix](../../playbooks/improve-and-fix.md), [02-build rules](../../delivery/02-build/README.md#rules)).
Then run all scripted tests again, the failed check on its own channel, and the call or system
checks the fix can affect (a transfer fix: every transfer).

## 5. Report

For a run of the test plan, make the visual report:

```bash
python scripts/testing/render_report.py --agent-dir work/<agent>
```

It writes `report.html` (one file: opens in any browser without internet, can be e-mailed or
printed to PDF, with a verdict, status tiles, failures with expected and actual, configuration
findings, open items and a filterable table) and `report.md` next to the run's `results.json`.
Neither holds transcripts. Send the person the path of `report.html`.

Write `test-report.md` and set `status` in `acceptance-criteria.yaml` (show both first). A
criterion passes only when all its checks pass. Fill the template's line "Ready for the customer's
acceptance test" with `yes` only when the stage's "Done when" holds. The partner decides.

## Next

[run-uat](../run-uat/SKILL.md).

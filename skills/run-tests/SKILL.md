---
name: run-tests
description: Test the built agent against its test plan and every acceptance criterion with sandbox chat tests, calls and checks in the other systems, fix what fails, and write test-report.md . Use after the build, or when a partner asks "test the agent", "run the tests", "run the test plan", "is it ready for the customer".
---

# Test the agent

Stage: [03-test](../../delivery/03-test/README.md). Follow its steps; this skill adds how to run
them and how to judge a result. Produces `work/<agent-name>/tests/` (scenario files) and
`work/<agent-name>/test-report.md` from [the template](../../delivery/03-test/templates/test-report.md).

On request, make a readable copy of `test-report.md`
([AGENTS.md, section 7](../../AGENTS.md#7-outputs)): an artifact in the Claude desktop app or
claude.ai, or one HTML file next to the document in other tools.

## Before you start

- Read `acceptance-criteria.yaml` and `build-notes.md`. If the build notes show critical
  health-check findings or a failed smoke test, say so and let the partner decide.
- Use `get_customers` to find the customer and IDN. Say both back and get the person's yes once
  per session ([AGENTS.md, section 4](../../AGENTS.md#4-how-you-reach-the-platform)).
- **On the CLI path:** work in the agent folder and run the
  [setup check](../../docs/setup-check.md).
  Repeat `newo profile` before every change while fixing.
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

- **Test plan in the sandbox:** Before any test, read test mode, explain whether it is on and
  what it does, and ask whether the account already takes real calls or chats. Follow every part
  of [AGENTS.md rule 10](../../AGENTS.md#3-rules-always), including its restrictions on live
  callers and real actions. Get the sandbox connector with `get_connectors(customer_idn)` **(to
  confirm)**; pick
  the connector whose integration is sandbox and ask the person if there are several
  **(to confirm: how a sandbox connector is named in `get_connectors`)**.
  Sending sandbox messages changes no agent configuration. Tools the agent calls during the
  conversation can still act in other systems, so rule 10 applies.

  ```bash
  python scripts/testing/run_tests.py start --agent-dir work/<agent> --account <IDN> --connector <IDN> --test-mode off
  python scripts/testing/run_tests.py next --agent-dir work/<agent>
  python scripts/testing/run_tests.py record --agent-dir work/<agent> --item T001 --user "hello" --reply "hi" --new --actor-id <returned-actor>
  python scripts/testing/run_tests.py result --agent-dir work/<agent> --item T001 --status pass --summary "..."
  python scripts/testing/run_tests.py status --agent-dir work/<agent>
  python scripts/testing/run_tests.py finish --agent-dir work/<agent>
  ```

  Before `start`, read `project_attributes_setting_test_mode` with `get_customer_attribute`
  and whether the tester's number is in `project_attributes_setting_test_mode_phone_numbers`.
  Set `--test-mode on` for account-wide mode, `phones` when only the tester is covered, or
  `off` otherwise. This is the live value just before the run.
  Action cases in sandbox chat require `--test-mode on` or `--test-account-confirmed`.
  Phone-number test mode does not cover chat. Use `--skip-actions` to skip action cases.
  Script-skipped action items stay open until run with test mode on or a test account, or
  skipped by the partner with a reason.
  Ask for a separate yes before each action case, even with a safe test account.
  `start` requires the confirmed account IDN; the script cannot check it. Use `--priority P0,P1`
  or `--runner sandbox,call,system` to select runners. Items with other runners stay `not-run`
  with a note; selected call items are `needs-call` and selected system items are `not-run`.
  `--connector` is required only when selected sandbox items remain. An unfinished current run
  prevents `start`; finish it first or use `--force` to start another.
  `next` shows the case, placeholders and MCP calls. Fill placeholders from settings with QA data
  only (QA names, `555-01xx` numbers, `@example.com`).

  Start a new conversation for each run **(to confirm: how the MCP starts one)**.
  Send the first turn using `send_message(customer_idn, connector_idn, text)`, omitting
  `actor_external_id` for a new conversation. Note the send time, returned actor and event IDs.
  Poll `search_conversations(customer_idn, connector="sandbox/<connector_idn>",
  from_datetime=<send time>)` for up to a minute; use `get_session(customer_idn, session_id)`
  to read the reply. Match the conversation by the returned `user_actor_id` or
  `actor_external_id`, or by the act's `external_event_id`; connector and time alone are not
  enough. If the match is ambiguous, block the turn. Continue with the returned actor as
  `actor_external_id` on subsequent sends **(to confirm: arguments, fields and `get_session`)**.
  Record
  each exchange with `record`, including `--actor-id`, `--event-id` and `--session-id` when known.
  Use `--reply-file` for a UTF-8 reply file inside the agent directory, or `--no-reply` if none
  arrives. Relative reply-file paths are resolved against the agent directory first, then the
  current directory; the resolved file must be inside the agent directory. For no reply, inspect
  `search_logs(customer_idn, external_event_id=<event ID>)`. A flow error means blocked; no error
  or no logs also means blocked with "no reply, cause unknown". Never pass or fail that turn, and
  do not send the next turn for the case. If retrying, start the case again with `--new`.
  `record` prints the next send call only when the actor is available.

  Run P0 first. Run each critical check three times, each in a new conversation: omit
  `actor_external_id` on the first send and use `record --new` on that turn. Keep each session ID.
  Judge against expected behavior and use `result --status pass|fail|blocked|skipped --summary ...`.
  Record each trial with `--trial 1`, `--trial 2`, then `--trial 3`, and its own `--session`.
  Critical cases need three passes; other cases need one. A failed trial fails the item;
  incomplete trials remain open. Without `--trial`, result keeps the single-result behavior.
  A fail also needs `--expected`, `--actual` and `--severity critical|major|minor`; use `--session`
  for session IDs. Summaries must describe behavior without caller data. Give the partner's reason
  for a skipped case; a P0, P1 or critical item skipped without one keeps the verdict open.
  Use `status` and `finish`.
  Use test data only and keep transcripts in the run's `transcripts/` folder.
- **Saved `newo test` files:** run `newo test tests/<file>.yaml --json`. Read the JSON,
  not just the exit code. Do not save JSON output in `work/`: it holds conversation text.
- **Call items** (`needs-call`): a person calls, as described under "Calls" below. Record each
  result with `python scripts/testing/run_tests.py result --agent-dir work/<agent> --item <key> ...`.
- **Assessor** (automated test calls) is not supported by the ADK yet. Call items carry
  `assessor: planned`, and `scripts/testing/assessor_runner.py` marks the interface; it exits
  with "not supported". Until then the calls are made by hand.

- **Before any call** (manual or Assessor): read `get_customer_usage`: the plan is
  `subscription`, the units left are `unit_balance`. Empty `subscription`, no units left, or
  "no current billing cycle": say so before anyone dials, and who can fix it (the account owner in
  the portal, or Newo through [draft-support-request](../draft-support-request/SKILL.md)).
- **Calls:** you cannot call. Give the person each call check's `steps`, ask when and from which
  number they called, then find that conversation among the newest ones with
  `search_conversations` and read its logs with `search_logs` **(to confirm: the filters for the
  newest conversations)**. Use `get_session` for the matching session **(to confirm)**. If
  more than one conversation matches, the check is not tested. On the CLI path use
  `newo session <id> --json` and `newo logs --session-id <id>`, not `newo conversations`.
- **Assessor** only if the account already uses it. Run the
  [voice readiness check](../../docs/testing/voice-tests.md#check-readiness-before-an-automated-call)
  before scheduling, then [grade the required behavior](../../docs/testing/voice-tests.md#grade-the-required-behavior).
- After a publish, wait 2 to 5 minutes before testing.

## 3. Judge what happened, not what was said

- **Pass:** what the criterion asks for happened. "I booked it for you" is not a booking. If
  the criterion has a `system` check, only the other system counts: the booking, the record, the
  SMS is there. Otherwise the run's logs must show the tool ran and succeeded
  (`search_logs` or `newo logs --session-id <id>`; the tool is named in `build-notes.md`, "Covered
  by"). Logs
  arrive late: look again after a minute before you say the tool did not run.
- **Fail:** the agent answered, and the answer or the result is wrong.
- **Not tested:** a timeout, a skipped turn, an error of the test tool, no logs. Not a fail of the
  agent: run it again, but if the check books or sends something, first look whether the first
  run already did it, so it does not happen twice. If it repeats, look in the logs; an empty reply
  with no error often means a change was not published.
- Repeat calls from the same phone reuse the caller: wait about five minutes between them, or a
  result may carry over from the previous call.

Keep the `session_id` of every failure. Conversation text stays where the tools keep it (the
platform and `work/<agent>/testing/runs/<run>/transcripts/`); never copy it into reports, issues
or PRs.

## 4. Fix and re-run

Use [fix-and-retest](../fix-and-retest/SKILL.md) for the approved, bounded fix loop.
After each fix, rerun all scripted tests, the failed check on its own channel, and the call or
system checks the fix can affect (a transfer fix: every transfer).

## 5. Report

On request for a readable copy, offer an artifact in the Claude desktop app or claude.ai.
In other tools, run:

```bash
python scripts/testing/render_report.py --agent-dir work/<agent>
```

It writes `report.html` and `report.md` beside the run's `results.json`. Keep transcripts and
caller data out of reports, issues and PRs.

Write `test-report.md` and set `status` in `acceptance-criteria.yaml` (show both first). A
criterion passes only when all its checks pass. Fill the template's line "Ready for the customer's
acceptance test" with `yes` only when the stage's "Done when" holds. The partner decides.

## Next

[run-uat](../run-uat/SKILL.md).

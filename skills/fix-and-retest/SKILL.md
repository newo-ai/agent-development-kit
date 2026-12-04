---
name: fix-and-retest
description: Diagnose test failures, agree on the smallest customization fixes, and retest against the baseline. Use after run-tests finds failures, or when asked to "fix what failed", "fix and retest", or "make the tests pass".
---

# Fix and retest

Stage: [03-test](../../delivery/03-test/README.md). Tell the person you are using this skill.
Follow [AGENTS.md](../../AGENTS.md), especially rules 1-3, 5-8 and 10. Use the Newo Customer
MCP for platform reads and changes; if a required operation is unavailable, stop and explain the
block. Do not edit the framework (NAF) code in this loop.

## 1. Contract and baseline

Read the latest finished run's `testing/runs/<run id>/results.json`, including each failure's
expected, actual and severity; read `acceptance-criteria.yaml` and `testing/static-findings.json`.
The baseline is the run that found the failures: record its run ID. Define the acceptance contract
as every failed case that must pass plus a regression set containing every case that passed in the
baseline, including at least all P0 cases. Include all scripted tests even if they did not pass in
the baseline: every fix during testing requires rerunning all scripted tests. Include affected call
and system checks and the original channel for each failed check. Missing or unsafe evidence is not
a pass; record blocked and unrun cases separately.

## 2. Diagnose and agree on the plan

For a conversation case, inspect its transcript, `get_session` and narrowly scoped `search_logs`.
For a call or system check, use what the check produced: the call session via `list_sessions` /
`get_session`, the other system's record, or the person's observation written in the result.
Keep transcripts and caller data on the person's machine or in Newo. Block for missing evidence
only when none exists; do not guess a cause.

Present one fix plan for **all** failures, one row each: failure, evidenced cause, smallest change
at the lowest workable level (setting -> knowledge -> conversation tool -> scenario via
[adjust-scenarios](../adjust-scenarios/SKILL.md)), where (attribute IDN, canvas
card or project file), old value -> new value in plain words, and how to undo. Never show secrets.
If a failure cannot be fixed by customization, identify it as blocked; do not propose framework
code changes. Undo means restoring the agent's behavior and settings. A published version remains as read-only
history; that is accepted. Say so in the plan, and restore the previous active version to undo.

Before the first change, check the account against `build-notes.md` when present; use
`get_customers`, say the customer name and IDN back and get confirmation once per session.
Ask whether other people are testing this agent or real callers reach it; if so, agree on a window
or stop. Read `project_attributes_setting_test_mode`, explain what test mode does and whether it is
on, and ask whether the account takes real calls or chats. Follow all of rule 10, including safe
test accounts, phone-number-only test mode for live accounts, and approval for exact real actions.

For each failure the plan may also list up to two fallback attempts, in order, each with its own
where, old -> new and undo. Ask for **one yes to the whole plan**, fallbacks included: with it the
loop runs fix -> retest -> next planned attempt without asking again, as specified by
[AGENTS.md rule 1](../../AGENTS.md#3-rules-always). A change that is not in the
approved plan (a new idea, a larger change, another place) needs a new plan row and a new yes. Do
not treat account confirmation as approval of the fix plan.

## 3. Apply and verify

Before each change, check the account again and keep its old value in the fix log as a short,
plain-word undo summary. For each approved change use the Newo Customer MCP only:

- Settings: use `set_customer_attribute_value`, read back with `get_customer_attribute`, and
  undo by setting the old value.
- Knowledge: use settings holding knowledge text, such as `project_attributes_faq`; check the
  [knowledge attributes](../../reference/attributes/index.md#3-knowledge-base). Set and read back
  the value as above; undo by setting the old value. Do not create knowledge base topics in this
  loop: the MCP cannot update topics and deletion is forbidden. Topic creation stays outside this loop.
- Conversation tools and scenarios: use the Workflow Builder canvas attribute or project files as
  in [adjust-scenarios](../adjust-scenarios/SKILL.md). Fork the active version with
  `create_project_version`, write with `write_project_version_files`, publish with
  `publish_project_version`, then activate with `activate_project_version`. Record the previous
  active version and read back the active version and changed files. Undo by activating the
  previous version; the published version remains as read-only history.
- Anything whose behavior or settings cannot be restored through the MCP is BLOCKED; explain the missing operation.

Never call a `delete_*` tool. If the required old state cannot be preserved safely without secrets
or caller data, stop that change and explain the block. Do not include secrets or caller data in
the log; keep any exact restore material safely on the person's machine, outside the shareable log.

Finish the current run, then start a new one without `--force`:

```bash
python scripts/testing/run_tests.py start --agent-dir work/<agent> --account <IDN> --connector <IDN> --test-mode off --runner sandbox,call,system
```

Immediately before `start`, read `project_attributes_setting_test_mode` with
`get_customer_attribute` and whether the tester's number is in
`project_attributes_setting_test_mode_phone_numbers`; use `--test-mode on`, `phones`, or `off`
for the live state, as in run-tests.

Run the failed cases and regression set, including all scripted tests, and affected call and system
checks. Record each call and system check with `result --status pass|fail|blocked|skipped`
(and the required summary, expected, actual and severity as applicable), as in run-tests.
Run each critical case three times, each in a new conversation; record each with `result --trial`
1, 2 and 3 and its own `--session`; all three must pass. Other cases need one trial. Use
[run-tests](../run-tests/SKILL.md) steps 2-3 to record and judge evidence. Do not call an unrun or
blocked case a pass. Compare against the baseline and the preceding iteration.

## 4. Verdict and next attempt

A required case is a contract case. Record one iteration verdict using this precedence:

1. **REGRESSED:** a regression case that passed in the baseline now fails, is blocked or is
   unrun. Treat it as REGRESSED until a rerun proves otherwise. Undo the responsible change,
   read back the restored state, then use a planned fallback or ask for a new yes.
2. **FULLY_GREEN:** every required case ran and passed; stop and report.
3. **BLOCKED:** no required case remains that this loop can still fix; all remaining failures
   are blocked items. Stop the loop.
4. **IMPROVED:** fewer failures than the previous iteration and no new failures, but some required
   case still fails, is blocked or is unrun. Continue with the next planned attempt.
5. **UNCHANGED:** every other outcome. Undo an attempt that did not help, then use a planned
   fallback; a new hypothesis outside the plan needs a new yes.

Tell the person the verdict in one or two sentences after every iteration. Mark an item blocked when customization cannot fix it, Newo is needed,
access or a safe test account is missing, or three attempts have been used. Limit each failure to
three fix attempts, including failed approaches; do not silently repeat one. Draft a support
request with [draft-support-request](../draft-support-request/SKILL.md) where Newo can help.
Identify missing prerequisites without claiming a platform defect without evidence. The loop ends
when every remaining failure is BLOCKED.

## 5. Fix log and report

Maintain `work/<agent>/testing/fix-log.yaml` in
[adk-fix-log/1](../../test-library/schema/case-format.md#fix-log-testingfix-logyaml-format-adk-fix-log1).
Record each iteration's run, verdict, approved changes, pass and fail IDs, and blocked items. Store
only short plain-word summaries and locations, no secrets, exact sensitive values or caller data.
Keep the old value and undo information before applying each change.

Done when FULLY_GREEN, or every remaining failure is BLOCKED with a drafted support request. Then
return to [run-tests step 5](../run-tests/SKILL.md#5-report). Tell the person what changed, how to
undo it and what to watch. Do not claim readiness when required checks are blocked or unrun.

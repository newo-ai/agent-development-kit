# 03-test: prove it against the criteria

**Goal:** know, criterion by criterion, whether the agent is ready for the customer to test.

**Needs:** a built agent ([02-build](../02-build/README.md)) and `acceptance-criteria.yaml`.

**Done when:**
- every criterion has at least one check, and every check was run;
- every `critical` criterion passes;
- every failed `important` criterion is fixed, or the customer accepted it as a known limitation;
- `test-report.md` is written, and `status` is filled in for every criterion.

How the test tools work is in [docs/testing/](../../docs/testing/README.md). This page says what
to test and in which order.

## Steps

The skill [run-tests](../../skills/run-tests/SKILL.md) runs these steps with the person.

0. **Check the configuration and plan.** Read the agent through the Newo Customer MCP and run the static check
   ([run-static-checks](../../skills/run-static-checks/SKILL.md)): it finds contradictions and
   gaps without a single conversation. Then build the test plan
   ([plan-tests](../../skills/plan-tests/SKILL.md)) from the
   [test library](../../test-library/README.md) of the industry and the criteria: P0 items must
   pass before the customer tests.
1. **Turn each criterion into checks.**
   - What the agent **says** (facts, rules, refusals, the booking dialog): a scripted chat test.
     Keep custom cases in `testing/custom-cases/`, with the turns and expected behavior.
     The format is in [text tests](../../docs/testing/text-tests.md#repeatable-chat-cases).
   - What depends on the **call** (greeting, voice, language, transfers, after-hours behavior,
     how numbers and dates are spoken): a phone call. Write the steps and what must happen into
     the criterion's `checks`.
   - What happens in **another system** (a booking, a CRM record, an SMS, a report): check it
     there, not only in the conversation.
2. **Add the hard cases.** For each `critical` criterion, add at least one difficult version: the
   caller changes their mind, gives an incomplete answer, asks for a slot that is not free, or
   switches language.
3. **Run the scripted tests.** Run the test plan with `scripts/testing/run_tests.py` and practice
   chats through the Newo Customer MCP ([run-tests](../../skills/run-tests/SKILL.md)).
   Prefer expectations on key facts and on what must never be said;
   exact wording changes between runs.
4. **Run a test more than once** before you trust it. The same question can pass once and fail
   the next time. Run each `critical` scripted test three times; a criterion passes when all
   three pass. (The number is a starting point, not a platform rule.)
5. **Make the phone calls** with the checklist in
   [voice tests](../../docs/testing/voice-tests.md#manual). Test one transfer in each direction
   you configured, at a time when someone answers.
6. **Fix and re-run.** Use [fix-and-retest](../../skills/fix-and-retest/SKILL.md) for the fix loop. Fix failures at the lowest step of the ladder
   ([02-build, "Rules"](../02-build/README.md#rules); the playbook is
   [improve and fix](../../playbooks/improve-and-fix.md)). After every fix, run **all** scripted
   tests again through the test plan: a fix for one case can break another.
7. **Write the report:** [templates/test-report.md](templates/test-report.md). Set `status` for
   each criterion in `acceptance-criteria.yaml`. For a run of the test plan,
   `scripts/testing/render_report.py` also makes `report.html`: one file anyone can open in a
   browser, without Claude or internet, to send to the team or the customer.

Keep the scenario files. They are the regression tests for every later change
([05-operate](../05-operate/README.md)).

## What a chat test cannot show

The sandbox does not test the phone line, the voice, transfers, SMS delivery, silence or
interruptions. A criterion about any of these is not passed until a call showed it.

## Test data

- Use the other system's test account, or the agent's test mode
  ([voice tests, "Test mode"](../../docs/testing/voice-tests.md#test-mode)). Switch test mode
  **off** before go-live.
- Test conversations stay in the conversation list.

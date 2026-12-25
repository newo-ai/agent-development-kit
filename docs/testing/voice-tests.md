# Voice tests

## Manual

- **Browser call:** agents created through the Newo plugin get a link to talk to the agent in the
  browser (`agent_status` returns it). It is good for quick checks without a phone.
- **Phone call** to the agent's number or to the business number, if forwarding or SIP is set up.
  This is the only test of the real phone path.

Before the first call, check the plan and units as in
[Check readiness](#check-readiness-before-an-automated-call), step 1.

A useful checklist for each call:
1. The greeting is correct, and the language matches the caller.
2. The key facts are right: hours, prices, address.
3. Numbers, dates, times and names are spoken clearly.
4. The agent waits well: no talking over the caller; no long silence while it looks something up.
5. A transfer reaches a person; a booking appears in the real system.
6. A follow-up SMS or email arrives, if configured.
7. The conversation appears in the transcripts, and the logs have no errors.

After the call, read its transcript and logs ([debugging](../debugging/README.md)).

## Test mode

`project_attributes_setting_test_mode` and the test phone number settings let the agent treat
calls from listed numbers as tests, where the integration supports it. Read the descriptions in
the [attribute reference](../../reference/attributes/index.md) before using
them, and switch test mode off when done.

## Automated voice tests

**Assessor** runs automated tests: simulated callers follow a written scenario, and each call is
judged. The customer or partner sets it up on their own account; Newo does not run it for them.
It is not documented publicly yet, so only some customers know about it, usually because Newo
told them. The `assessor` project you may see on an account belongs to it. First find out which
case you are in:

- **The person already uses Assessor on this account**: run the scenarios through it, then read
  the transcripts and logs of the calls it made.
- **They do not**: do not plan the project around it and do not promise it to the customer. Test
  voice with the steps below. If Newo confirms a supported setup path for this partner, offer it on
  a dedicated test account with the partner's approval.

### Check readiness before an automated call

1. **Plan and units first:** read `get_customer_usage` on the MCP path. The plan is
   `subscription`, the units left are `unit_balance`. The CLI has no equivalent: on the CLI path,
   the account owner reads the billing page in the Newo portal. Empty `subscription`, no units
   left, or the answer "no current billing cycle": say so before anyone dials, and who can fix it
   (the account owner in the portal, or Newo through
   [draft-support-request](../../skills/draft-support-request/SKILL.md)).
2. Confirm the account and the approved test scope. Read back test mode and check any booking,
   transfer, messaging or reporting paths the scenario can reach.
3. Check that the voice connector is running and has the assigned test destination. If the account
   uses Assessor, confirm its project and both its client and server connectors. Verify that its
   test queue is initialized and ready to accept the case.
4. If a check fails, record the exact blocker before scheduling. If Assessor is unavailable,
   offer an approved manual call when the voice destination is ready.

Without Assessor, test voice with:
- the manual calls above, with the checklist;
- repeatable test-plan chat cases for everything that does not need a call
  ([text tests](text-tests.md#repeatable-chat-cases));
- the night launch below, and a review of every call.

Write voice scenarios the same way as chat tests: who the caller is, what they want, what must
happen (a booking, a transfer, a correct answer) and what must not. The same scenarios work in Assessor
where the account uses it.

### Grade the required behavior

Write the required opening and facts before the run. Verify them in the call transcript against
the agreed criterion. Use an all-steps pass rule only when every scored step is required by that
criterion. Record diagnostic findings such as a repeated question or a missing closing line
separately. If the customer requires either behavior, give it its own check.

Keep the original result and the result of the retest. Record an unavailable test route as
blocked, with the reason. See the [test report](../../delivery/03-test/templates/test-report.md).

## Night launch: the real-caller test

Before full launch, forward the business line to the agent for a few hours outside business
hours, then review every call. Playbook:
[Launch at night](../../playbooks/night-launch.md).

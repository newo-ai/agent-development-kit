# Playbook: an agent that calls customers (outbound)

Goal: the agent calls the business's customers for one clear reason, for example to confirm an
appointment, and the result of each call reaches the business's own system. Start with one use
case, test it with test phones and fake data, then widen step by step.

## Newo enables outbound first

An agent can't call out until Newo turns outbound on for the account. Support turns on outbound
calling (and SMS, if needed) and the outbound tool. Usage units for outbound calls are Newo's
(to confirm with Newo how they are billed). Send this request first: requests sent late cause
most delays ([plan-project](../skills/plan-project/SKILL.md), checklist row R4).

## When outbound fits

- A short call with one goal: confirm or remind about an appointment, follow up after a visit,
  call back a missed caller.
- The business has the customer's phone number and a reason to call that the customer expects.
- The business's own system (booking, CRM, practice management) decides **who** gets called and
  **when**; the agent makes the call and reports the result.

Not a fit: cold calls to people who did not agree to be called, or long sales calls. Check the
rules first (see "Calling hours, consent and do-not-call" below).

## 1. What only Newo does

Draft the request with [draft-support-request](../skills/draft-support-request/SKILL.md), as an
[operations request](../docs/support/README.md#operations-request) with
`Request: enable outbound`. It needs:

- the account idn;
- calling, SMS, or both;
- expected volume (calls or texts per day or month);
- the start date.

Also ask Newo in the same request:

- how the business's system starts a call (the request format and how it signs in) (to confirm);
- which number the customer sees as the caller (to confirm);
- whether the call result comes through the session-ended webhook or a separate one
  (to confirm).

No keys or customer phone numbers in the request ([rule 4](../AGENTS.md#3-rules-always)).

## 2. What the partner configures

All of these are settings on the agent. Read each description before a change, show the old and
new value, and wait for a "yes" ([rule 1](../AGENTS.md#3-rules-always)).

| Setting | What it does for outbound |
|---|---|
| [`project_attributes_setting_outbound_tasks_working_hours_status`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_outbound_tasks_working_hours_status) | `True`: outbound calls and texts scheduled outside business hours move to the next open slot |
| [`project_business_working_hours`](../reference/attributes/1-business.md#project_business_working_hours), [`project_business_time_zone`](../reference/attributes/1-business.md#project_business_time_zone) | the schedule and time zone the working-hours check uses |
| [`project_representative_agent_voicemail_detection_behavior_instruction`](../reference/attributes/2-agent.md#project_representative_agent_voicemail_detection_behavior_instruction) | what the agent says to voicemail: keep it short, no private details, end with a goodbye |
| [`project_attributes_setting_follow_up_timer_voice_interval_conversation_started_outbound`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_follow_up_timer_voice_interval_conversation_started_outbound) | how long the agent waits in silence after the call starts before it speaks again |
| [`project_attributes_setting_session_ended_reset_persona_attributes`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_session_ended_reset_persona_attributes) | `True` (Reset Persona): details from one call are not carried into the next |
| [`project_attributes_setting_session_ended_webhook_url`](../reference/attributes/5-reports-advanced.md#project_attributes_setting_session_ended_webhook_url), [`_schema`](../reference/attributes/5-reports-advanced.md#project_attributes_setting_session_ended_webhook_schema), [`_auth_header`](../reference/attributes/5-reports-advanced.md#project_attributes_setting_session_ended_webhook_auth_header) | where the result goes, which fields, and the shared secret (see step 6) |
| [`project_attributes_setting_test_mode_phone_numbers`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode_phone_numbers) | phone numbers that always run in test mode (see step 4) |

`project_attributes_setting_check_spam_or_voicemail` is a hidden system setting: outbound
voicemail checks can run even when it is `False`
([its description](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_check_spam_or_voicemail)).
Don't change it for outbound.

## 3. One use case as a scenario

Write one scenario for one use case ([docs/05-scenarios.md](../docs/05-scenarios.md),
[adjust-scenarios](../skills/adjust-scenarios/SKILL.md)). Example, appointment confirmation:

1. Greet, say the business name, and ask for the person by name.
2. **Confirm who is speaking before any detail.** If it is someone else, offer to call back or
   leave a short message without the appointment details.
3. Say the appointment (day, time, place) and ask: confirm, reschedule or cancel.
4. Reschedule or cancel only through the business's system; otherwise note the wish for staff.
5. Thank the person and end the call.

**Several appointments for one family or group: one call, not one call each.** The business's
system sends one request with a list of items (one per appointment). The agent goes through
them in the same call, and the result has a status per item (confirmed, reschedule asked,
cancelled, not reached). How the list is passed in the request is to confirm with Newo.

## 4. Test an outbound call safely

Each step below is a change or a real call: say which, and ask first.

1. Read `project_attributes_setting_test_mode` and say whether it is on
   ([rule 10](../AGENTS.md#3-rules-always)). If the account already takes real calls, don't
   switch it on: put the tester's phone in `project_attributes_setting_test_mode_phone_numbers`.
   Whether test mode also applies to the number the agent calls out to is to confirm with Newo.
2. Call **only test phones** that belong to the team, with **fake data**: a fake customer name,
   a fake appointment. Never use real customers' data in a test.
3. Test each path: the right person answers, someone else answers, voicemail, no answer, a
   group with two or three items, a reschedule and a cancel.
4. After each call, read the transcript and the logs ([debugging](../docs/debugging/README.md)),
   and check that the result arrived in the business's system with the right status per item.
5. Run each critical path three times: one good call is not proof.

## 5. Roll out in phases

1. **Test phones only** (step 4), until every path passes.
2. **A small live batch**: a few real customers, during business hours, with staff ready to
   check each result the same day. Agree on the batch and the time with the person
   ([rule 8](../AGENTS.md#3-rules-always)).
3. **Review** every call of the batch ([Review conversations](review-conversations.md)) and fix
   what went wrong ([Improve and fix](improve-and-fix.md)).
4. **Widen**: a bigger batch, then the full list. Only then add a second use case.

## 6. Send results to the partner's system

The result goes to the business's system through a webhook: a POST with a JSON body
([docs/integrations/http-rest.md](../docs/integrations/http-rest.md#1-after-every-conversation-session-ended-webhook)).

- **Shared secret:** the receiver checks a secret header. The person types it into
  `project_attributes_setting_session_ended_webhook_auth_header` themselves; it never goes
  through the chat ([rule 4](../AGENTS.md#3-rules-always)).
- **One result per call,** with a status per item for a group call.
- **Plan for a missed result.** Today the result is sent once, with a short timeout and no
  retry (to confirm). The receiver answers fast, and the business's system treats "no result
  after a while" as "not reached", so it can call again or flag it for staff.
- The receiver accepts the same result twice without harm (to confirm whether duplicates occur).

## Calling hours, consent and do-not-call

Rules for calling customers depend on the country and the use case: allowed hours, the consent
the business needs, do-not-call lists, and what the agent must say at the start of the call. The
partner confirms them with the customer before any live call (to confirm with Newo which rules
the Newo platform checks and which are the business's job). The assistant does not decide what is
legal; it asks the person to confirm and notes the answer in `work/<agent>/`.

## After every change

Say three lines ([rule 13](../AGENTS.md#3-rules-always)), for example:

- **Changed:** working-hours check for outbound calls `False` -> `True`.
- **Not changed:** the scenario, the webhook, test mode.
- **Check it by:** schedule a test call to a test phone outside business hours; it should ring at
  the next opening.

## If it goes wrong

| Symptom | Check | Fix |
|---|---|---|
| No call goes out | Outbound enabled on the account? The request from the business's system accepted? | Ask Newo ([operations request](../docs/support/README.md#operations-request)) |
| A call rings at night | `project_attributes_setting_outbound_tasks_working_hours_status`, the hours, the time zone | Set the check on, fix hours or time zone |
| The agent gives details before it knows who answered | The scenario's first steps | Move "confirm who is speaking" first ([adjust-scenarios](../skills/adjust-scenarios/SKILL.md)) |
| The agent mentions an earlier call or another person | `project_attributes_setting_session_ended_reset_persona_attributes` | Set it to `True` |
| A long or private voicemail | `project_representative_agent_voicemail_detection_behavior_instruction` | Shorten it, no details, end with a goodbye |
| A family gets one call per appointment | How the business's system sends the request | Send one request with a list of items |
| No result in the business's system | Webhook URL, auth header, the receiver's logs | Fix the receiver; treat a missing result as "not reached" |
| Real customers called during a test | Test phones only? The batch list? | Stop the batch; tell the person at once |

## How to undo

Put back the old value of each setting you changed ([rule 3](../AGENTS.md#3-rules-always)).
To stop all outbound calls, the business's system stops sending requests; to turn outbound off
on the account, ask Newo support.

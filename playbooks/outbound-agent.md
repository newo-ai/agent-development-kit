# Playbook: an agent that calls customers (outbound)

Goal: the agent calls the business's customers for one clear reason, for example to confirm an
appointment, and the result of each call reaches the business's own system. Start with one use
case, test it with test phones and fake data, then widen step by step.

## First: is outbound on?

Outbound calling is gated by the account setting `make_call_enabled`. It is off on new accounts,
and the platform refuses calls while it is off. **Read it first**, before you plan anything else
(with `GET /api/v1/customer/settings/name/make_call_enabled` **(to confirm: the request)**).

- **On:** no request is needed; go on with [step 2](#2-what-the-partner-configures).
- **Off, or you can't read it:** send the request in [step 1](#1-what-only-newo-does). Who turns it
  on for white-label and partner accounts is **(to confirm)**.

Requests sent late cause most delays ([plan-project](../skills/plan-project/SKILL.md), checklist row
R4). Usage units for outbound calls are Newo's (to confirm with Newo how they are billed).

## When outbound fits

- A short call with one goal: confirm or remind about an appointment, follow up after a visit,
  call back a missed caller.
- The business has the customer's phone number and a reason to call that the customer expects.
- The business's own system (booking, CRM, practice management) decides **who** gets called and
  **when**; the agent makes the call and reports the result.

Not a fit: cold calls to people who did not agree to be called, or long sales calls. Check the
rules first ([US rules](#us-rules-consent-calling-hours-and-do-not-call)).

## 1. What only Newo does

Only when `make_call_enabled` is off, or for the questions below. Draft the request with
[draft-support-request](../skills/draft-support-request/SKILL.md), as an
[operations request](../docs/support/README.md#operations-request) with
`Request: enable outbound`. It needs:

- the account idn;
- calling, SMS, or both;
- expected volume (calls or texts per day or month);
- the start date.

Also ask Newo in the same request:

- which number the customer sees as the caller (to confirm);
- the account's call limits: per number, per hour and at the same time (to confirm).

No keys or customer phone numbers in the request ([rule 4](../AGENTS.md#3-rules-always)).

## 2. What the partner configures

### How a call starts and where the result goes

1. The business's system sends a POST to the account's incoming webhook `outbound_call_webhook`
   (`get_incoming_webhooks` in the Newo MCP shows its URL). Treat the URL like a password: it stays
   out of chats, issues and documents ([rule 4](../AGENTS.md#3-rules-always)). The fields:

   | Field | What it says |
   |---|---|
   | `content` | who to call and why, in plain words |
   | `taskTypes` | what to do, for example `make_call` |
   | `execute_in` or `execute_at` | when: after a delay, or at a set time |
   | `callbackArguments` | the business's own values, such as its appointment id; they come back in the result |

   The exact format of each field is **(to confirm)**.
2. The `outbound` project makes the call, and calls again when nobody answers.
3. The `outbound` project POSTs the result to
   `project_attributes_setting_outbound_request_endpoint`
   ([step 6](#6-send-results-to-the-partners-system)).

The account needs the `outbound` project. Not there: ask Newo in the same request.

### Settings

All of these are settings on the agent. Read each description before a change, show the old and
new value, and wait for a "yes" ([rule 1](../AGENTS.md#3-rules-always)).

| Setting | What it does for outbound |
|---|---|
| [`project_attributes_setting_outbound_tasks_working_hours_status`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_outbound_tasks_working_hours_status) | `True`: outbound calls and texts scheduled outside business hours move to the next open slot |
| [`project_business_working_hours`](../reference/attributes/1-business.md#project_business_working_hours), [`project_business_time_zone`](../reference/attributes/1-business.md#project_business_time_zone) | the schedule and time zone the working-hours check uses |
| [`project_representative_agent_voicemail_detection_behavior_instruction`](../reference/attributes/2-agent.md#project_representative_agent_voicemail_detection_behavior_instruction) | what the agent says to voicemail: keep it short, no private details, end with a goodbye |
| [`project_attributes_setting_follow_up_timer_voice_interval_conversation_started_outbound`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_follow_up_timer_voice_interval_conversation_started_outbound) | how long the agent waits in silence after the call starts before it speaks again |
| [`project_attributes_setting_session_ended_reset_persona_attributes`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_session_ended_reset_persona_attributes) | `True` (Reset Persona): details from one call are not carried into the next |
| `project_attributes_setting_outbound_request_endpoint` | the URL that gets the result of each call; empty: nothing is sent |
| `project_attributes_setting_outbound_request_headers` | the headers sent with the result, a JSON object; holds the shared secret (step 6) |
| `project_attributes_setting_outbound_payload_schema` | extra fields to take from the conversation, a JSON schema |
| `project_attributes_setting_outbound_default_retry_number` | how many times one call is tried in all (default `3`) |
| `project_attributes_setting_outbound_default_retry_timeout` | minutes between tries (default `10`) |
| `project_attributes_setting_outbound_max_active_calls` | how many calls run at the same time (default `50`); the rest wait in a queue |
| [`project_attributes_setting_test_mode_phone_numbers`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode_phone_numbers) | phone numbers that always run in test mode (see step 4) |

The `project_attributes_setting_outbound_...` settings with no link belong to the `outbound`
project and are not in the attribute reference yet. Read each one's own description on the account.

The phone provider and Newo also limit calls: to the same number, per hour, and at the same time.
The numbers are **(to confirm with Newo)**. Ask before a large batch.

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

**Several appointments for one family or group: one call, not one call each (to confirm).** Whether
the platform supports a list is not confirmed; until it is, plan one call per appointment. The
idea: the business's system sends one request with a list of items (one per appointment), the agent
goes through them in the same call, and the result has a status per item (confirmed, reschedule
asked, cancelled, not reached).

## 4. Test an outbound call safely

Each step below is a change or a real call: say which, and ask first.

1. Read `project_attributes_setting_test_mode` and say whether it is on
   ([rule 10](../AGENTS.md#3-rules-always)). If the account already takes real calls, don't
   switch it on: put the tester's phone in `project_attributes_setting_test_mode_phone_numbers`.
   Whether test mode also applies to the number the agent calls out to is to confirm with Newo.
2. Call **only test phones** that belong to the team, with **fake data**: a fake customer name,
   a fake appointment. Never use real customers' data in a test.
3. Test each path: the right person answers, someone else answers, voicemail, no answer, a
   group with two or three items (if Newo confirms lists), a reschedule and a cancel.
4. After each call, read the transcript and the logs ([debugging](../docs/debugging/README.md)),
   and check that the result arrived in the business's system with the right status per item.
5. Run each critical path three times: one good call is not proof.

Other ways to make a call:

- **The portal's own outbound test call:** three calls, then a pause before the next ones.
- **Outbound campaigns** in the Workflow Builder, from a list of contacts: for a batch (step 5), not
  for a first test.
- **GoHighLevel:** the "Make Outbound Call" action in a workflow
  ([gohighlevel.md](../docs/integrations/vendors/gohighlevel.md)).

## 5. Roll out in phases

1. **Test phones only** (step 4), until every path passes.
2. **A small live batch**: a few real customers, during business hours, with staff ready to
   check each result the same day. Agree on the batch and the time with the person
   ([rule 8](../AGENTS.md#3-rules-always)).
3. **Review** every call of the batch ([Review conversations](review-conversations.md)) and fix
   what went wrong ([Improve and fix](improve-and-fix.md)).
4. **Widen**: a bigger batch, then the full list. Only then add a second use case.

## 6. Send results to the partner's system

The `outbound` project POSTs a JSON body to `project_attributes_setting_outbound_request_endpoint`.
This is not the session-ended webhook.

- **What it holds:** the phone number, the task id, the status and the reason the call ended, the
  transcript of an answered call, the fields from
  `project_attributes_setting_outbound_payload_schema`, and the `callbackArguments` of the request.
- **Shared secret:** the receiver checks a secret header. The person types it into
  `project_attributes_setting_outbound_request_headers` themselves; it never goes through the chat
  ([rule 4](../AGENTS.md#3-rules-always)).
- **Transcripts are private** ([rule 5](../AGENTS.md#3-rules-always)): the endpoint uses HTTPS and
  belongs to the business.
- **The call is retried; the result is not.** An unanswered call is tried again
  (`..._outbound_default_retry_number`, `..._outbound_default_retry_timeout`). The result POST is
  sent once. So the receiver answers fast, and the business's system treats "no result after a
  while" as "not reached". "A while" is longer than all the tries together.
- The receiver accepts the same result twice without harm (to confirm whether duplicates occur).

## US rules: consent, calling hours and do-not-call

**Not legal advice: the partner confirms the rules with the customer's counsel before any live
call.** The assistant does not decide what is legal; it asks the person to confirm and notes the
answer in `work/<agent>/`. This is a short summary of the US federal rules (the TCPA). States and
other countries have their own.

- **An AI voice counts as an artificial voice.** The FCC's rules for prerecorded calls apply to the
  agent's calls ([FCC 24-17](https://docs.fcc.gov/public/attachments/FCC-24-17A1.txt)).
- **Consent before the call.** An autodialed, prerecorded or artificial-voice call to a mobile phone
  needs the person's prior express consent, except in an emergency or under an FCC exemption. With
  advertising or telemarketing in it, it needs prior express **written** consent
  ([FCC 24-17](https://docs.fcc.gov/public/attachments/FCC-24-17A1.txt)).
- **Informational or telemarketing.** An informational call sells nothing; the FCC's examples are a
  fraud alert, a package delivery and a school closing. It still needs consent on a mobile phone,
  but not in writing ([FCC 12-21](https://docs.fcc.gov/public/attachments/FCC-12-21A1.txt)). For
  appointment reminders, the FCC has a narrow exemption for healthcare providers, with conditions:
  for example, at most one message a day and three a week, and no advertising or billing
  ([FCC rule 64.1200(a)(9)(iv)](https://www.law.cornell.edu/cfr/text/47/64.1200)). Counsel confirms
  which kind yours is.
- **Say who is calling.** An artificial-voice message identifies the business behind the call, and a
  telemarketing one also offers a way to opt out
  ([FCC 24-17](https://docs.fcc.gov/public/attachments/FCC-24-17A1.txt)).
- **Calling hours.** No telephone solicitation to a residential subscriber before 8 a.m. or after
  9 p.m., **in the called person's local time**
  ([FCC rule 64.1200(c)(1)](https://www.law.cornell.edu/cfr/text/47/64.1200)). The platform's check
  (`project_attributes_setting_outbound_tasks_working_hours_status`) uses the **business's** hours
  and time zone, and does not check a retry again: for customers in other time zones, the
  business's system chooses the time.
- **Do-not-call lists.** The National Do Not Call Registry covers sales calls to landlines and
  mobiles ([FCC 23-107](https://docs.fcc.gov/public/attachments/FCC-23-107A1.txt)). Whether the
  platform checks it is (to confirm): the business's system checks before it sends a number.
- **"Don't call me again."** A person may withdraw consent in any reasonable way, and the business
  honours it within 10 business days at most
  ([FCC 24-24](https://docs.fcc.gov/public/attachments/FCC-24-24A1.txt)). Stop at once: staff also
  take the number off the business's list. The `outbound` project cancels calls to a person who told
  the agent this (to confirm).

## After every change

Say three lines ([rule 13](../AGENTS.md#3-rules-always)), for example:

- **Changed:** working-hours check for outbound calls `False` -> `True`.
- **Not changed:** the scenario, the webhook, test mode.
- **Check it by:** schedule a test call to a test phone outside business hours; it should ring at
  the next opening.

## If it goes wrong

| Symptom | Check | Fix |
|---|---|---|
| No call goes out | Is `make_call_enabled` on? The request from the business's system accepted? | Ask Newo ([operations request](../docs/support/README.md#operations-request)) |
| A call rings at night | `project_attributes_setting_outbound_tasks_working_hours_status`, the hours, the time zone; the customer's own time zone; a retry | Set the check on, fix hours or time zone; send the request earlier in the day |
| The agent gives details before it knows who answered | The scenario's first steps | Move "confirm who is speaking" first ([adjust-scenarios](../skills/adjust-scenarios/SKILL.md)) |
| The agent mentions an earlier call or another person | `project_attributes_setting_session_ended_reset_persona_attributes` | Set it to `True` |
| A long or private voicemail | `project_representative_agent_voicemail_detection_behavior_instruction` | Shorten it, no details, end with a goodbye |
| A family gets one call per appointment | How the business's system sends the request | One call for a list is not confirmed (step 3): ask Newo |
| No result in the business's system | `..._outbound_request_endpoint`, `..._outbound_request_headers`, the receiver's logs | Fix the receiver; treat a missing result as "not reached" |
| Real customers called during a test | Test phones only? The batch list? | Stop the batch; tell the person at once |

## How to undo

Put back the old value of each setting you changed ([rule 3](../AGENTS.md#3-rules-always)).
To stop all outbound calls, the business's system stops sending requests; to turn outbound off
on the account (`make_call_enabled`), ask Newo support.

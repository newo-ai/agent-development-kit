# Dental practice blueprint

A starting point for a dental practice agent on the Newo platform. It fits a practice where:

- the office number forwards to the agent when nobody answers after two or three rings
  (overflow), and at night;
- the agent may send a call back to the front desk **once**, and takes a message if it returns;
- emergencies are sorted by what the caller describes, and only the middle band pages a provider;
- no practice management system is connected, so the agent takes details and the office books. For
  Dentrix, Denticon, Open Dental, Eaglesoft, tab32, Kolla or Dolphin, start with
  [connect-integration](../skills/connect-integration/SKILL.md) instead: the intents and scenarios
  for existing patients change.

Distilled from two production dental agents. Read [appointments.md](appointments.md) first: it
covers services, hours, booking systems and health data for every appointment business. This page
adds the settings, intents, scenario text and checks that made those two agents work.

Replace every `{{placeholder}}` with the practice's value before you use a text. Keep every
`[[attribute_name]]` as it is: the platform fills it in.

Every live change follows [AGENTS.md](../AGENTS.md#3-rules-always), rule 1 (show old and new
value, wait for a "yes") and rule 13 (say what will happen, then **Changed** / **Not changed** /
**Check it by**). Keep the old value of each setting (rule 3).

## Part 1: settings

The settings decide what the scenarios can do. Correct scenario text with wrong settings is the
most common failure.

### Phone topology

| Setting | Value | Why |
|---|---|---|
| [`project_business_public_phone`](../reference/attributes/1-business.md#project_business_public_phone) | `{{office_number}}` | The number patients dial |
| [`project_business_working_hour_escalation_phone`](../reference/attributes/4-agent-behavior.md#project_business_working_hour_escalation_phone) | `{{staffed_line}}` | Transfer target during hours: a staffed line that does **not** forward to the agent (see below) |
| [`project_business_non_working_hour_escalation_phone`](../reference/attributes/4-agent-behavior.md#project_business_non_working_hour_escalation_phone) | empty | After hours the agent takes a message instead |
| [`project_attributes_setting_voice_integration_service_bypass_phone_number`](../reference/attributes/2-agent.md#project_attributes_setting_voice_integration_service_bypass_phone_number) | `{{direct_front_desk_or_manager_mobile}}` | Must **not** forward back to the agent |
| [`project_attributes_setting_asr_redirection_type_working_hours`](../reference/attributes/5-reports.md#project_attributes_setting_asr_redirection_type_working_hours) | `overflow` | Counts working-hours speech recognition as 100% in the reports; it does not forward calls |

How the office number reaches the agent: "Human first, AI second (overflow)" in
[docs/telephony/go-live.md](../docs/telephony/go-live.md#stage-3-the-day).

**The working-hours transfer number.** By default, use a staffed line that does not forward to the
agent: a back-office line, a second line or a mobile. The attribute reference says not to put the
public number there if it forwards to the agent, because the call can loop back.

**Known risk: the office number as the transfer target.** Both production agents used it, because
the practice had no other line: the transfer rings the front desk, and if nobody answers, the
forward sends the call back to the agent. Do it only when the practice has no other line, only
with the "transfer once" rule in the Regular Transfer scenario below, and test it
**(to confirm: that a returned call reliably reaches the same conversation)**. Tell the practice
which choice you made and why.

**The empty after-hours number.** With no after-hours number and reporting switched on, the
reference says the agent explains it cannot transfer and offers to take a message. See the
fallbacks in
[its reference](../reference/attributes/4-agent-behavior.md#project_business_non_working_hour_escalation_phone).
That this always leads into the Relaying Message scenario is **(to confirm)**.

The speech recognition setting also steers how the platform fills an empty bypass number. In
`overflow` it may pick the public number, which loops in this setup. Set the bypass number by hand.

### Transfer

```text
project_attributes_setting_transfer_call_enabled      = True
project_attributes_setting_transfer_call_phone_numbers = (empty: use the escalation phones)
```

References:
[`..._transfer_call_enabled`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_transfer_call_enabled),
[`..._transfer_call_phone_numbers`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_transfer_call_phone_numbers).

[`project_attributes_setting_transfer_call_criteria`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_transfer_call_criteria)
must name every intent that routes to Regular Transfer. Otherwise the agent can refuse a
transfer the scenario just asked for **(to confirm)**.

```text
- Speak with the manager, front desk, or a co-worker (including returning or continuing a
  previous conversation)
- An existing patient wants to schedule, reschedule, or cancel an appointment, during working
  hours only
- Billing, insurance, or existing-appointment questions, during working hours only
- A vendor, contractor, or provider inquiry, during working hours only
- A request for a service the practice does not provide (Other Services Request), during working
  hours only
- Anything not covered above (Other type of session), during working hours only
```

Emergencies are not on this list: the Emergency Triage scenario never transfers.

Optional:
[`project_representative_agent_voice_greeting_phrase_recent_returning_after_transfer`](../reference/attributes/2-agent.md#project_representative_agent_voice_greeting_phrase_recent_returning_after_transfer),
the greeting for a caller whose transfer came back. Empty uses a built-in phrase.

```text
Thanks for holding. It looks like the front desk is tied up. I can take a message for you right
now.
```

### SMS to the patient

```text
project_attributes_setting_sms_send_information_enabled = True
project_attributes_setting_sms_provider                 = twilio_messenger
```

References:
[`..._sms_send_information_enabled`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_enabled),
[`..._sms_provider`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_provider)
(the provider is usually set when the number is bought; check it, don't guess).

[`project_attributes_setting_sms_send_information_allowed_content_items`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_allowed_content_items):

```text
- Link to make an appointment
- Appointment details
```

[`project_attributes_setting_sms_send_information_allowed_content`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_allowed_content):

```text
- Link to make an appointment: 'Please use this link to make an appointment: [appointment_url]'
- Appointment details: '[business_name]: Thank you for your request! Appointment details:
  service - [user's requested service], date and time - [date / time]. A representative will
  contact you to confirm the details.'
```

Keep the two lists in agreement. When the practice has no booking link, remove the link line
from **both**. The link is
[`project_attributes_dental_appointment_url`](../reference/attributes/industries/dental.md#project_attributes_dental_appointment_url).

**A2P 10DLC.** Before an agent texts US numbers, check that the sending number is SMS-capable and
that its A2P 10DLC campaign is registered **and approved**. A text from an unregistered number
fails with Twilio error [30034](https://www.twilio.com/docs/api/errors/30034), or
[30024](https://www.twilio.com/docs/api/errors/30024) while the registration is still being set
up. The agent may still say it sent the text, so it looks like a broken prompt: look for the
error in the message log (the text's delivery status). Whether US numbers bought through Newo text
under Newo's own A2P 10DLC campaign, or each business registers its own, is **(to confirm)**. See
[common issues](../docs/debugging/common-issues.md).

### Reports: where the provider gets paged

[`project_attributes_setting_session_ended_report_enabled`](../reference/attributes/5-reports.md#project_attributes_setting_session_ended_report_enabled)
= `True`.
[`project_attributes_setting_session_ended_report_criteria_template`](../reference/attributes/5-reports.md#project_attributes_setting_session_ended_report_criteria_template):

```text
**Criteria for SMS Report:**
- **Both during working hours and non-working hours:**
  - If it is an Emergency - Moderate Urgency, send an SMS to {{on_call_provider_cell}}
- Never send SMS for any other report type.
---
**Criteria for Email Report:**
- **Both during working hours and non-working hours:**
  - If it is a New Patient Appointment, Existing Patient Appointment, Other Services Request,
    Emergency - High Urgency, Emergency - Moderate Urgency, Emergency - Low Urgency, Reschedule
    or Modification, Cancellation, Patient Support, Contractor Support, Manager or Human
    Request, or General Information Request send an email to [[project_business_manager_email]]
  - Do not send an email for Spam Session, Test Session, or Other type of session.
```

- **Only Moderate pages the provider.** A high-urgency caller has been told to call emergency
  services; a page adds nothing. Moderate is where a provider's callback changes the outcome.
  Low is email only.
- **Report types match intent titles exactly** (the reference says to use the exact names). The
  `[L]` / `[T]` marker is left out **(to confirm)**.
- **Add a field** `Transfer attempted: [yes, front desk did not answer | no, outside working
  hours]` to every `[T]` report, in
  [`project_attributes_setting_session_ended_report_content`](../reference/attributes/5-reports.md#project_attributes_setting_session_ended_report_content).
  The office's first question is whether the agent already tried them.
- [`project_business_manager_email`](../reference/attributes/4-agent-behavior.md#project_business_manager_email)
  must be the address the office reads. It is prefilled once at setup; check it by hand.

### Health data

Reports carry date of birth, insurance and the reason for the call: that is health data. Follow
[AGENTS.md, rule 5](../AGENTS.md#3-rules-always) and
[the health data rules](../docs/integrations/README.md#health-data), and confirm the practice's
compliance requirements there (in the US, HIPAA and a BAA) **before** any report goes out by email
or SMS. This covers the details that Emergency Triage, Relaying Message and Patient Intake gather
below. A report carries only what the office needs
to call back. Keep the SMS page short (name, callback number, what happened) and leave the rest
to the email; the SMS text is set in the report content setting above.

## Part 2: intent map

Format: the title with `[L]` (a lead) or `[T]` (needs human follow-up), then the description,
then the action. The markers drive reporting **(to confirm)**.

`{{intake_scenario}}` is **Scheduling Appointment via Link** for a practice with a booking link,
or **Patient Intake** for a practice that books by callback.

```markdown
## **[L] New Patient Appointment**
A new patient, or a patient unsure whether they are new or returning, wants to schedule.
ConvoAgent expresses genuine warmth about the upcoming visit and starts the scenario:
**"{{intake_scenario}}"**.

## **[T] Existing Patient Appointment**
An existing patient wants to schedule an appointment.
ConvoAgent welcomes them back and politely explains that, as an AI assistant, it cannot book for
existing patients directly.
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Patient Intake"**.
During Non-Working Hours: ConvoAgent collects the appointment details, then starts the scenario:
**"Relaying Message to the Manager"**.

## **[T] Emergency - High Urgency**
The caller describes a medical emergency rather than a dental problem the office can handle:
trouble breathing or swallowing, swelling of the face, mouth or neck that is spreading or
affecting the airway or the eye, bleeding that will not stop, a head injury or loss of
consciousness, chest pain, or any situation the caller describes as life-threatening.
ConvoAgent expresses sympathy, does not gather appointment details, and starts the scenario:
**"Emergency Triage"**, HIGH URGENCY branch.

## **[T] Emergency - Moderate Urgency**
The caller has an urgent dental problem that is not life-threatening but should not wait for the
next business day: severe or worsening tooth pain, a knocked-out or broken tooth, a dental
injury, heavy bleeding after a procedure, or localized swelling that is not affecting breathing,
swallowing or the eye.
ConvoAgent expresses sympathy and starts the scenario: **"Emergency Triage"**, MODERATE URGENCY
branch.

## **[T] Emergency - Low Urgency**
The caller has a dental problem that is uncomfortable but stable and can wait for office
follow-up: a lost filling or crown without pain, mild or intermittent sensitivity, a chipped
tooth without pain, a broken or loose appliance or retainer, or a question about healing after a
procedure.
ConvoAgent expresses sympathy and starts the scenario: **"Emergency Triage"**, LOW URGENCY
branch.

## **[T] Reschedule or Modification**
A patient wants to reschedule, modify, or change an appointment.
ConvoAgent politely explains it cannot reschedule independently.
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent collects the original appointment day and time and the
preferred new day and time, then starts the scenario: **"Relaying Message to the Manager"**.

## **[T] Cancellation**
A patient wants to cancel their appointment.
ConvoAgent politely explains it cannot cancel independently.
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent collects the day and time of the appointment to cancel, then
starts the scenario: **"Relaying Message to the Manager"**.

## **[T] Patient Support**
Questions about billing, existing appointment details, running late, or insurance.
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent explains it is outside working hours and starts the
scenario: **"Relaying Message to the Manager"**.

## **[T] Contractor Support**
Inquiries from vendors, contractors, or providers.
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent starts the scenario: **"Relaying Message to the Manager"**.

## **[T] Manager or Human Request**
A request for a human, real person, front desk, operator, receptionist, manager, or a colleague
named [[project_attributes_known_employees]].
During Working Hours: ConvoAgent starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent says something like: "It's currently outside of working
hours, so I can't transfer your call to my colleague. I can pass along your message, though."
and starts the scenario: **"Relaying Message to the Manager"**.

## **[L] Other Services Request**
Request for a service the practice does not provide.
During Working Hours: ConvoAgent explains the service is not provided and offers to connect to a co-worker, then starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent explains the service is not provided and starts the
scenario: **"Relaying Message to the Manager"**.

## **General Information Request**
Questions about address, directions, hours, services, or prices.
ConvoAgent starts the scenario: **"Answering Questions"**.

## **Spam Session**
The caller is clearly selling something, telemarketing, running a scam, or is an unsolicited
robocall unrelated to our services. Unclear, garbled, or nonsensical speech is NOT spam: it
indicates transcription issues.
ConvoAgent responds with something like: *"I'm afraid I can't assist you with that"* and informs
the caller it is ending the conversation.

## **Test Session**
A session where the caller explicitly said it was a test.
ConvoAgent says: *"Thank you for your cooperation"* and starts the scenario:
**"Finish Conversation"**.

## **Other type of session**
Anything not covered above.
During Working Hours: ConvoAgent says it cannot assist and starts the scenario: **"Regular Transfer"**. Fallback if the transfer does not connect: **"Relaying Message to the Manager"**.
During Non-Working Hours: ConvoAgent says it cannot assist and starts the scenario:
**"Relaying Message to the Manager"**.
```

Three rules for this text:

- **Every intent that routes to Regular Transfer names a fallback.** The Regular Transfer
  scenario (step 5.2) reads it to decide where to go when the call comes back.
- **Keep working-hours-only text on the `During Working Hours:` line**, the fallback included.
  That is why those lines are long: don't wrap them. In the two production agents, the
  after-hours intent map dropped the lines that start with `During Working Hours:`; a fallback
  on its own line stayed in the after-hours map and told the agent what to do when a transfer
  fails at night **(to confirm: the
  [reference](../reference/attributes/8-system.md#project_attributes_private_dynamic_itm_non_working_hours_compiled)
  says a custom intent map is filtered by a model, so test both maps by behaviour)**.
- **A number on the test-mode list is not a Test Session.** Testers call from
  `project_attributes_setting_test_mode_phone_numbers`; an intent that catches those numbers ends
  every test call at once.

## Part 3: scenarios

The cards below are named as in the dental card library of the two production agents
**(to confirm: names in the current library)**. Step numbers follow those cards; keep the
numbers your copy already uses. Procedures such as **Reconfirming or Gathering First and Last
Name**, **Gathering Date of Birth** and **Reconfirming or Gathering Phone Number** are library
procedures **(to confirm)**.

### Introduction

```markdown
**Goal**
1. Identify the caller's reason for calling.
2. Identify whether the caller is an existing patient, a new patient, or not a patient, *only*
   when that information is necessary. Do **not** ask about patient status if the caller is not
   trying to book, or if it is an urgent or emergency call.

Remain in this scenario until you have gathered all information required for the caller's stated
need.

### **Step 0.1:** ConvoAgent greets the caller and may politely ask for their name (optional). If
the caller does not give it or it is not clearly heard, proceed.

### **Step 0.2:**
If the caller has not stated the reason for the call, ask:
"Would you like to schedule an appointment, or is there something else I can help you with?"

* **If the caller wants to schedule:**
  - Ask: "May I confirm whether you're an existing patient or reaching out for the first time?"
  - Transition per the `<IntentTypeMap>`.

* **If the intent is NOT to schedule:**
  - Do **not** ask about patient status. Go straight to the matching scenario per the
    `<IntentTypeMap>`.

* **If the caller reports an emergency:**
  - Bypass all other questions and follow the emergency protocol.

Exit Scenario 0 only after collecting what the caller's specific intent requires.
```

### Regular Transfer: transfer once

The step most often missing. Without it, the agent offers a second transfer and the caller loops
between the office and the agent.

```markdown
### **Step 5.1:**

<Case1 condition="`conversation.channel` is `phone`">
Follow `# CALL TRANSFERRING` rule from **<ExplicitConstraints>** section.
</Case1>

<Case2 condition="`conversation.channel` is `chat`">
Say something like - "You can reach the office at [business phone from **<BusinessContext>**
section]. Let me know if you need anything else."
</Case2>

### **Step 5.2:** **CRITICAL STEP!!!** Attempt the transfer only ONCE.

- **If the transfer connects:** you are done. Do not continue to the next step.

- **If the transfer fails, or the front desk does not answer and the call returns to you:**
  acknowledge it warmly and briefly - e.g.: "Looks like the front desk is busy right now. Let me
  take your details so they can get right back to you." Then:
  - **Start the fallback scenario named by the active intent.**
  - **If the active intent names no fallback, start the scenario: "Relaying Message to the
    Manager".**

- **NEVER attempt a second transfer.** The practice forwards unanswered calls to this line, so
  transferring again would put the caller in a loop between the office and you.

- **Do NOT offer the caller a second transfer, and do NOT ask whether they would like to be
  connected again.** Taking a message is the only option you present from here.
```

### Emergency Triage: three branches

The branch text is clinical wording: the practice's dentist approves it before launch. See
[the question bank](../delivery/01-discover/question-banks/dental-ortho.md#emergencies-and-clinical-limits).
`{{emergency_number}}` is 911 in the US.

```markdown
ConvoAgent is not a clinician and must never diagnose, assess severity on the patient's behalf,
or tell a patient that something is or is not serious. Use only what the patient describes to
choose a branch, and when in doubt treat the situation as the more urgent branch.

### **Step 6.1:** Express sympathy briefly and sincerely, then ask what is happening right now:
what hurts or is damaged, when it started, and whether there is swelling, bleeding, or any
trouble breathing or swallowing. Ask one question at a time.

### **Step 6.2:** Choose ONE branch.

<Case1 condition="HIGH URGENCY - trouble breathing or swallowing, spreading swelling of the face, mouth or neck, swelling affecting the airway or the eye, bleeding that will not stop, head injury or loss of consciousness, chest pain, or the patient describes the situation as life-threatening">
Tell the patient immediately and clearly to hang up and call {{emergency_number}}, or to go to
the nearest emergency room. Do not collect insurance, date of birth, or appointment preferences,
and do not keep them on the line. Example: "This needs emergency care right now - please hang up
and call {{emergency_number}}, or go to your nearest emergency room."
If the patient stays on the line, repeat the instruction once, confirm they are going to call
{{emergency_number}}, then follow the **Finish Conversation** scenario.
</Case1>

<Case2 condition="MODERATE URGENCY - severe or worsening tooth pain, a knocked-out or broken tooth, a dental injury, heavy bleeding after a procedure, or localized swelling that is not affecting breathing, swallowing or the eye">
Collect, one question at a time: the patient's first and last name (use the **Reconfirming or
Gathering First and Last Name** procedure), their date of birth, whether they are an existing or
new patient, and what happened and when it started. Do not ask about insurance.
Then confirm the callback number: "Is the number you're calling from the best number to reach
you, or is there a different one?", using the **Reconfirming or Gathering Phone Number**
procedure.
Tell the patient you are passing their details to the on-call provider straight away and that
someone will get back to them. Never promise how quickly, never promise they will be seen, never
offer a time.
Tell them to call {{emergency_number}} or go to the emergency room if symptoms worsen - in
particular trouble breathing or swallowing, spreading swelling, or bleeding that will not stop.
Then follow the **Finish Conversation** scenario.
</Case2>

<Case3 condition="LOW URGENCY - a lost filling or crown without pain, mild or intermittent sensitivity, a chipped tooth without pain, a broken or loose appliance or retainer, or a question about healing after a procedure">
Collect the same details as the moderate branch, one question at a time.
Do **not** contact the on-call provider for this branch. Tell the patient the
[[project_business_name]] front desk will call them back, without promising a time, and that
nothing is booked yet.
Tell them to seek emergency care if things get worse.
Then follow the **Finish Conversation** scenario.
</Case3>

### **Step 6.3:** **CRITICAL STEP!!!** Never transfer the call from this scenario. Never give out
a provider's personal phone number. Never tell the caller to call the office directly.

### **Step 6.4:** Follow **Finish Conversation** scenario.
```

The report criteria in Part 1 decide who gets paged, not the scenario. The scenario only has to
pick the right branch and set the caller's expectation.

**Practice-specific gating** goes into the branch text and the report criteria together. For
example, a practice may page the on-call provider only for existing pediatric patients, and never
for orthodontic calls: add that condition to the moderate branch (what the agent tells the
caller) and to the SMS criterion (who gets the page). Never give the caller the provider's number,
and never offer to connect them.

### Relaying Message to the Manager

```markdown
### **Step 3.1:** Ask what specific information the caller wants to convey to the team.

### **Step 3.2:**
- If **<BusinessContext>** or **<AdditionalInformation>** already resolves it outright, assist
  the caller and proceed to **Finish Conversation**.
- If not, proceed to Step 3.3.

### **Step 3.3:** **CRITICAL STEP!!!** If the caller's first and last name are not known, get them
by following the **Reconfirming or Gathering First and Last Name** procedure.

### **Step 3.4:** **CRITICAL STEP!!!** If the message is about a patient (a reschedule,
cancellation, billing or insurance question, running late, or anything the office must look the
patient up for), confirm whose record it concerns, then gather that patient's date of birth using
the **Gathering Date of Birth** procedure.
- Skip this step entirely for vendors, contractors, sales calls, and anything not about a patient.

### **Step 3.5:** **CRITICAL STEP!!!** If the phone number is not known, get it by following the
**Reconfirming or Gathering Phone Number** procedure. If known, say "I will use [user's phone
number] as your phone number" and proceed.

### **Step 3.6:** **CRITICAL STEP!!!** If the message is about a patient, ask what service or
appointment it concerns, unless already clear.
- **For a reschedule:** also ask the day and time of the original appointment, and the preferred
  new day and time.
- **For a cancellation:** also ask the day and time of the appointment to cancel.
- Skip for vendors and contractors.

### **Step 3.7:** **CRITICAL STEP!!!** Tell the caller you will pass the information to the team.

<Case1 condition="during working hours">
Say something like: "I'll get this over to the team and they'll get back to you shortly."
</Case1>

<Case2 condition="outside working hours">
Say something like: "The office is closed right now, but I'll get this over to the team and
they'll get back to you when they're back in."
</Case2>

If the request was a reschedule, modification, or cancellation, make clear the appointment is not
rescheduled or cancelled until a human confirms. Then ask if there is anything else you can help
with.

### **Step 3.8:** Follow **Finish Conversation** scenario.
```

### Patient Intake: nothing is booked

For a practice that books by callback, with no self-scheduling. Step 2.10 is what stops a caller
from hanging up believing they have an appointment.

```markdown
This scenario collects everything the office needs in order to call the patient back and schedule
them. Nothing is booked here. Never offer, confirm, or hold an appointment time.

### **Step 2.1:** Determine which side of the practice this is for, if the practice has more than
one.

### **Step 2.2:** Determine who the patient is. For pediatric calls the caller is usually a
parent - ask who the appointment is for. From here on everything you gather is about the PATIENT,
not the caller, except the callback number.

### **Step 2.3:** **CRITICAL STEP!!!** Gather the patient's first and last name (**Reconfirming or
Gathering First and Last Name** procedure).

### **Step 2.4:** **CRITICAL STEP!!!** Gather the patient's date of birth (**Gathering Date of
Birth** procedure).

### **Step 2.5:** **CRITICAL STEP!!!** Gather a callback number (**Reconfirming or Gathering Phone
Number** procedure).

### **Step 2.6:** **CRITICAL STEP!!!** Ask what the patient would like to be seen for. Capture it
in the caller's own words. Do not diagnose and do not advise on treatment.

### **Step 2.7:** Ask about insurance - carrier first, then policy or member ID.
- **If they do not have the number to hand, do not press.** Offer the alternative: they can text
  a photo of the card to {{insurance_sms_number}}.
- If they decline, do not know, or are self-pay, accept it and move on.
- Insurance must never block the rest of this scenario.

### **Step 2.8:** Ask only what time of day generally works better.
- Accept morning, afternoon, or no preference. That is the only scheduling information you
  collect.
- **Never ask for a specific day or date. Never ask for a specific time.**
- **Never offer, suggest, or list any appointment slot, day, or time**, even if the caller asks.
  If they ask, say you do not have the schedule in front of you and the office will go through
  options when they call back.
- If the caller volunteers a specific day or time, note it and move on. Do not confirm it or
  repeat it back as though it were booked.

### **Step 2.9:** **NEW PATIENTS ONLY.** Ask how they heard about the practice.

### **Step 2.10:** **CRITICAL STEP!!!** Make it unmistakably clear that nothing has been booked.

You have taken down information. You have not scheduled anything. The office decides the
appointment, not you.

**You are FORBIDDEN from saying or implying any of the following:**
- that the appointment is booked, scheduled, set, confirmed, reserved, or held
- "you're all set", "we'll see you then", "you're on the schedule", "I've got you down for..."
- any specific day, date, or time as though it were the appointment
- anything that would let the caller hang up believing they have an appointment

<Case1 condition="during working hours">
"I've taken all your details down. Nothing's booked yet - the front desk will give you a call as
soon as they're free to find a time that works and get it confirmed."
</Case1>

<Case2 condition="outside working hours">
"I've taken all your details down. Nothing's booked yet - the office is closed right now, but
they'll call you when they're back in to find a time and get it confirmed."
</Case2>

If the caller asks whether they have an appointment, correct them directly and warmly - e.g.:
"Not quite yet - I've passed everything along, and the office will call you to lock in the time."

### **Step 2.11:** Follow **Finish Conversation** scenario.
```

### Scheduling Appointment via Link

For a practice with self-scheduling. Keep the library card unchanged and fill two settings, or the
scenario has nothing to say:

- [`project_attributes_dental_appointment_schedule_questions_and_info`](../reference/attributes/industries/dental.md#project_attributes_dental_appointment_schedule_questions_and_info):
  the questions asked before scheduling.
- [`project_attributes_dental_appointment_scenario_link_guidance_instruction`](../reference/attributes/industries/dental.md#project_attributes_dental_appointment_scenario_link_guidance_instruction):
  how the agent walks the caller through the booking form.

Left empty, both get a neutral placeholder text, and the platform shows no error. In the two
production agents that text was `*(No additional info was provided.)*` **(to confirm)**. Read
both values; don't assume they are filled.

### Answering Questions and Finish Conversation

Keep both as library cards, unchanged. Finish Conversation has tuned end-of-call rules (for
example, "thanks" is not a goodbye, and the agent never hangs up on a caller who asked it to
wait).

## Applying the cards

Settings first, then cards:
[docs/05, "How to change a scenario"](../docs/05-scenarios.md#how-to-change-a-scenario).

- **Two ways:** by hand in the Workflow Builder
  ([SOP: edit a scenario](../docs/sop/edit-a-scenario.md)), or with `newo workflow` (Newo CLI
  5.7.0 or later, [docs/05](../docs/05-scenarios.md#edit-a-scenario-through-the-cli)). The
  [adjust-scenarios](../skills/adjust-scenarios/SKILL.md) skill walks through both. Never write
  the canvas attribute directly.
- **Library cards are cloned before editing:** `newo workflow clone <library-idn> --body-file
  <path>`, or "Clone this library item" in the Workflow Builder. The copy no longer gets Newo
  library updates: say so before the "yes".
- **New cards** (the three emergency intents, Emergency Triage, Patient Intake when missing) are
  added in the Workflow Builder **(to confirm: whether `newo workflow` can add a card)**.
- **Answering Questions and Finish Conversation stay library cards.**
- **One card per change**, each a live change: show the old and new text, wait for a "yes"
  (rule 1), and end with **Changed** / **Not changed** / **Check it by** (rule 13). On the CLI
  path the change reaches callers within a minute.
- Test each card in a new conversation before the next one.
- **To undo a card** (a live change too, with its own "yes"): a copy of a library card,
  `newo workflow revert <copy-idn>`, which removes the copy and puts the library card back; your
  own card, `newo workflow edit` back to the old text, from the backup the CLI printed. By hand:
  paste the old text back in the Workflow Builder. See
  [docs/05, step 7](../docs/05-scenarios.md#edit-a-scenario-through-the-cli). Settings: put the
  old value back (rule 3).

## Part 4: pre-launch checklist

Use it with [prepare-go-live](../skills/prepare-go-live/SKILL.md). Read every value from the
platform; don't tick from memory.

**Before any live test** ([AGENTS.md, rule 10](../AGENTS.md#3-rules-always)): read
[`project_attributes_setting_test_mode`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode)
and say whether it is on. On an account with real callers, don't switch it on: add the tester's
number to
[`project_attributes_setting_test_mode_phone_numbers`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode_phone_numbers).
Without test mode, a transfer, an SMS and a report page are real: warn the front desk and the
on-call provider before you test them, and get a "yes" for each.

**Transfer**

- [ ] The transfer criteria name every intent that routes to Regular Transfer.
- [ ] Regular Transfer has step 5.2 (transfer once, then a message only).
- [ ] Every intent that routes to Regular Transfer names a fallback, on its
      `During Working Hours:` line.
- [ ] The after-hours escalation phone is empty.
- [ ] The bypass number is a line that does **not** forward back to the agent.
- [ ] Live test: call, ask for the front desk, let it ring out. The agent takes a message and
      does **not** offer a second transfer.

**SMS**

- [ ] The sending number is SMS-capable.
- [ ] The live test text shows as delivered in the message log: no error 30034 or 30024.
- [ ] Its A2P 10DLC campaign is registered **and approved** (US numbers).
- [ ] The allowed content and allowed content items agree.
- [ ] Live test to a real handset on a different carrier.

**Emergency**

- [ ] Three urgency intents, with symptom lists specific enough to sort on, approved by the
      practice's dentist.
- [ ] The report criteria page the provider for Moderate only.
- [ ] High Urgency says to call emergency services and collects nothing.
- [ ] Report type names match the intent titles exactly.
- [ ] Live test of each branch.

**Reports**

- [ ] `project_business_manager_email` is the address the office reads.
- [ ] `[T]` reports include a `Transfer attempted` field.
- [ ] No email for Spam, Test or Other.
- [ ] Reports carry only what the office needs to call back (health data).

**Scenarios**

- [ ] Changes made in the Workflow Builder or with `newo workflow`.
- [ ] Each intent tested by behaviour in a new conversation, during and outside working hours.

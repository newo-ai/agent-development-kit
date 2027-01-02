# The phase interview

## 4. The phase-1 interview
Ask only what phase 1 needs. Every question below changes one setting (§6). Skip what the website already answered:
show it as a hypothesis instead.

**A wish that changes a standard step:** recommend the standard for the first launch, with the reason and the offer to look at it again after two weeks of real calls (`standard-first.md`).

### 4.1 The business card (confirm the draft from §2.1)
1. Name as callers should hear it; country; languages (primary first; always ask the question in "Languages" below); time zone.
2. Locations: how many; for more than one, does the caller choose a location, or is it decided by something else?
3. Opening hours per location, holidays that matter.
4. The user's work e-mail (the account owner). Never ask for testers' e-mails or phone numbers: the tests use the user's own (§6.6); ask for the user's mobile number only if you do not have it yet, with the reason given in §6.6.
5. Test agent or replacing a live line? (Phase 1 is always a test agent until approval.)
The **country** is asked once and drives the phone-number region, date formats and the default voice. Never ask it
twice in different words, and never set it in more than one place by hand.

**Languages: always ask, also when the site is in one language.** "Should the agent really speak only <language>? In which other languages do people call you, and how often?" Start from what you see: the languages of the site, the area, the staff. The answer becomes one row of the Requirements tab, with the source of each language (`languages.md`), and decides the greeting and the dialogs (`../../nfb-sample-dialogs/references/situations.md`, part 3):
- _One language._ Write it down as decided. No dialogs in other languages.
- _One second language that many callers speak._ Recommend to say it in the greeting, in that language: "También hablo español. (I also speak Spanish.)" The callers then know at once that they can.
- _Many languages._ Recommend one general sentence instead of a list: "I can speak many languages." Ask which ones callers really use: these are the secondary languages. The multilingual switch stays off.
- _A language you found only in an earlier agent._ Ask: "Your earlier agent was also set up for <language>. Do people call you in it?"
When that country is not one where the platform issues a number at creation (the United States, Canada, the United Kingdom, Australia, the Netherlands), tell the user before creation and follow §6.8.
### 4.2 The agent's persona
Propose, do not ask from zero: first name, voice (male or female; the standard voices are Alnilam and Kore), the tone
in a few words, the greeting with the business name. The user edits one line.
### 4.3 Per phase-1 call reason
For each call reason in phase 1, depending on what the agent does with it:
**Booking** (the target action is an appointment):
1. How do you book today? (clickable): booking software or calendar → phase 1 in request mode or mock, real system in
   phase 2 / we take the request and call back → `request` / only callbacks → `callback`.
2. Which services can be booked, and their durations? Propose the list from the site.
3. The lead's fields: required and desirable, asked formally. Which details must a booking, a request or a new lead contain? These fields are what the CRM and the booking system receive, so settle them as a table, not in prose. Propose the profile's fields with two columns of checkboxes, Required and Desirable (for example name, phone, preferred day and time, insurance type, new or existing customer, reason for the visit).
   - Required (requirement: hard): the request does not go out without it; the agent asks again, up to the template's limit. Keep this list short and say so to the user: every required field costs leads, because callers hang up on a long questionnaire. Recommend at most 3-4 besides the phone; ask the user to justify each extra one ("what does the team do with a request that lacks it?").
   - Desirable (requirement: soft): asked once, at a natural moment; "I don't know" or a refusal is a complete answer, and the agent never asks for it again in the same call. Losing a desirable field is acceptable; losing the caller or their goodwill is not (5A.3b).
   - Anything else stays out of the call: the team asks for it when they call back.
   - **The caller's phone number: offer Newo's default as the recommended option** (Newo, 22.12.2026). The agent takes the number from caller ID and asks the caller to confirm only its last 4 digits ("I see you are calling from the number ending in 0142. May I use it for this booking?"). It never asks for a number that the call brought along (health check H55). **Ask once whether the line passes the caller's number on;** a SIP line or a forwarding that does not is a requirement of its own, and then the agent asks for the whole number, with the country code. On a yes the whole number is accepted. On a no the caller dictates the new number, the agent repeats it aloud, and accepts it once the caller confirms. It applies to newly created support and sales agents only: the first install writes the account attribute `project_attributes_setting_phone_last4_check_enabled` as True, and existing agents keep their current behaviour. If the business wants no phone check, set that attribute to False. If it insists on a different rule (read back the whole number, always ask), take the business's rule: write it in the Requirements tab and set it in the account layer, never in a prompt: `gates.gate_relay_ready`, `nouns.phone_ask` (the wording used when taking a message) and, for the booking or link wording and the field's own question, `nouns.phone_confirm`. **(planned: the support pack's default, not yet proven in a live call)**
   - A preferred day and time is answered by a part of the week or day ("end of the week, in the morning") as fully as by a date: never mark an exact date or hour as required for a request.
   Write the table into build-notes.md (Phase-1 details) and the Requirements tab, one row per field with its level. It becomes the template's field settings (§6.4), never text in the services or the prompt.
4. Anything the agent must say or must not promise (prices, waiting times)?
5. **The short booking address.** Some callers cannot get a text; then the agent says the address aloud. Is there a page with a name that is easy to say, such as the site's name and /reservations or /book? Look on the website first and show what you found. A long link with codes does not count. None: recommend one on their own site that leads to the booking page. What the agent does with it: `../../nfb-sample-dialogs/references/situations.md`, part 1.
6. **Requests for the same day** (tonight's table, a visit today), when the team gets them as messages: who sees them in time? Offer it as an option: besides the e-mail, a text to the person on duty, marked URGENT. The business decides; before you promise it, check that the agent's base can send it (`../../nfb-harness/references/agent-anatomy.md`, "Standard functions").
**Knowledge-based questions:**
1. How much documentation do people answering the phone use? (clickable): up to 30 pages → the built-in knowledge base
   (AKB) / 31 pages or more → Knowledge Studio / we have a question-answering system with an API → record it, phase 2.
2. Where is it (site sections, files)? Ask to attach it now.
3. The top 10–20 questions, with the right answers if the user knows them. These become test cases.
**Account-specific requests** (existing customers):
1. The top 3–5 things they want (reschedule, repair status, an order, a bill).
2. In phase 1: hand over (message to the team, or transfer) or mock? Default: hand over.
3. **How are callers verified?** Which fields (phone, name, date of birth, an ID, e-mail), checked against which system or API. Never assume ("phone and full name"). If phase 1 includes verified (authenticated) cases, say before creation which template and scenario can verify them, and what it cannot; e-mail or a spelled name by voice means Grok (§6.7, check Q). In the sheet, write verified (TA) and unverified (TU) cases separately (§5.2).
**Routing (IVR)**: only when phase 1 includes transfers to more than one destination. Then collect destinations,
hours, the questions that split a reason between destinations, emergencies and the rules, as one table, and confirm it
(the routing directory, §6.4). Simple track: one transfer number and its hours at most.
**Sales consultation and qualification**: only when phase 1 sells. What is sold, to whom, how (a short role-play of
6–10 turns where the user plays their best salesperson), the qualifying questions (which may be asked freely, which
only with consent), what makes a hot lead, the target action for it, what happens to other leads.
### 4.4 When a person is needed, and where results go
0. **"Do your customers need a chat on the website too, or only the phone?"** Asked once for every agent, with your recommendation: a chat they already have, or a website where people book, speaks for it. _No:_ no `(T)` dialogs, no chat version, the chat stays as it is. _Yes:_ `(T)` dialogs, the chat version of the contract, the demo page over their website, their colour. Then one more: "May the agent send a text message from the chat? I recommend no: it writes the link into the chat." Everything that follows from it: `../../nfb-contract-forge/references/voice-and-chat.md`, part 2. Write the answer into Requirements. An agent only for a chat: record it (`tools/build.py start --channel chat`); its text run is then the full run, and no voice step applies.
1. **Transfer**: allowed in phase 1? At which hours? (In phase 1 transfers go to the user's own number, §6.6, not a question; real numbers come at go-live.)
2. **Messages and reports**: to which e-mail (in phase 1: the user's own, §6.6, not a question). Which fields the team needs in the report;
   what goes out during the call and what after it, and that nothing goes out twice: `../../nfb-contract-forge/references/two-kinds-of-sends.md`. They want a lead sent the moment the number is known: explain kindly why the end is better (the same file);
   propose the profile's default. **The End of Session Report, the summary and the statistics after each call are off on a new agent** and are not offered; the messages of the call itself go out as always. The business asks for them in its own words: a row in the Requirements, and `../../nfb-contract-forge/references/two-kinds-of-sends.md`, "The analysis after the call". Then who gets which report is set in the report criteria attribute, so ask only who gets it and which fields. With the report on, after the call only what is new since a message already sent goes out, so the team never gets the same request twice; this is the account attribute `project_attributes_setting_session_ended_report_only_new_information_enabled`. A template may come with the report switched on: the build switches it off. An existing agent keeps its settings until they are set by hand.
3. **After hours**: what the agent says and does.
4. **Urgent cases**: is there a case where the agent must send the caller elsewhere at once (an emergency number, a
   duty line)?
### 4.5 Never
What the agent must never do or say: promises, prices it may not quote, medical or legal advice, data it must not ask
for.

---
Where the § references lead (open one only when the step needs it):
- §2.1: `../../nfb-discovery/references/website-and-connectors.md`
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A.3b: `contract.md`
- §6: `../../nfb-build/SKILL.md`
- §6.4, §6.6: `../../nfb-build/references/settings.md`
- §6.7: `../../nfb-build/references/voice-and-languages.md`
- §6.8: `../../nfb-build/references/phone-number.md`
- checks A-R, AL: `../../nfb-build/references/checks-a-r.md`; S-AK: `../../nfb-build/references/checks-s-ak.md`; AM-AV: `../../nfb-build/references/checks-from-runs.md`

# The automatic test caller of Knowledge Studio

### 8.2b Automatic test calls
Knowledge Studio has a test caller of its own. It plays the customer of a test case and speaks with the tested agent over WebRTC, straight into its voice connector. **Nothing is created for it:** no second Newo agent, no second account, no phone number, no plan, no terms to accept. It does not grade: a separate helper does, from the tested agent's own session, as for any call (`run.md`, §8.2, step 4). In the chat call it "automatic test caller".

**An older Flight Book or an older session speaks of an "assessor"**, a separate caller agent with a number of its own. It is not used any more: create none, look for none, ask for none. The tool is still named `start_assessor_run`; never pass `assessor_organization_id`. An assessor account that the user already has stays as it is: it is theirs to keep or to close.

## Several calls at once
**Pass `calls_at_once`: `5` in every run with more than one case.** Without it Studio plays one call at a time, and a run of twelve cases takes several times as long. Five is the most for one run; a higher value is refused before any call. Studio has ten places for all people together, and a call above that waits by itself. Several runs may go on together, but on one agent count their calls as one number: five.
- **A long pause may come from the run, not from the agent.** A first measurement showed no slower answers with five calls, but an agent can work through its calls in one queue. **Look at that before the run:** `project_attributes_setting_contract_queue_per_caller_enabled` is `True` on the test agent (health check H40). Still, a case with a long pause, or where an action came late, is played once more alone (`calls_at_once`: `1`) before you fix it as the agent's defect. Good alone, and it happens again in the run: go down to 3 and note it in the run header.
- **Every case gets its own caller number from Studio.** So the agent does not mix the callers up, and no pause between the cases is needed. Give `caller_phone` only when the agent must know the caller by the number: a fictional one, `+1`, area code, `555`, `0100` to `0199`. Cases with the same number are played one after another, two minutes apart; Studio keeps the pause.
- **One after another, in runs of their own:** cases that use the same table, slot or record, a case with a time window, the cold line (played first).

## Before the first run
1. `start_assessor_run` is among the tools of the Knowledge Studio connector. It is not: the connection is older than the tool. Say once what the user has to do (update the plugin, quit the program completely, open it again in this folder).
2. **`check_only`: `true` with all cases.** Studio reads the texts and makes no call. Read the result with `get_assessor_run`; `needs_answer` names what the caller cannot know: write it into "Before you call" or the dialog of the case, in the Flight Book too.
3. **One call first**, with the smoke test: it proves the connector, the test data and the sound.

**It cannot run** (the answer `not_available_yet`: Newo has not opened the caller for this organization; the tool is still missing; the user does not want it): say so in one line, write `No test caller: <reason>` into the Implementation Log and record `tools/build.py no-test-caller --why "<reason>"`. The text run then opens the user's own calls (`run.md`, §8.3), and the links `CLICK HERE TO CALL` make them easy. Do not offer it again in every message.

## A run
`start_assessor_run`, once for 1 to 30 cases:

| Field | What to give |
|---|---|
| `target_organization_id` | the Studio organization of the tested agent; `environment` `staging` for its Staging agent, else Production |
| `transport` | `webrtc` |
| `calls_at_once` | `5`, see above |
| `confirm_target` | the IDN of the tested agent, read from the account and never from memory. The first start without it calls nobody: it answers with the name of the agent and the number of calls. The creation "yes" that named the tests, or the "yes" to this run, covers it (`run.md`, "Before the run"); Production and Staging are two confirmations. The answer has `warnings` about the health check: `../../nfb-health-check/SKILL.md`, "A warning about the health check" |
| `cases` | all cases **without `(T)`** in the ID: those are chats, `tools/chat_run.py` plays them. Studio refuses a run that holds one |
| `cases[].case_id` | only letters, digits, `_`, `.`, `-`: `SDU-12(p)` becomes `SDU-12-p` |
| `cases[].case_text` | the cell "Before you call" and below it the dialog, as they stand in the Flight Book, without the line `CLICK HERE TO CALL` and without a line of `First` that is your work (a reset, a warm line) |
| `cases[].test_user` | the facts of the test user: name, phone, e-mail, date of birth, card. They win when the text says something else |
| `cases[].language` | as a code: `en-US`, `es-MX` |
| `cases[].needs_keypad` | `true` when the caller has to press keys: the case is then reported as `not_run` |
| `cases[].direction` | `outbound` for an `(out)` case, below |

- **Every value stands literally in the case,** digit by digit, also the wrong or incomplete one of a case about a mistake. A caller who gets "a card number" makes one up, and the run cannot be repeated.
- **The case never says that the call is a test,** automated or from Newo: an agent that guards against bots ends such a call, and the case tests nothing (RETEST).
- **A second call** of the same caller is a line of its own in square brackets: `[call 1 ends; call 2 starts 3 minutes later from the same number]` for a call that ends normally, `[The line drops. The caller calls back 90 s later.]` for one that breaks off. At most three calls, 5 seconds to 15 minutes apart. The agent meets the caller anew only after two minutes or more.
- **A call is cut at six minutes.** A longer dialog is a call of a person.
- **The same case again within a day** is cheaper: Studio uses the caller's recordings that it has checked once more. Changed words are recorded anew.
- **Units:** count the calls of the tested agent as in `free-units.md`. The answer names `max_cost_usd`: this run costs money in Knowledge Studio, so ask first, with that amount.

**Follow it** with `get_assessor_run` (`organization_id` of the tested agent, `run_id`): the state of each case, the session of the tested agent, what the caller did, and a link to Studio's recording that is valid for five minutes. Keep the `run_id` in `build-notes.md`. **Studio deletes everything after two days:** the link in the result cell is the one of the agent's own session (§5.2), never Studio's. A case that is still `preparing` waits for a free place, for its number, or for its second try (a case with its own `caller_phone` waits two minutes before it): leave it, do not start it a second time. `assessor_busy` at a start: the same cases were sent twice within a minute, and the answer names the first run; follow that one.

`model_requests` in a case counts what the **test caller** asked of its own model. It says nothing about the agent.

**Each call gets its grade as soon as it ends,** while the others go on (§8.2, step 4):
- `replayed: true`: the caller spoiled the first call, and Studio played the case once more by itself. Grade the second call: the status, the session and the recording are those of the second one, the first is in `first_try`. What the first call saved at the agent (a booking, a contact) is still there: look whether it changed the second one. Both calls use units of the agent and count in the daily limit.
- `invalid`: the caller or the line failed, not the agent. Not graded: `RETEST`. Studio has already repeated it once, or `not_replayed` says why not. **Look at the case first** (the dialog, the test data, a line that nobody could say), correct it, then play it again.
- `not_run`: nobody played it (the keypad, below).
- Lines that were not said are named in the result: do not grade what they test. Look first whether the agent never asked for them, which can be its own defect.

**A fix is ready:** `stop_assessor_run` with `after_current`: `true`. No new call starts, the open ones are finished. Read the run until its state is `stopped`, install, then start a new run: the failed cases first, then those not played yet. Without `after_current` the open calls are cut in the middle and count for nothing.

## A call that the agent makes: `(out)`
Set `direction`: `outbound`. Nobody dials: the agent plays the call as its own, and the caller picks up as the customer. `U: Hello?` as the first line is said at once; `U: [picks up and says nothing]` waits for the agent.
- Before the run fill `project_attributes_setting_test_outbound_content` (whom it calls and why) and `project_attributes_setting_test_outbound_greeting`, and empty the first one after it ("to restore" in the log): while it is filled, **every** call to this agent plays the outbound call. So only on a test agent, and never while the user calls.
- It holds one order. Cases with different orders are separate runs.
- Dialling, a busy line and voicemail are not tested this way.

## What it cannot play
| The case needs | What you do |
|---|---|
| **keys on the phone** (a menu, an extension, a card number or a code typed in) | `needs_keypad`, and two lines in its cell: `NOT RUN`, below it `The test caller cannot press keys on the phone's tone keypad.` It counts in no rate. A live tester plays it (`run.md`, §8.4) |
| **a text that arrives** | the caller's number is fictional, so no text reaches it. Grade from the agent's log that it decided to send the right text to the right number; that it arrives shows a call of a person with a mobile phone |
| **another day or hour** ("closed now", a holiday, late in the evening) | the agent takes the real day and hour of its time zone. Play the case when that hour is there. Only when the tool offers `virtual_now` for a case, and the account is marked as a test stand (`../../nfb-sheet/references/call-link.md`), give it the time of the case. **Before you grade, look at the result: a case that asked for a time and comes back without `virtual_now` was played at the real time.** It is not graded: `RETEST: played at the real time` |
| **the phone line itself** (the number, the caller ID of a carrier, a transfer to a real person) | one call of a person before the hand-over |

**The agent asks for the keypad in the middle of an ordinary case.** The caller says the value aloud. The agent takes it only from the keypad: when the dialog shows the caller saying it, the agent left its dialog, a defect; when the dialog does not show this question, `RETEST: the agent takes <the value> only from the keypad` and a row in Defects. Ask the user which one is right. A caller who claims to have typed something proves nothing: RETEST.

## Check the caller, too
Listen to or read the caller's side regularly. A Fail or a Success B that the caller caused (an unnatural or wrong line, a cut-off, another language, one question behind) is RETEST, not a defect of the agent.

**A value that the agent reads back wrong:** Studio compares codes, dates, e-mails and spelled names itself, but the caller may still say yes to an e-mail with one wrong digit. So compare **two** things with the test data in every case about an e-mail or a spelled name: what the agent read back, and what the tool saved (a right read-back may be followed by a wrong value). The mistake is the agent's, even when the caller agreed.

**What the sheet shows.** Row 4 of the run column (Tester): `<name>'s Claude Code · Knowledge Studio test caller · WebRTC · 5 at once`. The cells as for every call (§5.2). The start of the run goes into the Implementation Log.

---
Where the § references lead (open one only when the step needs it):
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §8.2: `run.md`

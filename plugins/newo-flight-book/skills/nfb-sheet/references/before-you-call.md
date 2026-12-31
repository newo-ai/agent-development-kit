# The column "Before you call"

Column B of Test Cases, left of the dialog. **A live tester reads this cell, then the dialog, and can dial without asking anybody.** It answers these questions: from what do I call, how long do I wait, who am I and what do I know about myself, why do I call.

## The form

`Line`, `Wait`, `You are` and `Goal` stand in every case, `You know` and `First` when they are needed. One short line each, in English, always in this order:

```text
Line: mobile phone that can receive texts
Wait: 2 min after your last call
You are: Jordan Ellis (TU-02), a guest who has been here before
You know: your e-mail is jordan.ellis@example.com, your birthday is March 4, 1988
Goal: book a table for four on Saturday evening
First: the agent had a call in the last 2 hours; if not, make one short call and wait 3 min
```

| Line | What to write |
|---|---|
| **Line** | the least that the case needs, from the table below |
| **Wait** | the time after the tester's **last call to this agent from the same number**; or the exception ("no: call back within 1 min") |
| **You are** | name and ID of the test user (Test Users tab), and in a few words who they are to the business. No test user in the case: "a new customer, no name needed" |
| **You know** | every fact that the agent may ask this caller for: e-mail, state, date of birth, address, the last visit, a second phone number. Take them from the Test Users tab and go through the questions that the agent can ask in this scenario, not only those in the dialog: a live agent may ask in another order. Only invented data. Leave the line out when the agent asks for nothing but the name |
| **Goal** | what the caller wants from this call, one thing. Never what the agent should do: that stands in Expected behaviour, and a caller who knows it helps the agent to pass |
| **First** | only what must be true or at hand before dialling: a time window, an earlier case ("play SDU-04 first"; never for a caller who comes back: both calls stand in one case), the value to read out, "the agent must not know you: ask for a reset" |

## Line

| Write | When |
|---|---|
| `any phone or web call` | the case tests only the conversation. The blue link in the dialog cell (`call-link.md`) is such a web call |
| `any phone or the blue link` | the agent uses the caller's number: it confirms its last digits or finds the customer by it. The link calls with the number of the test user; any other web call has no number |
| `any phone, not a web call` | the same in a book without links, and every case in which somebody really calls back |
| `mobile phone that can receive texts` | the agent sends a text. In test mode texts are only simulated: add `(no text will come: test mode)` |
| `phone with a number in <country>` | the case depends on the country of the number: the language, the format, a number that only works there |
| `phone with a keypad` | the caller types digits. A web call and the automatic caller cannot |
| `website chat only` | `(T)` in the ID: nobody calls. No link `CLICK HERE TO CALL`; the link of the demo page when there is one |
| `web call` | the case tests exactly this channel |
| `the agent calls you: keep <which phone> free` | `(out)` in the ID |

## Wait

**The same number: wait. Another number: no wait.** The agent recognises the caller by the number. Until the last conversation is closed, a new call from this number goes on with it, and the case tests nothing (RETEST). Testers with different numbers can call at the same time and do not disturb each other.

The time comes from a setting of the agent: that many seconds plus 30, rounded up to whole minutes. Which setting:

1. **`project_attributes_setting_voice_session_close_after_call_s`**, when the agent has it (empty means 60). It closes a call that ended without a goodbye; after a goodbye the call closes sooner, but a tester cannot tell, so write the longer time.
2. Only when the agent does not have it (an older template): `project_attributes_setting_conversation_session_timeout_unfinished_voice`. On an agent that has the first one, this one says nothing about a normal call, whatever value stands in it.

| Setting | Write |
|---|---|
| 0 s | `1 min after your last call` |
| 60 or 90 s (the usual one) | `2 min after your last call` |
| 180 s | `4 min after your last call` |
| 300 s | `6 min after your last call` |

A text that the agent promised and has not sent yet keeps the conversation open until about 30 s after the text, five minutes at most. After such a case the tester waits for the text first: say so in the next case that is played from the same number.

The setting is changed for the time of a run (`../../nfb-test/references/run.md`, "Session timeouts"): write the time for the value that is on when people call, and correct the column when it changes.

- **The call-back case is the exception:** `no: call back within 1 min, from the same number`. The time is the one agreed with the business owner.
- **Waiting does not make the agent forget.** It may still know the name or the last request from this number. A case for a first-time caller says so under `First`, and you reset the caller before the tester dials.

## Warm line, cold line

For every case in which the agent **sends a text**. The first text after a long quiet time waits about three minutes, and the agent says so; later ones go at once, and the agent helps with the link (`../../nfb-sample-dialogs/references/situations.md`, part 1a). So the same call passes at noon and fails in the morning, unless the cell says which line it needs:

| The case needs | Write |
|---|---|
| **a warm line** (almost all) | `First: the agent had a call in the last 2 hours; if not, make one short call and wait 3 min` |
| **a cold line** (G-17) | `Wait: no call to this agent from anybody for 2 hours` and `First: ask the other testers; the first call of the day is the best moment` |

- **It is about the agent's number, not the caller's.** Another tester, the automatic caller or your own chat with the agent warms the line for everybody.
- In the cold case the caller asks for the link **within the first two minutes** of the call: the waiting time runs from the start of the call, and on a new agent it is over after two.
- In a run play the cold case **first**. Its own call warms the line for the others.
- Two hours, and two to three minutes, are the platform's usual times. This agent's own stand in `project_attributes_setting_cv2_sms_warm_ttl_s` and `project_attributes_setting_cv2_sms_warmup_s`, in seconds; empty means 7200 and 180.
- A case that sends no text needs no such line.

## Who fills it, who uses it

- You write it together with the case, and again when the dialog, the test user or the setting changes. `tools/book_check.py` names every case where one of the four lines that always stand is missing (it cannot know whether `You know` is needed: check that yourself), and every case with a text that does not say warm or cold.
- **The automatic test caller:** `You are` (without the ID of the test user), `You know` and `Goal` go into its `case_text`, above the dialog, and from `First` only a value that the caller says. **Every other condition in `First` is yours:** meet it before the run starts (the earlier case, the warm line, the reset), and never write it into the case text: a caller who reads "ask for a reset" says so to the agent. `Wait` is not for it: it has a new number in every case. What it cannot play: `../../nfb-test/references/test-caller.md`.
- **The rule for all cases** stands once in A4, so that the cells stay short: `Before you call: from the same number wait as long as column B says; another number needs no wait. If the agent goes on with your last call, hang up, wait and call again.` When the agent sends texts, also: `Warm line = the agent had a call in the last 2 hours: the text comes at once and the agent helps you with the link. Cold line = no call for 2 hours: the text comes in about three minutes, and the agent says so.`
- What the agent has to be set to for a case (a time window, a search that answers nothing) and how to undo it is your work, not the tester's: it stays at the start of Expected behaviour (`Condition: ...`).

## An older book

Insert the column with `insertDimension` (Test Cases, before the dialog), never by writing over a column: formulas and colour rules move along. Then:

1. Write the header `Before you call`, 180 px wide, in the look of its neighbours; freeze the first five columns; write A4 (A4:D4 merged, wrapped, row 44 px high, 88 px with the sentences on warm and cold, so that the whole rule is readable).
2. Fill the cell for every case.
3. Links that name a run column (`range=F1:F40` in the Executive Summary, the plan or a report) now point one column too far left: move them.
4. Tell everybody who writes into this tab: Run 1 is now column G.

Never while a run is writing its results into the tab.

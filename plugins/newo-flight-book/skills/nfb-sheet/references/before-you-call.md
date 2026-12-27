# The column "Before you call"

Column B of Test Cases, left of the dialog. **A live tester reads this cell, then the dialog, and can dial without asking anybody.** It answers four questions: from what do I call, how long do I wait, who am I, why do I call.

## The form

Four lines in every case, a fifth only when it is needed. One short line each, in English, always in this order:

```text
Line: mobile phone that can receive texts
Wait: 2 min after your last call
You are: Jordan Ellis (TU-02), a guest who has been here before
Goal: book a table for four on Saturday evening
First: call during opening hours, 5 PM to 10 PM in Denver
```

| Line | What to write |
|---|---|
| **Line** | the least that the case needs, from the table below |
| **Wait** | the time after the tester's **last call to this agent from the same number**; or the exception ("no: call back within 1 min") |
| **You are** | name and ID of the test user (Test Users tab), and in a few words who they are to the business. No test user in the case: "a new customer, no name needed" |
| **Goal** | what the caller wants from this call, one thing. Never what the agent should do: that stands in Expected behaviour, and a caller who knows it helps the agent to pass |
| **First** | only what must be true or at hand before dialling: a time window, an earlier case ("play SDU-04 first"), the value to read out, "the agent must not know you: ask for a reset" |

## Line

| Write | When |
|---|---|
| `any phone or web call` | the case tests only the conversation |
| `any phone, not a web call` | the agent uses the caller's number: it confirms its last digits, calls back, finds the customer by it. A web call has no phone number |
| `mobile phone that can receive texts` | the agent sends a text. In test mode texts are only simulated: add `(no text will come: test mode)` |
| `phone with a number in <country>` | the case depends on the country of the number: the language, the format, a number that only works there |
| `phone with a keypad` | the caller types digits. A web call and the automatic caller cannot |
| `web call`, `text chat` | the case tests exactly this channel |
| `the agent calls you: keep <which phone> free` | `(out)` in the ID |

## Wait

**The same number: wait. Another number: no wait.** The agent recognises the caller by the number. Until the last conversation is closed, a new call from this number goes on with it, and the case tests nothing (RETEST). Testers with different numbers can call at the same time and do not disturb each other.

The time comes from the agent's setting `project_attributes_setting_conversation_session_timeout_unfinished_voice`: that many seconds plus 30, rounded up to whole minutes.

| Setting | Write |
|---|---|
| 60 or 90 s (the usual one) | `2 min after your last call` |
| 180 s | `4 min after your last call` |
| 300 s (older agents) | `6 min after your last call` |

The setting is changed for the time of a run (`../../nfb-test/references/run.md`, "Session timeouts"): write the time for the value that is on when people call, and correct the column when it changes.

- **The call-back case is the exception:** `no: call back within 1 min, from the same number`. The time is the one agreed with the business owner.
- **Waiting does not make the agent forget.** It may still know the name or the last request from this number. A case for a first-time caller says so under `First`, and you reset the caller before the tester dials.

## Who fills it, who uses it

- You write it together with the case, and again when the dialog, the test user or the setting changes. `tools/book_check.py` names every case where one of the four lines is missing.
- **The automatic test caller:** `You are`, `Goal` and `First` go into its `brief`, with the dialog. `Line` decides `transport`: `phone` when the case needs a real number or a text, else `webrtc`. It keeps the pause itself.
- **The rule for all cases** stands once in A4, so that the cells stay short: `Before you call: from the same number wait as long as column B says; another number needs no wait. If the agent goes on with your last call, hang up, wait and call again.`
- What the agent has to be set to for a case (a time window, a search that answers nothing) and how to undo it is your work, not the tester's: it stays at the start of Expected behaviour (`Condition: ...`).

## An older book

Insert the column with `insertDimension` (Test Cases, before the dialog), never by writing over a column: formulas and colour rules move along. Then:

1. Write the header `Before you call`, 180 px wide, in the look of its neighbours; freeze the first five columns; write A4 (A4:D4 merged, wrapped, row 44 px high, so that the whole rule is readable).
2. Fill the cell for every case.
3. Links that name a run column (`range=F1:F40` in the Executive Summary, the plan or a report) now point one column too far left: move them.
4. Tell everybody who writes into this tab: Run 1 is now column G.

Never while a run is writing its results into the tab.

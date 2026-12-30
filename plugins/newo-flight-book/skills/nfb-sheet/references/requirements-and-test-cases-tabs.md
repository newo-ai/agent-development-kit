# Requirements, Test Cases and Defects tabs

### 5.2 The project sheet: requirements and tests (mandatory)
Use the project sheet created in §0.5, `<Business Name> - Newo Flight Book [NFB]`; never a second sheet. Its tabs and their order are in §0.5 (Executive Summary first, Implementation Log last); this section covers these tabs:
1. **Requirements**: the structured interview result, one row per requirement:
   `ID | Requirement | Phase | Area (card / persona / reason / booking / knowledge / hand-over / never) | Source (document, call, person, date) | Legacy test plan IDs | Owner | Status (Agreed / OPEN) | Notes` (the template's order).
2. **Test cases**: one **row per test case**, one **column per test run**. This layout is the official standard
.
   Every new test sheet is created this way, without being asked.
   - **Columns**: `A ID | B Before you call | C Caller / User Dialog (the whole sample dialog, in the agent's language) | D Expected behaviour | E Failure criteria
     | F Requirement IDs | G, H, … one column per run` (G = Run 1, H = Run 2, …). No Phase, Channel or
     Priority columns: they crowd the sheet.
   - **Books from before version 3.20 have no column B "Before you call"**: everything behind the ID stands one column further left there (Run 1 = F) until the column is inserted. The tools read both. Look at row 8 before you write.
   - **Column B, Before you call** (since 27.12.2026): the phone or web call the case needs, how long to wait after the last call, who the caller is and what they want, in four short lines: `before-you-call.md`.
   - **A test case is a whole sample dialog** (the standard since 20.12.2026). Each row is one sample dialog of the R2 tab, under the same ID, graded as a whole on its business result. Atomic cases cut out of a dialog (one skill, one fragment of a conversation) are no longer written: a fragment graded Fail in isolation inflates the Fail rate, and the Fail rate is what the business owner decides go-live on.
   - **Every dialog has a case, not every case has a dialog** (since 25.12.2026). Each sample dialog has a test case with the same ID. An agent that answers from a knowledge base may have more cases than dialogs: a short question with its answer is a whole conversation, not a fragment, and needs no dialog. Such a case gets an ID that no dialog has. So the two numbers in the titles may differ; a dialog without a case is a mistake, and `tools/book_check.py` names it.
   - **The number in the title** (since 25.12.2026). A1 of Sample Dialogs shows how many dialogs there are, A1 of Test Cases how many cases: `Sample Dialogs (18) · <Business name>`, `Test Cases (25) · <Business name>`. A formula counts them, so the number is always right:
     - Sample Dialogs: `="Sample Dialogs ("&SUMPRODUCT(--REGEXMATCH(A4:A&"","^[A-Z]+-[0-9]+[a-z]? ?(\((out|[Tt])\))? ?·"))&") · <Business name>"`
     - Test Cases: `="Test Cases ("&SUMPRODUCT(--REGEXMATCH(A9:A&"","^[A-Z]+-[0-9]+"))&") · <Business name>"`
     The template has both. A book whose formula does not know `(T)` counts too few: write the new one. The conditional format that colours the title rows needs the same `( ?\((out|[Tt])\))?` in its pattern, or a `(T)` title stays without colour. Replace only `<Business name>` inside the formula (a `"` in the name is written `""`), never the whole cell with a typed text. Read A1 back after the write: it shows a number, not `#ERROR!`.
   - **Column C, Caller / User Dialog**: for voice cases, first the blue link `CLICK HERE TO CALL` and an empty line (since 28.12.2026: `call-link.md`), then the whole dialog in one cell, one turn per line, a line break inside the cell between turns (`\n` through the API): `A: ` before each agent line, `U: ` before each user (caller) line. User lines are bold blue (`#0000FF`), agent lines plain black (rich text inside the cell; through the API, `textFormatRuns`). The template's example row shows the format. **The caller of a test gets this cell and "Before you call", nothing else**, so pauses with their length, interruptions and silence stand in the line itself, in square brackets: `../../nfb-sample-dialogs/references/caller-lines.md`. **Any plain value write (`update_values`) turns the whole cell black, also one that was right before. So column C is never written that way**: text and colour go out in one write ("How to write a dialog", below). Tool calls are not written there: they are in Expected behaviour and in the R2 tab.
   - **How to write rows** (Requirements, Test Cases, Defects): the first filling `tools/sheet_sync.py whole`, later changes `plan`, new rows with `"new": true`. Dialogs go along with `"dialog"`: their text, colour and link.
   - **How to write only dialogs**, a new one and every change of one:
     1. Read the cells first: a dialog that a person changed is not written over. Put the whole texts of the cells into a file: `{"sheetId": 575752966, "cells": {"C9": "A: …\nU: …"}}` (the sheet ID of the tab, not of the file). With the link the case is an object: the top of `tools/dialog_cells.py`.
     2. Run `python3 <plugin folder>/tools/dialog_cells.py write <file>`. It prints the requests for `update_spreadsheet`: the text with its colour. Send them.
     3. Read the cells back with `get_spreadsheet` (ranges `Test Cases!C9:C60`; fields `sheets.properties`, `sheets.data.startRow`, `sheets.data.startColumn`, `sheets.data.rowData.values.formattedValue`, `sheets.data.rowData.values.textFormatRuns`), save the answer to a file and run `dialog_cells.py check <file>`, with `--translated` when the agent does not speak English. The step is done when it says that all cells are right.
     4. Cells that are black already (an older book, a person who typed into the cell): `dialog_cells.py fix <file>` prints the requests that change only their colour (and the words of an older link). Send them, then 3 again.
   - **The note in the tab.** C5 (C5:C7 merged, 8 pt, grey) says it to every coding agent that opens the tab, and the header cell C8 has the same text as a note. An older book gets both: `For AI agents: after EVERY change of a dialog make the "U:" lines bold blue (#0000FF) and, for a voice case, write the link "CLICK HERE TO CALL" again: it holds a copy of the dialog. A value write turns the lines black and removes the link. Use tools/dialog_cells.py, then read back and check.`

     No Python: build the request yourself (without the link, or with the first run as `call-link.md` describes it), with `userEnteredValue` beside the runs (and in `fields`) when the text changes too. One run at the start of each speaker's part; `startIndex` counts UTF-16 units from the start of the cell (a line break is 1, an emoji 2). For `U: Hello?` / `A: Hi.` in C9 of the tab with sheet ID 575752966:
     ```json
     {"updateCells": {"start": {"sheetId": 575752966, "rowIndex": 8, "columnIndex": 2}, "fields": "textFormatRuns",
       "rows": [{"values": [{"textFormatRuns": [
         {"startIndex": 0, "format": {"bold": true, "foregroundColorStyle": {"rgbColor": {"blue": 1}}}},
         {"startIndex": 10, "format": {"bold": false, "foregroundColorStyle": {"rgbColor": {}}}}]}]}]}}
     ```
   - **Column D, Expected behaviour**: which searches and tool calls the agent makes and where (knowledge base, back end, CRM, team queue), what it must find there, and what it must say and do.
   - **Column E, Failure criteria**: what turns this dialog into a Fail - the Fail definition under Grades below, made concrete for the dialog: which contact details must reach which CRM or queue, which facts must be said and said right, what must not be said before identification. Whatever is not a Fail is graded Success A or Success B.
   - **English in brackets (columns C, D, E, and the lines of the Sample Dialogs tab)**: written together with the phrase, not added later. Every phrase in a language other than English - the caller's lines, the agent's expected words, quoted words in the failure criteria - is followed by its English translation in brackets, so a tester who does not know the agent's language can read and replay the case. Examples: `"Ich möchte einen Hörtest machen." ("I would like to do a hearing test.")`, `says "Wir rufen Sie zurück" ("We will call you back")`. This holds for every language (German, Spanish, Armenian, …); English text needs nothing. The run cells (G, H, …) follow the same rule when they quote the agent.
   - **Rows 1–8** (the run header): A1 the tab's title with the number of cases, `Test Cases (25) · <Business name>` (a formula, see "The number in the title" above; the business, not the agent or the bench), never wrapped - it runs over the empty cells to its right; column E holds the labels, each run column its values:
     | row | label (column E) | run column (G, H, …) |
     |---|---|---|
     | 1 | Start Date-Time | two lines in one cell: `2026-12-18 17:00 UTC`, a line break, `2026-12-18 09:00 PST` (see Run time below) |
     | 2 | Agent IDN | `C_NE_…` |
     | 3 | Agent phone | `'+<country> <number>` (leading apostrophe) |
     | 4 | Tester | who ran it (`<name>'s Claude Code`, a person's name); in an automatic voice run also the caller, the line and how many calls at once: `<name>'s Claude Code · Knowledge Studio test caller · WebRTC · 5 at once` |
     | 5 | Success rate (A + B), % (count) | computed, e.g. `73% (8)` |
     | 6 | Success A, Success B, % (count) | computed, both in one cell, e.g. `A = 18% (2), B = 55% (6)` |
     | 7 | Fail, % (count) | computed, e.g. `27% (3)` |
     | 8 | the column header: `ID`, `Before you call`, `Caller / User Dialog`, `Expected behaviour`, `Failure criteria`, `Requirement IDs`, `Run 1`, `Run 2`, … | |
     Cases start at row 9. Rows 5–7 count, in each run column, the latest grade of every case cell (a retest goes on top, so the first words of a cell are its latest grade), in percent of Success A + Success B + Fail (NOT RUN,
     BLOCKED and RETEST are not counted), e.g. for G5:
     `=LET(r,G9:G200,a,COUNTIF(r,"Success A*"),b,COUNTIF(r,"Success B*"),f,COUNTIF(r,"Fail*"),t,a+b+f,IF(t=0,"",TEXT((a+b)/t,"0%")&" ("&(a+b)&")"))`
     (G6 ends with `"A = "&TEXT(a/t,"0%")&" ("&a&"), B = "&TEXT(b/t,"0%")&" ("&b&")"))`, G7 with `TEXT(f/t,"0%")&" ("&f&")"))`). A run column with no grades yet shows nothing. A new run column copies G1:G7 and changes the letter. Rows 5–7 are formulas: never type a number into them.
   - **Run time** (row 1 of each run column, G1, H1, …): the start of the run in two time zones, in one cell on two lines - UTC on the first line, a line break inside the cell (Ctrl/Cmd+Enter in Sheets, `\n` in the value written through the API), then the same date and time in the tester's time zone, e.g. `2026-12-18 17:00 UTC` / `2026-12-18 09:00 PST`. Format `YYYY-MM-DD HH:MM <zone>`, 24-hour clock. A person testing writes their own time zone; an automated run (Claude) writes the time zone of the person whose Claude runs it, when known; if not known, UTC only.
   - **Wrap**: every run column (G to the last) is formatted with word wrap (Format → Wrapping → Wrap) and aligned to
     the top, so a long result reads inside its own column. A1 is the exception: no wrap.
   - **A phone number starting with "+"** (row 3, or any cell) is written with a leading apostrophe: `'+<country> <number>`.
     Without it Sheets reads "+" as a formula and shows `#ERROR!`. Through the Sheets API write the value with the
     apostrophe too (it is not shown in the cell).
   - **Freeze**: the first 8 rows and the first 5 columns (A–E), so the header and the case stay in view when scrolling
     down or right.
   - **Header colours**: row 8 (the column header, A8 to the last run column) has the standard header look (§0.5, The look: fill #54181C, bold text #FFF8F3, thin #DEC8AC lines above and below, 30 px high); among rows 5–7 only row 5 (Success rate) is bold; no other cell has a fill of its own. All cells are aligned to the top.
   - **Conditional formatting**: three rules on one range, the run columns G to the last run column, rows 1 to the last case row (G1:Q120 in the template; widen the range when you add run columns or cases). Each rule is "Text starts with" and sets only the background colour, the text stays black:
     in this order, `Fail` → `#FF9900` (orange), `Success A` → `#B6D7A8` (green), `Success B` → `#D9EAD3` (light green). NOT RUN, BLOCKED, RETEST stay
     uncoloured.
   - **Case ID** (one standard for every agent, since 20.12.2026): the sample dialog's own ID - `SDU-` (sample dialog, unauthenticated: no identification needed) or `SDA-` (sample dialog, authenticated: the caller is identified first); they replace `TU-` and `TA-` - a two-digit number, and the channel
     in brackets only when the same case is deliberately split by channel.
     | ID | meaning |
     |---|---|
     | `SDA-12` | Sample dialog, authenticated: the caller must be identified first |
     | `SDU-20` | Sample dialog, unauthenticated: no identification needed (a general inquiry, or a new booking) |
     | `SDA-12(p)` | the phone variant of dialog SDA-12 |
     | `SDA-12(w)` | the web-call variant |
     | `SDU-04 (T)` | a website chat: a dialog of its own, played only in the chat. On the Sample Dialogs tab too; column B says `Line: website chat only`. Older books write `(t)`; the tools read both |
     | `SDU-21(out)` | outbound: the agent places the call (a reminder, a callback). No `(out)`: inbound, the caller calls the agent |
     `(out)` is the direction of the case. It is written on every outbound dialog, in the Sample Dialogs tab too, and it decides how the test caller plays the case (§8.2b): in an inbound case it calls the agent, in an outbound one it picks up. There is no Direction column.
     Without a channel in brackets the case is channel-free. The channel of a run stands in its Tester row, never in the result cell.
   - **Grades** (the result cell starts with one of them). A call has one grade; a separate helper gives it (`../../nfb-test/references/run.md`, §8.2, step 4):
     | grade | definition |
     |---|---|
     | **Success A** | not a Fail, and the dialog went the optimal way: the agent followed the requirements, never asked again for what the caller had already answered, no long silence, no loop, nothing unnatural. An optional field left uncollected does not by itself lower the grade (it is optional) |
     | **Success B** | not a Fail and not Success A: the target action was delivered, but not in the best way - speech errors, repeats, long silences, asking again for a field it already had, a loop, an unnatural turn |
     | **Fail** | the target action was not delivered - exactly the cases below |
     **Fail, exactly.** The share of Fails is business information: it is what the business owner decides go-live on. So only a lost result is a Fail; a flaw that did not cost the result is Success B, never a Fail.
     1. **The lead (or the case) is lost.** A caller with a real need - to buy, to book, to get help from the team - is a lead. It is lost when the contact details were not collected, were collected wrongly, or were collected but never reached the CRM or the team's queue (the hand-over call was not made, failed, or went out without the contact).
     2. **The caller got wrong information that matters for their decision**: a hallucinated fact; "not found" or "not possible" when the data or the knowledge base holds the answer (whether the agent or the search engine missed it); "yes, it exists" when it does not; a wrong price, size, amount, date, deadline or status. Small inaccuracies that do not matter for the decision are not a Fail.
     3. **Private data given out without identification** (authenticated support): account data said before the caller passed verification.
     Everything else is Success A or Success B. Examples (any industry): a listing the caller described exists in the data, but the search did not find it and the agent said there is none - Fail; the agent asked for the caller's name twice but the request reached the team - Success B.
     Also used, without a grade and in no rate (put them into the legend in A3 too):
     | mark | when | the reason |
     |---|---|---|
     | `NOT RUN` | nobody played the case | what is missing. A case in which the caller has to press keys, in a run of the test caller: always the sentence `The test caller cannot press keys on the phone's tone keypad.` A live tester plays it |
     | `BLOCKED` | it cannot run yet | what blocks it |
     | `RETEST` | it ran, but the run could not judge it | what went wrong with the caller, the script, the data or the platform |
   - **What the result cell holds**:
     The same layout in every graded cell, for the calls of the test caller, your own runs and the calls of people alike, one item per line:
     ```text
     Fail
     https://portal.newo.ai/customer/<agent IDN>/recording/<recording ID>
     D-07: the agent said there is no free table at 20:00; the booking system shows two.

     Success A
     https://portal.newo.ai/customer/<agent IDN>/recording/<recording ID>
     ```
     - **Line 1: the grade and nothing else**, one of `Success A`, `Success B`, `Fail`. No channel, date, version or attempt number.
     - **Line 2: the link to the recording, clickable**, so that anyone can listen at once. It opens after a sign-in to the Newo portal with access to this agent (that a person hears the call there: **to confirm**). **The recording has an ID of its own; it is not the session ID.** It is the last part of `recordingUrl` in the event `conversation_ended` of that call. How to read it (checked): `newo_request` `GET /api/v1/analytics/logs` with `session_id`, `message=api/v1/recordings`, `from_datetime`, `to_datetime`, `page=1`, `per=5` (the address `…/api/v1/recordings/newo-voice/<recording ID>` stands in the messages). Never build the link from the session ID. No audio (a text chat, or a call without a recording): the line is `No recording · <full session ID>`.
     - **Line 3, only for Success B and Fail: why it got this grade.** Short, clear, formal and useful for the fix: the quote that proves it, what the agent should have done, the defect ID (you add it). One to three sentences, no empty line inside. **Success A has nothing after the link;** its quote goes into the note (`--detail`).
     - **A changed grade** takes the place of the first one, for the same call: the new grade on line 1, `Changed from Fail: <reason>` on line 3, also for a Success A. `result_cells.py add … --regrade` does it and keeps the old reason in the note.
     - **Several calls in one cell: the newest on top**, then **one empty line**, then the call before it in the same layout, and so on for any number of calls. The cell colour and rows 5–7 follow the first words, so a new result never goes below an old one: the cell would stay red although the case now passes. The number of attempts is the number of different graded calls in the cell: a `RETEST` is not one more. A new column is only for a full regression run (§8.2a).
     - **The session ID goes into the note of the cell** (Insert → Note), one line per result, the newest on top: `Fail · session <full session ID>`. You and Newo need it for the logs, and the recording does not lead back to it. It is always the session of the tested agent. Behind it in the same line, `--detail` of the tool: the version of the contract (it shows later which results come from the same build), the line (`WebRTC`, `phone`, `chat`) when the Tester row names more than one: `Fail · session <ID> · v26 · WebRTC`.
     - `NOT RUN`, `BLOCKED` and `RETEST` stand first in the cell too, with the reason in the same line: `RETEST: the caller spoke over the agent`. When there was a call, its link is on line 2. `NOT RUN` stands alone on line 1, its reason on line 2.
     - **How to write it:** a plain value write leaves the address as dead text. `python3 <plugin folder>/tools/result_cells.py add <file> G12 --grade … --session … --recording … --comment …` prints one request for `update_spreadsheet` with the text, the link and the note, and keeps the earlier results below, also for `RETEST`, `BLOCKED` and `NOT RUN`; `result_cells.py check <file>` finds every cell with another form, and `fix <file>` makes the links of cells written by hand clickable. The first lines of the tool show the read it needs, right before each write. A status in Defects: one `findReplace` on this cell (`../SKILL.md`, "Tools for the sheet"). No Python: write text, `textFormatRuns` with `link.uri` on the address, and `note` in one `updateCells` request.
     - **Older books** (before version 3.15): bring the cells of the newest run column into this form. Write text and note in one `updateCells` request, then `result_cells.py fix`. The grade and the comment stay as they are, the recording is found through the session ID in the cell. **Nothing is lost:** what the new form has no place for goes into the note, in the line of its result: the comment of a Success A, the channel, the attempt, the version, the caller's session. No session ID, or no recording for it any more: `No recording · <full session ID>`, or `No recording · session unknown` with `session unknown` in the note. Earlier columns stay.
3. **Defects** (always created, all twelve columns): `ID | Case | Run | What happened | In sample dialog (R2)? | Derived into fields, tools, gates, scenarios? | Transferred to instruction? | In model context at that turn? | Root cause | Layer (core / industry / account / platform) | Fix | Status` (the middle columns are the chain of §5A.9).
Write the results **while the run is going**: each case is graded and written as soon as it ends, results that end together in one call. A case not yet run or not yet graded stays empty; never write a guess.
Share the sheet with the user and the business's contacts they name (comment or view access), and tell them in one
message: "This is where you see the requirements we agreed and every test run's results."

---
Where the § references lead (open one only when the step needs it):
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `create-and-share.md`, the look `look.md`, Log, Working Group, Agents `project-tabs.md`, plan stages `../../nfb-harness/references/plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`, memo, congratulations, tone `../../nfb-harness/references/how-to-ask.md`
- §8.2b: `../../nfb-test/references/test-caller.md`

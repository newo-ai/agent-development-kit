# Requirements, Test Cases and Defects tabs

### 5.2 The project sheet: requirements and tests (mandatory)
Use the project sheet created in §0.5, `<Business Name> - Newo Flight Book [NFB]`; never a second sheet. Its tabs and their order are in §0.5 (Executive Summary first, Implementation Log last); this section covers these tabs:
1. **Requirements**: the structured interview result, one row per requirement:
   `ID | Requirement | Phase | Area (card / persona / reason / booking / knowledge / hand-over / never) | Source (document, call, person, date) | Legacy test plan IDs | Owner | Status (Agreed / OPEN) | Notes` (the template's order).
2. **Test cases**: one **row per test case**, one **column per test run**. This layout is the official standard
.
   Every new test sheet is created this way, without being asked.
   - **Columns**: `A ID | B Caller / User Dialog (the whole sample dialog, in the agent's language) | C Expected behaviour | D Failure criteria
     | E Requirement IDs | F, G, … one column per run` (F = Run 1, G = Run 2, …). No Phase, Channel or
     Priority columns: they crowd the sheet.
   - **A test case is a whole sample dialog** (the standard since 20.12.2026). Each row is one sample dialog of the R2 tab, under the same ID, graded as a whole on its business result. Atomic cases cut out of a dialog (one skill, one fragment of a conversation) are no longer written: a fragment graded Fail in isolation inflates the Fail rate, and the Fail rate is what the business owner decides go-live on.
   - **Column B, Caller / User Dialog**: the whole dialog in one cell, one turn per line, a line break inside the cell between turns (`\n` through the API): `A: ` before each agent line, `U: ` before each user (caller) line. User lines are bold blue (`#0000FF`), agent lines plain black (rich text inside the cell; through the API, `textFormatRuns`). The template's example row shows the format. **A plain value write leaves the whole cell black, so the colour is always a second step, after every write to column B** ("How to colour", below). Tool calls are not written in B: they are in C and in the R2 tab.
   - **How to colour the user lines** (seen in two of three real sheets: not one user line was blue):
     1. Write the texts (`update_values` is fine).
     2. Read the cells back with `get_spreadsheet` (ranges `Test Cases!B9:B60`; fields `sheets.properties`, `sheets.data.startRow`, `sheets.data.startColumn`, `sheets.data.rowData.values.formattedValue`, `sheets.data.rowData.values.textFormatRuns`) and save the answer to a file.
     3. Run `python3 <plugin folder>/tools/dialog_cells.py fix <file>`. It prints the requests for `update_spreadsheet` for every wrong cell. They change the colour, never the text. Send them.
     4. Read again and run `dialog_cells.py check <file>`, with `--translated` when the agent does not speak English. The step is done when it says that all cells are right.

     No Python: build the request yourself. One run at the start of each speaker's part; `startIndex` counts UTF-16 units from the start of the cell (a line break is 1, an emoji 2). For `U: Hello?` / `A: Hi.` in B9 of the tab with sheet ID 575752966:
     ```json
     {"updateCells": {"start": {"sheetId": 575752966, "rowIndex": 8, "columnIndex": 1}, "fields": "textFormatRuns",
       "rows": [{"values": [{"textFormatRuns": [
         {"startIndex": 0, "format": {"bold": true, "foregroundColorStyle": {"rgbColor": {"blue": 1}}}},
         {"startIndex": 10, "format": {"bold": false, "foregroundColorStyle": {"rgbColor": {}}}}]}]}]}}
     ```
   - **Column C, Expected behaviour**: which searches and tool calls the agent makes and where (knowledge base, back end, CRM, team queue), what it must find there, and what it must say and do.
   - **Column D, Failure criteria**: what turns this dialog into a Fail - the Fail definition under Grades below, made concrete for the dialog: which contact details must reach which CRM or queue, which facts must be said and said right, what must not be said before identification. Whatever is not a Fail is graded Success A or Success B.
   - **English in brackets (columns B, C, D, and the lines of the Sample Dialogs tab)**: written together with the phrase, not added later. Every phrase in a language other than English - the caller's lines, the agent's expected words, quoted words in the failure criteria - is followed by its English translation in brackets, so a tester who does not know the agent's language can read and replay the case. Examples: `"Ich möchte einen Hörtest machen." ("I would like to do a hearing test.")`, `says "Wir rufen Sie zurück" ("We will call you back")`. This holds for every language (German, Spanish, Armenian, …); English text needs nothing. The run cells (F, G, …) follow the same rule when they quote the agent.
   - **Rows 1–8** (the run header): A1 the tab's title, `Test Cases · <Business name>`, as on every other tab (the business, not the agent or the bench), never wrapped - it runs over the empty cells to its right; column D holds the labels, each run column its values:
     | row | label (column D) | run column (F, G, …) |
     |---|---|---|
     | 1 | Start Date-Time | two lines in one cell: `2026-12-18 17:00 UTC`, a line break, `2026-12-18 09:00 PST` (see Run time below) |
     | 2 | Agent IDN | `C_NE_…` |
     | 3 | Agent phone | `'+<country> <number>` (leading apostrophe) |
     | 4 | Tester | who ran it (`<name>'s Claude Code`, a person's name); in an assessor run also the assessor's IDN and the line: `<name>'s Claude Code · AI assessor C_NE_… · WebRTC` |
     | 5 | Success rate (A + B), % (count) | computed, e.g. `73% (8)` |
     | 6 | Success A, Success B, % (count) | computed, both in one cell, e.g. `A = 18% (2), B = 55% (6)` |
     | 7 | Fail, % (count) | computed, e.g. `27% (3)` |
     | 8 | the column header: `ID`, `Caller / User Dialog`, `Expected behaviour`, `Failure criteria`, `Requirement IDs`, `Run 1`, `Run 2`, … | |
     Cases start at row 9. Rows 5–7 count, in each run column, the latest grade of every case cell (a retest goes on top and the older result under `---`, so the first words of a cell are its latest grade), in percent of Success A + Success B + Fail (NOT RUN,
     BLOCKED and RETEST are not counted), e.g. for F5:
     `=LET(r,F9:F200,a,COUNTIF(r,"Success A*"),b,COUNTIF(r,"Success B*"),f,COUNTIF(r,"Fail*"),t,a+b+f,IF(t=0,"",TEXT((a+b)/t,"0%")&" ("&(a+b)&")"))`
     (F6 ends with `"A = "&TEXT(a/t,"0%")&" ("&a&"), B = "&TEXT(b/t,"0%")&" ("&b&")"))`, F7 with `TEXT(f/t,"0%")&" ("&f&")"))`). A run column with no grades yet shows nothing. A new run column copies F1:F7 and changes the letter. Rows 5–7 are formulas: never type a number into them.
   - **Run time** (row 1 of each run column, F1, G1, …): the start of the run in two time zones, in one cell on two lines - UTC on the first line, a line break inside the cell (Ctrl/Cmd+Enter in Sheets, `\n` in the value written through the API), then the same date and time in the tester's time zone, e.g. `2026-12-18 17:00 UTC` / `2026-12-18 09:00 PST`. Format `YYYY-MM-DD HH:MM <zone>`, 24-hour clock. A person testing writes their own time zone; an automated run (Claude) writes the time zone of the person whose Claude runs it, when known; if not known, UTC only.
   - **Wrap**: every run column (F to the last) is formatted with word wrap (Format → Wrapping → Wrap) and aligned to
     the top, so a long result reads inside its own column. A1 is the exception: no wrap.
   - **A phone number starting with "+"** (row 3, or any cell) is written with a leading apostrophe: `'+<country> <number>`.
     Without it Sheets reads "+" as a formula and shows `#ERROR!`. Through the Sheets API write the value with the
     apostrophe too (it is not shown in the cell).
   - **Freeze**: the first 8 rows and the first 4 columns (A–D), so the header and the case stay in view when scrolling
     down or right.
   - **Header colours**: row 8 (the column header, A8 to the last run column) has the standard header look (§0.5, The look: fill #54181C, bold text #FFF8F3, thin #DEC8AC lines above and below, 30 px high); among rows 5–7 only row 5 (Success rate) is bold; no other cell has a fill of its own. All cells are aligned to the top.
   - **Conditional formatting**: three rules on one range, the run columns F to the last run column, rows 1 to the last case row (F1:Q60 in the reference; widen the range when you add run columns or cases). Each rule is "Text starts with" and sets only the background colour, the text stays black:
     in this order, `Fail` → `#FF9900` (orange), `Success A` → `#B6D7A8` (green), `Success B` → `#D9EAD3` (light green). NOT RUN, BLOCKED, RETEST stay
     uncoloured.
   - **Case ID** (one standard for every agent, since 20.12.2026): the sample dialog's own ID - `SDU-` (sample dialog, unauthenticated: no identification needed) or `SDA-` (sample dialog, authenticated: the caller is identified first); they replace `TU-` and `TA-` - a two-digit number, and the channel
     in brackets only when the same case is deliberately split by channel.
     | ID | meaning |
     |---|---|
     | `SDA-12` | Sample dialog, authenticated (account-specific inquiry): the caller must be identified first |
     | `SDU-20` | Sample dialog, unauthenticated (knowledge-based inquiry): no identification needed |
     | `SDA-12(p)` | the phone variant of dialog SDA-12 |
     | `SDA-12(w)` | the web-call variant |
     | `SDA-12(t)` | the text-chat variant |
     | `SDU-21(out)` | outbound: the agent places the call (a reminder, a callback). No `(out)`: inbound, the caller calls the agent |
     `(out)` is the direction of the case. It is written on every outbound dialog, in the Sample Dialogs tab too, and it decides the line of an assessor run (§8.2b): an inbound case goes over WebRTC, or by phone when it checks an SMS, the caller ID or the number itself; an outbound one goes over the ordinary phone (not available yet). There is no Direction column.
     Without a channel in brackets the case is channel-free. When a run executes a case on another channel than written, the
     result cell carries the channel: `Success A (t)`.
   - **Grades** (the result cell starts with one of them):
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
     Also used, without a grade: `NOT RUN` (why), `BLOCKED` (what blocks it), `RETEST` (the run could not judge it).
   - **What the result cell holds**:
     - **every** graded cell, Success A included, carries the **session ID** of the call or chat, so anyone can open
       it: `Success A (t) · 2b0c…` (the full session ID). A case called by the AI assessor always names its line, `(w)` or `(p)`, and carries both sessions, the tested agent's first: `Success A (w) · 2b0c… · assessor 91fe…`. From the second attempt on, the line also says which attempt it is and on which version of the contract: `Success A (w) · attempt 3 · v26 · 2b0c…`. No extra column for the number of calls;
     - **Success B and Fail** also carry the comment: what went wrong, the defect ID;
     - **Success A** carries nothing else by default, so the reader's attention goes to the cases that need it. A
       comment on Success A only in the rare case when there really is something to say.
     - **A retest in the same cell: the newest result on top**. Every retest after a fix goes into the same cell (§8.2a); the next
       column is only for a full regression run. Then the cell starts with the NEWEST grade, because the cell colour
       follows its first words: the grade on the first line, its comment (none for Success A) and its full session ID;
       then a line `---`, and below it the earlier result(s), newest first, each with its grade, comment and session ID.
       Never add a new result under an old Fail: the cell stays red although the case now passes.
3. **Defects** (always created, all twelve columns): `ID | Case | Run | What happened | In sample dialog (R2)? | Derived into fields, tools, gates, scenarios? | Transferred to instruction? | In model context at that turn? | Root cause | Layer (core / industry / account / platform) | Fix | Status` (the middle columns are the chain of §5A.9).
Write the results **while the run is going**: grade and write each case as soon as it ends. A case not yet run or not yet graded stays empty; never write a guess.
Share the sheet with the user and the business's contacts they name (comment or view access), and tell them in one
message: "This is where you see the requirements we agreed and every test run's results."

---
Where the § references lead (open one only when the step needs it):
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `create-and-share.md`, the look `look.md`, Log, Working Group, Agents `project-tabs.md`, plan stages `../../nfb-harness/references/plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`, memo, congratulations, tone `../../nfb-harness/references/how-to-ask.md`
- §8.2b: `../../nfb-test/references/ai-assessor.md`

# Bring a Flight Book up to date: look AND content

A new harness version changes what a Flight Book must show. An update is finished when **every one of the twelve tabs** has the current form, the current look **and real, current content**. A tab with only a title and a header row is not up to date. A new version number on an old book is worse than an old number: nobody looks again.

## When

- **Once in every session** that opens a Flight Book, whatever number its `Harness version` cell shows: the number may have been written too early.
- **After every install of the contract:** the Contract Design tab, before the turn ends (several installs in one turn: once, after the last). In Claude Code the plugin asks for it, and holds the next install once when it is still missing.
- After every test run: the last run in the Executive Summary (rates, date, the run's name in column C).
- **Before every test run:** `python3 tools/book_state.py <IDN>` names what is open. The tools write its proofs themselves; a sentence in the log opens nothing.
- In every health check, look and content of all tabs (`../../nfb-health-check/SKILL.md`, part 3).
- Before the hand-over and the launch.

It writes only to the Flight Book, never to the agent, so it needs no "yes". Tell the user in one line that you are doing it. If the user waits for something urgent, do that first and the update in the same session.

## Steps

1. **Check.** `python3 <plugin folder>/tools/book_check.py` (the plugin folder is the one that holds `skills/` and `tools/`: `../../tools/` from the folder of any skill): its first lines show the two reads it needs. It prints OK, NOT YET (the project has not reached that step) or FIX with the reasons, for each tab. `--report` with the install report is needed once the agent exists: only so it finds a Contract Design that is older than the installed contract, and without it that tab stays at FIX. It reads only the text of the result cells: their links and notes are checked with `tools/result_cells.py check`, once a run has started. Your client does not save long answers to files, or cannot run Python: read A1:J15 of each tab and go through the table below by eye.
2. **Form and look.** Add missing tabs, columns and rows from the template, in the standard order; give a tab its current name; repair the title, header row, fonts and colours (`look.md`).
3. **Content.** Fill every tab that the project has reached from the source in the table: an empty or generated tab whole, in a filled one only the cells that change, in one batch (`tools/sheet_sync.py`). Example rows and `<...>` texts are replaced or removed.
4. **Check again** until nothing is left to FIX.
5. **Then, and only then, write the `Harness version`.** The tool names the version row until you do. Run it a last time.
6. **Log it:** from which version to which, which tabs were filled, from what source. Tell the user in one or two lines, with links to the tabs that changed.

**Something cannot be filled now** (no access to the agent, an answer only the user has): fill the rest, leave the old version number, and name the open tab, the reason and what you need in the plan row of its step. **Another session has the access or the knowledge: leave it a task in the log** (`tasks.md`). Try again in the next session. Never write "updated to version X" for a book with an open tab.

## Where the content comes from

| Tab | Must show | Source |
|---|---|---|
| Executive Summary | every row a value or `N/A`, the current step and rates; the five `Assessor …` rows of an older book are deleted | the plan, the last run, the platform; `summary-and-contract-tabs.md` |
| Implementation Plan | every step with its true status, percent and date, in the current list of steps; an older book gets row 5.1a (below) | the log and the other tabs; `../../nfb-harness/references/plan-stages.md` |
| Working Group | the people of this project | the log, the user; `project-tabs.md` |
| Requirements | every requirement in force, with phase, source and status | the interview, `build-notes.md`, the user's later decisions in the log |
| Sample Dialogs | every main dialog as agreed **now**, with tools, fields and gates; the number of dialogs in the title | the agreed dialogs and the changes since |
| Test Cases | one row per dialog, and any short questions that have no dialog; the number of cases in the title, "Before you call" filled for each (an older book gets the column first: `before-you-call.md`), the voice cases' link `CLICK HERE TO CALL` above every dialog (all at once with `tools/sheet_sync.py links`: `call-link.md`), the user lines bold blue, every run in its column, each result with the link to its recording | the dialogs, the runs; `requirements-and-test-cases-tabs.md` |
| Test Users | every user an SDA dialog names | `../../nfb-data/references/test-users-and-mock.md` |
| Agents | every agent, with IDN, phone, version, and its role in the official words PROD, RC, STAGE, in the column and in the name (`../../nfb-harness/references/roles.md`; "Tested agent" of an older book is STAGE); an assessor row of an older book gets the status Retired | the platform |
| Defects | every defect found, with its chain, cause and layer | the runs and the log |
| **Contract Design** | sections 0 to 8, one row per item, the full text of each scenario | **the contract installed on the agent**, with `tools/contract_tab.py`, also when only the template's contract is installed; `summary-and-contract-tabs.md` |
| Scenario Blocks | the texts the model really received | a real call or chat, after the first session; `../../nfb-design/references/scenario-blocks.md` |
| Implementation Log | the user's messages and your answers up to now, in English and in the detail of `project-tabs.md`, looking like body text; a `Summary` row when there are more than 40 rows. Older rows stay as they are, in any language | the chat; `project-tabs.md` |

**Row 5.1a in an older book** (since version 3.20): `insertDimension` one row directly below 5.1, `inheritFromBefore`, so that the look and the ranges of the stage formulas go with it. Write Step (as text), Name, Status, Progress, Time and the two texts from `plan-stages.md`, copy the bar formula of column E from the row above, and fill `Materials and links` as in `../../nfb-build/references/payment-methods.md`. In the formula of `Current step` add `*(A8:A38&""<>"5.1a")` behind each `(A8:A38&""<>"1.6")`. The payment methods are attached already: `Done`; ask the user once if you do not know.

## What never happens in an update

- **A formula is never overwritten.** `sheet_sync.py` refuses such a cell. Writing by hand: read the cells with `valueRenderOption: FORMULA` first and leave out every one that starts with `=`. It happened: copy the formula from the same cell of the template.
- Nothing the user or a colleague wrote is deleted, shortened or written over, also not what they changed a minute ago (a CONFLICT of `sheet_sync.py`). You may move it into the new form. A text that is out of date is corrected from its source, and the log says so.
- What the user agreed (a requirement, a sample dialog, an approval) does not change in an update. The source says something else: mark it OPEN and ask.
  - _The one exception, in books from before version 3.16:_ a placeholder in a caller's line (`[16 digits, ending in 1234]`, `[name]`) becomes the exact value of the test user that the dialog names. That changes the form, not what was agreed. Write the same value into Sample Dialogs and Test Cases, colour the cells again (`tools/dialog_cells.py fix`), and log the old and the new text.
  - _Ask first_ when the dialog names no test user, the Test Users tab lacks the value, or the value does not fit the rest of the dialog (the last digits that the agent says, the data of the mock): propose one and wait for the answer. Until then the old version number stays.
- Cases from before version 3.18 keep their brackets: an action in round brackets, `(says nothing for 8 seconds)`, is not rewritten. The `LOOK` lines of the check are for cases written since then (`../../nfb-sample-dialogs/references/caller-lines.md`).
- Grades of earlier runs stay as they are; only the form of the newest run column's cells is brought up to date (`requirements-and-test-cases-tabs.md`, "What the result cell holds").
- A value you do not know is not invented: it stays open and is named.

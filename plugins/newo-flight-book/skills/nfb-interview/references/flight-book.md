# From the kit to the Flight Book

Create the sheet as always (`../../nfb-sheet/SKILL.md`). The kit fills these tabs; the layout and the look are those of `nfb-sheet`.

**One tool writes them:**
1. `get_spreadsheet` with the fields `["sheets.properties"]`, saved as `titles.json`.
2. `python3 <plugin folder>/tools/interview_book.py parts <kit> school.json titles.json --name "<agent>" -o parts`: numbered files, each one call for the Google Sheets connector. Send them in order, unchanged. It also removes the examples of the template.
3. When the agent exists: the same with `--agent C_NE_... --phone +1... --only Agents` into a new folder. Then its IDN into the Implementation Plan, and all call links with `tools/sheet_sync.py links read.json --org "<program>, admissions interview"` until it prints `0 cells to write` (`../../nfb-sheet/references/call-link.md`). It takes the caller's number from Test Users by the `(TU-nn)` in "Before you call": never remove it. All candidates have the same name, and without the TU number every case would get one number and so one plan.
4. `gate` with the reads of `book_check.py ranges`: `--before creation`, later `--before calls --report <install report>` (`project_attributes_private_dynamic_cv2_install_report`; without it Contract Design counts as not compared, and the gate stays red). It compares the book with this kit line by line and names what is missing or left over. It also names the number of OPEN requirements: no obstacle for a test agent.

**In the Executive Summary the `Agent type` is `Admissions interview agent`**, exactly: `book_check.py` then does not ask for the rough-day dialog of a booking agent.

**Scenario Blocks has no tool.** One row for each block of the installed layout, in the order the model gets them: read `layouts`, `blocks`, `scenarios`, `native_tools` in the installed contract and the rendered text in `..._cv2_scenario_texts`; one row for each step, one for the fixed lines, one for the tool, with the place in the contract and the number of characters. A row for what the program sends back (`interview_next`, `interview_listen`) needs the first call.

`tools/contract_tab.py` reads files. When the client gives the answer of the platform in the chat and not as a file, save it to the private folder first, unchanged. The parts of `interview_book.py` are for the first filling only: later changes go in with `tools/sheet_sync.py plan`, which never writes over somebody else's change.

A helper task in the background can send the parts while you prepare the build. It is about 100 KB of text, so start it early. What each file is for:

| File of the kit | Tab | How |
|---|---|---|
| `requirements.json` | Requirements | one row each, the columns of the template. OPEN rows are the list of questions for the school |
| `dialogs.json` | Sample Dialogs | title row, note, then the lines. The column with the tool shows the status that the model sends |
| `cases.json` | Test Cases, columns A to F | columns A, B, D, E, F as values. Column C never as values: `interview_book.py`, later `sheet_sync.py` |
| `cells.json` | Test Cases, column C | read by `interview_book.py`: each dialog with the caller number of its plan |
| `contract.json` | Contract Design | the design before the build. After the install write the tab again from the installed contract: read it with `get_agent_contract`, then `tools/contract_tab.py` with `--connectors` and `--settings` (it shows how the voice is set) and `tools/sheet_sync.py whole` |
| `run.json` | none | the `cases` of `start_assessor_run` for Studio's own test caller, each with its `caller_phone` |
| `callers.json` | none | the `brief` of each case for another automatic caller |

**Every tab that a change touches is updated in the same turn**: Requirements, Sample Dialogs, Test Cases, Contract Design, Scenario Blocks, Defects, Implementation Log, Executive Summary. A Contract Design that shows the last build but one is a wrong document.

## The dialogs

24 to 30 cases, by what the school uses: 24 always (SDU-01 to 23, SDU-30), SDU-24 with a time limit, SDU-25 and 26 with follow-ups, SDU-27 to 29 for the lines of candidate protection. **A number belongs to one situation for good**; a gap in the numbers is right. Most begin at the first question and use one or two questions, so that a call takes one to three minutes. SDU-01 is the whole interview with all questions.

They cover the template dialogs IV-01 to IV-12 (`../../nfb-sample-dialogs/references/templates-interview.md`) and add: the questions load late or not at all, the interview is already closed, nobody answers, a sentence broken off, "can you hear me?", thanks during the closing, going back and starting over, a request for the answer, an answer and a question in one breath.

**What the cases do not test**, so say it when you report a share:
- the requirements that `build` lists after "no case tests"; they are checked in the settings, in the report of a call or by the school;
- a candidate with a strong accent, a stammer or slow speech, a noisy room, a second person who speaks, an answer of several minutes, a wrong name, "how many questions are left?", "goodbye" in the middle. Let people play these in the school's own calls, and write a case for each that goes wrong.

The cases come from the people who wrote the template. Ask somebody who has not seen them for five more before the hand-over.

**Show the owner first** the greeting, SDU-01, the closings and SDU-12 (insults). Then the rest in one reading, with the tour of the Flight Book (`../../nfb-sample-dialogs/SKILL.md`, "The tour"). A situation of this school that is missing is added as a dialog with its own case, and its rule goes to `nfb-contract-forge`: does the contract carry it already?

**The contract check of `nfb-test`** (no run while `contract_forge.py check` is red) holds here too: run it once on the installed contract with the pack. A school that changes nothing but data does not need the rest of the forge; a rule or a dialog of your own does.

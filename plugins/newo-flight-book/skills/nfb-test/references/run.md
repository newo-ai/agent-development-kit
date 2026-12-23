# Run, playbook and the bar

> **Pack note** (C12): the bar is 90% here and "95% reliability or higher" in the plan (step 5.4). 90% opens the user's own testing; step 5.4 is Done at 95%.

### 8.2 Run
Scripted voice runs follow §5A.6 (whole seconds, a 4 s pause before each caller line, never kill a runner mid-call, probe the test data first); grade them per §5A.7, and a call where the script fell out of step is RETEST, not Fail.
1. Get the agent's number: `get_connectors`, connector `newo_voice`, setting `agent_phone_number`; write it into the
   notes and the run header.
2. Write the run header into the sheet when the run starts (start date-time, IDN, phone, build, tester; in an assessor run also its IDN and the line).
3. Run the cases in this order. **Run 1 (column F)**: the text run, done by you through the sandbox chat connector, each case graded per §5.2. **Then the user's voice run** (a new column): the user calls the agent's number and makes a web call, following column B; you read each session and grade it. The AI assessor (§8.2b), when the user chose it, makes the voice run instead: read its fields on the Executive Summary first; the direction in each case ID decides who dials whom and on which line.
4. After each call: read it (`list_sessions`, `get_session`, logs), grade it (Success A / Success B / Fail, §5.2)
   against the failure criteria (column D) and the grades of §5.2, write the cell at once, before the next call (one by one, never batched).

### 8.2a Test-run playbook: stop at the first Fail
Early runs, while Fail is not yet below 15% of the graded cases:
1. Run the test cases in order until the first Fail. Stop the run there.
2. Debug that Fail with the context chain of 5A.9 (what the model really saw, the rule, the context, its size, contradictions, weak wording) and fix it by layer (5A.7).
3. Retest the same case. Go on to the next cases only when it passes. After 3 failed fix attempts, write it in Defects as unresolved with what was tried, and go on; why it resisted is a separate investigation.
Late runs, once Fail is below 15%: run the whole suite, then fix looking at the whole run. Failures come first. A Success B rate above 50% is also a bad sign: generalise the causes of the Success B grades and fix those classes.
Always: re-read the dialogues of the agent and the automatic caller regularly, and make sure a Fail or a Success B was not caused by a wrong, unnatural or broken caller. Such a case is RETEST (a harness problem), not an agent defect.
Write every grade into its cell as soon as its call or chat ends, one by one, unless the user asks otherwise; never hold grades for a batch.
When you tell the user about a part of the sheet or a doc (a tab, a run column, a row, a cell range, a heading), give a link straight to it: `.../edit#gid=<sheetId>&range=G1:G40` for a run column, `&range=A15:D15` for a row, a heading link for a section of a doc. Never name a column or a tab without its link.
### 8.3 The bar
Phase 1 is ready for the user's own testing when **at least 90% of the graded cases are Success A or B** on a build made only from the
notes, with **no account-specific patches**, on phone and on web.
### 8.4 The user's testing
Only after the bar is met: the user and the business call the agent themselves (their own scenarios). Their findings
become new rows in the sheet.

---
Where the § references lead (open one only when the step needs it):
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A.6: `scripted-voice-runs.md`
- §5A.7: `../../nfb-debug/references/grade-and-fix.md`
- §5A.9: `../../nfb-debug/references/debugging-algorithm.md`
- §8.2b: `ai-assessor.md`

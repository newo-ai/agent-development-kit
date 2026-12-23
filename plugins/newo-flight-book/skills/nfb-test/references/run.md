# Run, playbook and the bar

### 8.2 Run
Scripted voice runs follow §5A.6 (whole seconds, a 4 s pause before each caller line, never kill a runner mid-call, probe the test data first); grade them per §5A.7, and a call where the script fell out of step is RETEST, not Fail.
1. Get the agent's number: `get_connectors`, connector `newo_voice`, setting `agent_phone_number`; write it into the
   notes and the run header.
2. Write the run header into the sheet when the run starts (start date-time, IDN, phone, build, tester; in an assessor run also its IDN and the line).
3. Run the cases in this order. **Run 1 (column F)**: the text run, done by you through the sandbox chat connector, each case graded per §5.2, until its Fail rate is below 15% (§8.2a). **Then the voice run** (the next column, all cases): the AI assessor (§8.2b) when the user chose it, or the user's own calls (§8.4) and a web call, following column B; you read each session and grade it. Read the assessor's fields on the Executive Summary first; the direction in each case ID decides who dials whom and on which line.
4. After each call: read it (`list_sessions`, `get_session`, logs), grade it (Success A / Success B / Fail, §5.2)
   against the failure criteria (column D) and the grades of §5.2, write the cell at once (one by one, never batched).

### 8.2a Test-run playbook: one column until Fail is below 15%, then a full regression
_The caller_ below is whoever plays the cases: the AI assessor, or you in the sandbox chat. **A new column is a full regression run, from the first case to the last. A retest never opens a column.**

**A. Go down the column.**
1. Run the cases from the first to the last. Success A or Success B: go to the next case.
2. **A Fail: start on its fix at once, while the caller goes on with the cases below it.** Find the cause with the context chain of 5A.9 (what the model really saw, the rule, the context, its size, contradictions, weak wording) and prepare a precise fix by layer (5A.7). **The contract comes first:** most fixes are changes of the contract.
3. **The fix is ready: stop the caller.** Let the current call end, never cut it. Then apply the fix, with no call open and with the user's "yes" (§0.1), and read it back.
4. **Retest that Fail, in the same cell.** The new result goes on top, the old one stays below it (§5.2): the first line is the grade, then the session ID, then for a Success B why it is not an A, and nothing more for a Success A. Still a Fail: write that too, change the fix precisely, retest again. After 3 failed attempts write it in Defects as unresolved, with what was tried, and go on.
5. The caller goes on from the first case that has not run yet, until the last one.

**B. At the end of the column, look at its Fail rate.**
- **15% or more:** stay in this column. Take the Fails one by one: a precise fix, a retest of that case only, in its cell. Repeat until the rate is below 15%.
- **Below 15%, and lower than in the column before it (or 0%):** open the next column and run **all** cases again, from the first to the last, on the current build, in the same way (A, then B). It shows whether the fixes broke something else.
- **Below 15%, but not lower than in the column before it:** the fixes broke something, or did not help. Compare text with text and voice with voice; the first voice column has nothing to compare with. Take the cases that were good before and are a Fail now first, and stay in this column until the rate is lower. Only unresolved Fails are left (3 attempts each): stop, tell the user which cases fail and what a caller loses, and let them decide.

Each column should end more reliable than the one before it. Fails come first; a Success B rate above 50% is also a bad sign: generalise the causes of the Success B grades and fix those classes. Step 5.4 is Done at 95% (§8.3).

Always: re-read the dialogues of the agent and the automatic caller regularly, and make sure a Fail or a Success B was not caused by a wrong, unnatural or broken caller. Such a case is RETEST (a harness problem), not an agent defect.
Write every grade into its cell as soon as its call or chat ends, one by one, unless the user asks otherwise; never hold grades for a batch.
When you tell the user about a part of the sheet or a doc (a tab, a run column, a row, a cell range, a heading), give a link straight to it: `.../edit#gid=<sheetId>&range=G1:G40` for a run column, `&range=A15:D15` for a row, a heading link for a section of a doc. Never name a column or a tab without its link.
### 8.3 The bars
The rate is Success A + Success B in percent of the graded cases, in a column where every case has run, with **no account-specific patches** of the core.
| Rate | What it opens |
|---|---|
| **80%** or more | the user's own first calls (§8.4). The automatic runs go on |
| Fail **below 15%** | the next column, a full regression run (§8.2a) |
| **95%** or more in a full regression column with no fix installed during it, so that every result is from the same build | step 5.4 is Done |
### 8.4 The user's own calls
**From 80%, offer them yourself, and do not stop the automatic runs for them.** One case per message, with the number, what to say and a link to its row. In this order:
1. **The happy paths first:** the main conversations of phase 1, also when they are already Success A or B. The user hears the agent at its best, and approves the main path or says what to change.
2. **Then the Fails**, once the happy paths are approved. The automatic grade is often stricter than a person: ask "Is this acceptable for your business?" If the user says it is not a Fail, write the new grade on top in the same cell with the reason "accepted by the user", and correct the failure criteria (column D) of that case. Some Fails nobody can accept away: private data given without identification, a wrong answer in an emergency, and a booking, order or payment that is false.
3. Then the user and the business call with scenarios of their own. Their findings become new rows in the sheet.

Never apply a fix while the user is on a call (§0.1).

---
Where the § references lead (open one only when the step needs it):
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A.6: `scripted-voice-runs.md`
- §5A.7: `../../nfb-debug/references/grade-and-fix.md`
- §5A.9: `../../nfb-debug/references/debugging-algorithm.md`
- §8.2b: `ai-assessor.md`

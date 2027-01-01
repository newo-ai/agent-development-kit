# Run, playbook and the bar

### Before the run: say it, start it
**No run without the line `Check AU: OK` in the Implementation Log** (`../../nfb-build/references/clean-account.md`). It is missing: do the check now, without asking whether you may. Rows 1, 5 and 8 can need an answer from the user: ask for all of it in one message.

**On a test agent, inside the free units, the run needs no permission.** A test agent is the agent this project builds, as long as all of this is true; read it, do not assume it: `project_attributes_setting_test_mode` is `True`, no real number or address of the business is in it (check N), and no real caller reaches it (the business line is not forwarded to it, not even for a trial launch). One of them is not true, or you cannot tell: ask before the run. A demo agent has its own four checks and runs without test mode (`nfb-demo`). An agent that takes real calls: the live-agent rule (§0.1).

Then say in one message how many cases, text or voice, your estimate of the time and of the units, with the link to the run column, and start in the same turn. This holds for the text run, for the run of the automatic test caller, for the rest of a run that was interrupted, and for the cases that a change of the user touches: run them again yourself, all of them, not one quick chat.

**The creation "yes" covers the fixes of your test runs on this test agent.** The creation message said it (in older projects "I run the tests and fix what fails", `../../nfb-build/references/create.md`), so do not ask again at each run. Through 90% passing it covers contract fixes that bring the agent back to an **agreed** requirement or dialog (the list below). Save the old layer before each fix, write each fix into the Defects tab, and list them all in the report at the end.
- **The user wants to decide each fix:** they can say so at any time. Then collect the fixes that are ready and ask for them in one list, not one by one.
- **The creation message did not name the fixes** (an agent from an older session or another tool): ask once, with the start message: **"Run, fix and retest by yourself"** (recommended) or **"Ask me before each fix"**. The run goes on meanwhile, only the installs wait.

**Count the units before you start** (`free-units.md`): a new account has 50 free units, and test calls use them too. Say how many this run uses. A run with the automatic test caller also costs money by the minute in Knowledge Studio (`free-units.md`): say that sum too, as an estimate, and stay inside the limit of the creation "yes". More than are left: ask for the card first, or offer a shorter run. A run that goes past the free units, by text too, is charged to the card: it needs one "yes": the number of calls, an upper limit with the retests, the estimated price; ask again only when you would go past that limit. You cannot tell how many are left: ask as if it costs money.

Always ask first, whatever the user said before, for: a new or changed requirement, a wording the user approved, code of the client's own integration, the core, a real CRM or another real system, a message to a real person, spending money. On an agent that takes real calls every fix needs its own "yes"; on its test copy it is tried first, without one (`../../nfb-change/references/test-copy.md`).

**Say how it goes, without being asked.** One line when the run starts, one line at every Fail, and one line about every ten minutes: "9 of 21 done: 7 good, 2 Fail; I am fixing SDU-07; about 25 minutes left." Never more than that in the middle of a run: the details are in the sheet. When you wait for something (an install, a call that does not start), say what and for how long.

**At about 20 calls or 20 units, tests included, warn the user** that the free units end and a card is needed to go on (`free-units.md`, "Warn"). Do not wait to be asked, and do not wait for the end.

**Calls stopped? First guess: the free units are over.** The agent does not pick up, the chat is silent: check them (`free-units.md`, "Calls stopped") before you look for a defect.

### 8.2 Run
**Session timeouts: 60 s while you test (180 s with many chats side by side), the old values after it.** By default an unfinished chat stays open for 580 s, so every chat case waits up to ten minutes for its session to close and its report to arrive. A call closes by `project_attributes_setting_voice_session_close_after_call_s` (60 s): leave it. Only an agent without that setting (an older template) closes a call by `project_attributes_setting_conversation_session_timeout_unfinished_voice` (90 or 300 s).
- _Before the first case._ Read `project_attributes_setting_conversation_session_timeout_unfinished_chat`, and on an older template the voice one too. Write the old values into `build-notes.md` and the Implementation Log ("to restore"). Then set them to `60`, or to `180` when more than four chats run side by side (a pause between two lines is longer than a minute then, and 60 s would cut the chat), and read them back. If the log still has an open "to restore" line from an earlier run, the values in that line are the old ones, not the 60 you read now.
- _An install puts them back._ After every install in the middle of a run write the test values again and read them. `tools/build.py plan-setting <idn> <value>` once, and `build.py read` names it when it happened.
- _After the last case._ Fixes were installed during the run: write the Contract Design tab again, once (`tools/contract_tab.py`). Write the old values back (an empty one stays empty), read them back and close the line in the log. Do it also when the run is stopped or breaks off, at the end of your work day, and always before the hand-over and the launch.
- _Exceptions._ The call-back dialog, and a dialog with a pause or a lookup longer than 60 s, run last, with the old values.
- _The cold case first._ A case that needs a cold line (`../../nfb-sheet/references/before-you-call.md`, "Warm line, cold line") is played before all others, or it waits for the next quiet two hours.
- Name it in the creation message, with the tests, or in the start message, in plain words ("for the tests I let the agent close a finished chat after one minute, and put it back afterwards"): the "yes" to the tests covers these changes. No such "yes" yet: ask with the start message and run with the old values until the answer comes.

**Test mode does not hold back the session reports.** With `project_attributes_setting_session_ended_report_enabled` = `True` a report of every test conversation goes to its usual recipients, by e-mail or text. Before the first case look who they are:
- _Only the project's own test addresses:_ leave it on. The delivery is part of the test.
- _Anybody else:_ set it to `False` for the run, with the old value next to the timeouts ("to restore"). Put it back only after the last test session has **closed**: a report goes out at the close. The cases that check the report itself run with a test address as the recipient.

**An agent that works by the clock** (day, evening, closed) gets its cases in groups, one group for each time window. You set the window for the test, as a setting of the agent (never by asking the user to edit it), note the old value next to the timeouts ("to restore"), and tell the user which window is on while it is on. When the user wants to try another window by hand, you switch it.

**Every call or chat that plays a dialog is a test run**, also the "quick check" after the setup or after a fix: it gets its result cell in the tab (§5.2).

**Two versions, two runs.** Read `project_attributes_setting_scenario_channel_versions_enabled` first (`../../nfb-contract-forge/references/voice-and-chat.md`, part 2):
- _Off, or empty:_ the sandbox reads the words of a call. The text run plays every case, and the caller writes as a person speaks.
- _On:_ the sandbox reads the words of a chat. The text run plays the `(T)` cases, and the caller writes as people write in a chat. The cases of a call are played by the automatic test caller. `tools/chat_run.py` leaves them out by itself when `platform/settings.json` says that the setting is on, and names them.
- _On, and the cases of a call in text too:_ not in this run. Play them before you switch the chat version on, or by the automatic test caller. (planned: one conversation marked as a call with `test_text_as_call`)
- _On, and there is no chat for customers:_ switch it off and install before the first run.
- _Chat-only agent:_ the text run covers the whole build. Pass `--chat-agent` to play all chat cases, including older IDs without `(T)`. Skip the voice run and voice invitation.

**All text cases side by side: up to 20 callers.** `tools/chat_run.py` plays every case with a caller of its own, all at the same time: `cases` takes them from the approved dialogs, `run` plays, `show` prints them for the helper that grades (step 4 below), `cells` prepares one sheet write for the graded text run. Pass the exact `ran` timestamp of the install report as `--build`, the run column as `--run-id`, and use the installed contract to map native actions. The time depends on the number of rounds, the answers and the per-session log reads. It needs the Newo CLI, signed in (`../../nfb-harness/references/platform-tools.md`, "The Newo CLI").
- _The rounds have a pause, and the script keeps it._ In a round every caller says one line; the next one starts when all have their answer and what they said is stored. An account stores one line after another: about 11 seconds and 3.3 more for each caller, so 25 seconds for four callers and 75 for twenty. **Do not shorten it.** Faster runs look perfect and prove nothing: the agent says "I'm passing it on", and the action never starts, because the name and number come too late.
- _The words are not the proof of an action._ A message, a text, a booking: the script reads each test session’s log after the run and names expected actions that were missing. Check the action result before giving a Success. Missing log evidence means verify or retest.
- _The caller answers what the agent asked_, not the next line of the script. `PLAY AGAIN` in the output: the caller did not fit, no answer came, or the agent asked in a loop. Play it alone (`--only SDU-04 --at-once 1`): the same again is a Fail, a good one was a problem of the run.
- _Every case is a new person_ in the runs of `chat_run.py` and of the automatic test caller, side by side or one after another. A person who dials is recognised by the number: `../../nfb-sheet/references/before-you-call.md`, "Wait". Only the two calls of one case share a person, and one chat cannot show them: `chat_run.py` names such a case and leaves it to a call, and `build.py` asks for no chat grade. **An agent for a chat only:** play both chats by hand ("No CLI", below), with the same persona and actor, the second one after the first has closed **(to confirm)**, and record the grade with `build.py result`.
- _The callers' numbers are made-up ones_ (+1 650 555 0100 to 0199): outside the test mode a text to any other number is really sent. `chat_run.py` plays nothing while a case has another one. `--safe-numbers SDU-04` lets a case through whose number belongs to nobody (a range that another country keeps for invented numbers) or to the user, who said that they want the text; never to make a run start.
- _One after another, at the end:_ the same table, slot or record, a time window, the cold line. Mark it `"alone": true`. Different test users and different days make most cases independent: prefer that.
- _Three sizes._ Right after the first install `--smoke 4` and one call. After a fix only what it touched: `--failed runs/<last>.json`, and `--tool <the tool that was changed>`. Once at the end, on one build, everything.
- _Units._ Side by side costs the same units as one after another: count them before the run (`free-units.md`).
- _After a Fail_ the other chats go on. Install the fix when no chat is open. A chat that did not end with a goodbye stays open until its timeout, three minutes at most: prepare the next fix meanwhile.
- _No CLI:_ play groups of four by hand through `newo_request`: the first line of the four cases in one message, read all answers, 25 seconds later the second lines, and so on. Not more than four. Record the grades with `build.py result <case> --result-channel chat --build "<install report ran>" --session <ID> --grade <grade> --kind smoke|full` (choose the actual run kind). Record voice grades the same way with `--result-channel voice`. For `--kind full`, use the same `--run-id "<run column>"` for every case in that regression. For a chat case blocked by a voice-only tool, add `--why "needs voice: <tool>"` to its `BLOCKED` grade and play it by voice. If there is no test caller, also record the reason with `build.py no-test-caller --why "..."` so the text run can complete first.

**Use the sandbox connector `convo_agent_sandbox`:** on the new template `test_agent_sandbox` gives no answer and no error. The four requests of a chat through `newo_request`: `../../nfb-demo/references/recipe.md`, part 4. While one session closes, write the grade of the last one.

**Which tools exist in the chat?** Some tools are given to the model only on a voice call. Before the text run compare the tools of one chat session with the tools the dialogs use. A case that needs a voice-only tool, or a key press on the phone, is `BLOCKED: needs voice`, not a Fail, and the run goes on. A text run also cannot show the caller ID, pauses, interruptions, speech recognition and what is said while a tool works. A defect that may come from the channel is confirmed in a voice call before you fix it.

Voice runs follow §5A.6 (probe the test data first, never cut an open call); a call where the caller fell out of step is RETEST, not Fail.
1. Get the agent's number: `get_connectors`, connector `newo_voice`, setting `agent_phone_number`; write it into the
   notes and the run header.
2. Write the run header into the sheet when the run starts (start date-time, IDN, phone, build, tester; in a run of the test caller also how many calls at once).
3. Run the cases in this order. **Run 1 (column G)**: the text run, done by you through the sandbox chat connector, until its Fail rate is below 15% (§8.2a). **Then the voice run** (the next column, voice cases): the automatic test caller of Knowledge Studio, five calls at once (§8.2b). The user's own calls (§8.4) replace it only when it cannot run or the user refused it. Follow columns B and C. The direction in each case ID decides who calls whom. **Cases in which the caller presses keys are not played by the test caller:** write `NOT RUN` with its fixed reason into their cells (`test-caller.md`, "What it cannot play") and put them on the list for a live tester (§8.4).
4. **One grade for each call or chat, from a separate helper, right after it ends.**
   - _Collect:_ the transcript, the actions of the agent (its tool calls and their answers, from `get_assessor_run` and the logs), and the row of this case: the dialog, Expected behaviour, Failure criteria.
   - _Give only this, with the definitions of the grades (§5.2), to a helper that has not seen the build work:_ a fresh subagent in the background, while the next calls go on. It gets nothing about how or why the agent was built, no earlier grade and not your opinion, and it reads nothing else. Calls that end together can go to one helper; never wait for the end of the run.
   - _It answers with one grade_, Success A, Success B or Fail, and a short quote that proves it. A call that the caller, the script or the platform spoiled gets no grade: it is `RETEST` and is played again.
   - _Write it into the cell at once_, case by case (§5.2).
   - _No subagents in your program:_ read this material once more, on its own and from the start, and grade only from it. The log says `Graded without a helper: <reason>`.
   - _Whoever tests disagrees_ (you or a person): change this same grade and write the reason in the same cell (`tools/result_cells.py add … --regrade`); record it again with `build.py result`, with the same channel, kind and run ID. There is no second grade beside it and no second rate, such as "own" and "independent".

### 8.2a Test-run playbook: one column until Fail is below 15%, then a full regression
_The caller_ below is whoever plays the cases: the test caller, or you in the sandbox chat. **A new column is a full regression run, from the first case to the last. A retest never opens a column.** **The rate in percent comes from one build:** good cases of an older build and retests of a newer one, added together, give a number that no caller will meet (`tools/build.py` counts only the installed build).

**A. Go down the column.**
1. Run the cases from the first to the last. Success A or Success B: go to the next case.
2. **A Fail: start on its fix at once, while the caller goes on with the cases below it.** Find the cause with the context chain of 5A.9 (what the model really saw, the rule, the context, its size, contradictions, weak wording) and prepare a precise fix by layer (5A.7). **The contract comes first:** most fixes are changes of the contract.
3. **The fix is ready: stop the caller.** Let the open calls end, never cut them (`stop_assessor_run` with `after_current`). Then apply the fix, with no call open and with the user's "yes" ("Before the run", above), and read it back. **Install in batches:** each install takes 1 to 4 minutes, so put all fixes that are ready into one.
4. **Retest that Fail, in the same cell.** The new result goes on top, the old one stays below it (§5.2): the grade alone on line 1, the link to the recording on line 2, then for a Success B or a Fail why, and nothing more for a Success A; an empty line before the older result. Still a Fail: write that too, change the fix precisely, retest again. A defect that came only sometimes needs three good retests in a row: one can be luck. The graded calls in the cell show the number of attempts. **After 3 failed attempts stop fixing this case:** write it in Defects as unresolved, with what was tried, tell the user in one line, and go on.
5. The caller goes on from the first case that has not run yet, until the last one.

**B. At the end of the column, look at its Fail rate.**
- **15% or more:** stay in this column. Take the Fails one by one: a precise fix, a retest of that case only, in its cell. Repeat until the rate is below 15%.
- **Below 15%, and lower than in the column before it (or 0%):** open the next column and run **all** cases again, from the first to the last, on the current build, in the same way (A, then B). It shows whether the fixes broke something else. When its cells come from several versions of the contract (a fix in the middle), say so with the rate.
- **Below 15%, but not lower than in the column before it:** the fixes broke something, or did not help. Compare text with text and voice with voice; the first voice column has nothing to compare with. Take the cases that were good before and are a Fail now first, and stay in this column until the rate is lower. Only unresolved Fails are left (3 attempts each): stop, tell the user which cases fail and what a caller loses, and let them decide.

Each column should end more reliable than the one before it. Fails come first; a Success B rate above 50% is also a bad sign: generalise the causes of the Success B grades and fix those classes. Step 5.4 is Done at 95%, with the keypad cases played by a live tester (§8.3).

Always: re-read the dialogues of the agent and the automatic caller regularly, and make sure a Fail or a Success B was not caused by a wrong, unnatural or broken caller. Such a case is RETEST (a harness problem), not an agent defect.
Who grades, and when: §8.2, step 4. The chats of `chat_run.py` end together: their grades go into the sheet in one write, `chat_run.py cells`, right after the run. Read the tab right before it: the result that stands in a cell by then stays below the new one.
When you tell the user about a part of the sheet or a doc (a tab, a run column, a row, a cell range, a heading), give a link straight to it: `.../edit#gid=<sheetId>&range=G1:G40` for a run column, `&range=A15:D15` for a row, a heading link for a section of a doc. Never name a column or a tab without its link.
### 8.3 The bars
The creation approval covers the automatic build and fix cycle through 90% passing. Step 5.4 still requires the full 95% regression and keypad checks below. Get approval for any further changes after the agreed cycle.

The rate is Success A + Success B in percent of the graded cases, in a column where every case has run (for the 80% and 15% bars, keypad cases that wait for a live tester are named, not counted), with **no account-specific patches** of the core.
**Say the rate the same way every time:** "19 of 21 cases graded, 2 not run; 17 of 19 good (12 A, 5 B): 89%, by voice." A text rate and a voice rate are two numbers, never mixed: the bars below count voice. For a build with voice, a text rate opens the voice run. For a chat-only agent, use the text regression rate for the 95% bar and skip the voice and keypad steps. **No test caller for a build with voice:** the user's own calls are the voice run, so the text rate opens them: Fail below 15% and 80% Success A + B in text. Tell the user that these are the first voice calls of this agent.

| Rate | What it opens |
|---|---|
| **80%** or more | the user's own first calls (§8.4). The automatic runs go on |
| Fail **below 15%** | the next column, a full regression run (§8.2a) |
| **95%** or more in a full regression column with no fix installed during it, so that every result is from the same build, **and a live tester has played every keypad case on that build, none of them a Fail** (the contract version is in the note of the cell) | step 5.4 is Done |
### 8.4 The user's own calls
**The invitation.** Send it once, when the **voice** run has reached 80% (without a test caller the bars of §8.3 for the text run) and every voice case has its working link, with a link to the Test Cases tab. In the user's language:

> "Your agent is ready for your calls: **12 test cases** are in the Flight Book. Open a case, click `CLICK HERE TO CALL`, read who you are, and speak. Meanwhile I go on with the automatic calls."

- It is an invitation, not a question. The automatic calls are your work: never ask whether you may run them inside the free units, or let the user choose between them and their own calls.
- The links carry a pass **(to confirm)**: add in one line that everybody who has the book can call the agent, and that these calls use its units.

**From 80%, offer them yourself, and do not stop the automatic runs for them.** One case per message, with the number, what to say and a link to its row. In this order:
1. **The happy paths first:** the main conversations of phase 1, also when they are already Success A or B. The user hears the agent at its best, and approves the main path or says what to change.
2. **Then the Fails**, once the happy paths are approved. The automatic grade is often stricter than a person: ask "Is this acceptable for your business?" If the user says it is not a Fail, change this grade to `Success B` with the reason "accepted by the user" (§8.2, step 4), and correct the failure criteria (column E) of that case. Some Fails nobody can accept away: private data given without identification, a wrong answer in an emergency, and a booking, order or payment that is false.
3. **The keypad cases**, which the automatic caller cannot play (`NOT RUN` in their cells): a live tester types the digits that stand in the dialog. Without these calls step 5.4 does not close (§8.3). The new result goes on top in the same cell.
4. Then the user and the business call with scenarios of their own. Their findings become new rows in the sheet.

### 8.4a The user's first call: one web call, with a button
People want to hear their agent, and hearing it early keeps them with the project. **Every voice project has this moment, once**, as soon as all of this is true:
- the contract check has no RED, the contract layer is installed, and the knowledge is in (the small base is enough: `../../nfb-data/references/studio-base.md`, part 0);
- the first text run, about ten cases side by side, left no open Fail in the case you offer;
- **one voice call of the automatic caller with this same case was good:** you know that the line works before the user tries it;
- the agent is in test mode, and no change is being installed.

Take one short case from the top of the list and give **its own link** from column C, on a line of its own, like a button:

> Your agent passed its first ten conversations 🎉 Now it is your turn: one call, two minutes.
>
> **[📞 CALL MIA NOW](<the link of the case>)**
>
> You are Sam and want a table for two on Friday. The page shows you what to say; allow the microphone. By phone: +1 ...

- **Always the phone number beside the button.** In a web call very short answers can get lost; whoever hears that calls by phone.
- The link opens for members of the Studio organization or with a pass (`../../nfb-sheet/references/call-link.md`, "Who can open it").
- Do not wait for the call and do not ask again: your runs go on. Change nothing while the user is on the line.
- Afterwards the result first, thanks, the remarks as findings, fixed together with the others: no new call after each remark. This call has no grade and opens nothing: the user's **test** calls still wait for 80% (§8.3).

### 8.4b For every call of the user
**Before the user dials, say what is not real.** In test mode nothing is transferred and text messages are only simulated; say so, and say what they will hear instead. A user who waits for a text that never comes reports a defect that is not one. Read `project_attributes_setting_test_mode` right before you invite them, never from memory (check AV). When they want the real thing, name who would receive it and ask for a "yes". **After the call say the result first:** where the call would have gone (the department and the line), what was recorded, what was sent. The user cannot hear this in the call.

**No invitation to a test call** while the same case fails in the chat, or before the conversation logic is installed. From 80% on, name the cases that still fail before the user dials, and start with those that work.

**Make the call easy.** For each case give a small table in the chat, "The agent asks" / "You say", taken from the dialog, with the English in brackets when needed. Put column B of the case above it ("Before you call": which phone, how long to wait, who you are, what you want). Add the three rules once: from the same number wait as long as column B says, from another number not at all (the blue link `CLICK HERE TO CALL` calls with the number of the case: `../../nfb-sheet/references/call-link.md`); if the agent reads something back wrong, say "No" and correct it; after the call write only the case ID and "done", or press `Copy result` on the page of the call **(to confirm)** and paste it here. It names the case, the agent, the time and the session; it is a message to you, not a result cell. When it says "Do not grade", the agent did not have the date and time of the case: RETEST. You find the session yourself. Say yourself whether the agent must forget the last call, and reset it before the user dials. A slip of the caller is RETEST, not a Fail.

**What the user reports from a call is a defect like any other.** Do not fix one remark and ask for the next call. Write down all remarks first, give each its requirement, dialog line and case (`../../nfb-debug/SKILL.md`, step 6), fix them in one batch, run the affected cases yourself in text, and only then invite the user to call again.

**An agent that calls out does the dialling.** Do not ask the user to dial it. Ask for one "yes" to a series of calls to the user's own number ("up to five calls in the next hour"), say before each one that it is coming, and which case it is. Retry limits, "already called today" marks and results of the call before are reset before each case, or they stop the next one.

Never apply a fix while the user is on a call (§0.1).

---
Where the § references lead (open one only when the step needs it):
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A.6: `scripted-voice-runs.md`
- §5A.7: `../../nfb-debug/references/grade-and-fix.md`
- §5A.9: `../../nfb-debug/references/debugging-algorithm.md`
- §8.2b: `test-caller.md`

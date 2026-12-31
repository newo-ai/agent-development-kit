---
name: nfb-test
description: Steps 5.2-5.3 of the NFB Harness. Turn sample dialogs into test cases, run them on a Newo agent by sandbox chat, by the test caller of Knowledge Studio or by the user's calls, and write one independent grade for each, Success A, Success B or Fail, into the Flight Book. Use when test cases for a Newo agent are written, run, re-run or graded, or when automatic test calls are set up. Started by the harness itself right after the agent is built, in this order - the text run, then the automatic test caller, and only then the user's calls. Only for a project run with a Flight Book.
---

# Steps 5.2-5.3: test the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** a built agent that passed its checks, and reviewed sample dialogs.

## Step 5.2: cases

1. Read `references/cases.md` and `../nfb-sheet/references/requirements-and-test-cases-tabs.md`.
2. One row per sample dialog, same ID, the whole dialog in one cell; short knowledge questions may be added without a dialog. **User lines bold blue, English in brackets when the agent speaks another language**: write the column with `tools/dialog_cells.py write` (text and colour in one write) and run `check` before you go on; again after every change of a dialog. Make the failure criteria concrete.
2a. A case that needs a special condition (outside opening hours, a search that answers nothing, a second call from the same phone) starts Expected behaviour with it: `Condition: ...; how to set it: ...; how to undo it: ...`.
2b. **The links come with the agent:** one command writes the link `CLICK HERE TO CALL` into every voice case, `tools/sheet_sync.py links` (`../nfb-sheet/references/call-link.md`). **No test run starts without them**, in the text run too. A website chat case uses the demo page in column B when it exists. No link to a placeholder agent stays in the book. For voice cases, in the message that announces the text run, ask for the "yes" to a test-call pass (the same file, "The pass"), and go on without waiting for it: until then the links have none.
3. Compare with the list of typical cases. Every requirement has a case.
4. Set the direction: a case where the agent places the call has `(out)` in its ID, on the Sample Dialogs tab too. All others are inbound. A case with `(T)` is a website chat: the text run plays it, the voice caller does not.

## Step 5.3: runs

**You do the testing. The order is fixed: text run, then the automatic test caller, then the user's own calls from 80%.** For a chat-only agent, the text run is the full run. A user who asks to call earlier may. **The user's first call** is a fixed point: after the first text cases and one automatic voice call are good (step 3a). "Without a question" holds only for a **test agent** and inside the free units: check both first (`references/run.md`, "Before the run").

000. **No run on an old Flight Book.** `tools/chat_run.py`, and in Claude Code the plugin for the automatic caller, refuse a run until the links, the settings check and, after an install, Contract Design are done, and say how. Three retests after a fix are free of this. In another client run `python3 tools/book_state.py <IDN>` yourself before the automatic caller. **Check three more things now, not after the run:** the open times of the mock or calendar cover the dates of the cases, the links to order or book open, and the agent's "today" is the day the cases expect.
00. **No run while the contract check is red.** `tools/contract_forge.py check` on the installed contract prints 0 RED (`../nfb-contract-forge/references/worksheet.md`, "Check and walk"). The contract cannot be read, or the script is wrong or cannot run (same place): the log says so, and the text run is the first check. A run against a contract that cannot do the dialog costs units and proves only that.
0. **Start the text run yourself, without a question**, as soon as the contract layer is applied, check R, the contract check and the first health check (`../nfb-build/SKILL.md`, row 12a) passed (or the log says why it cannot run) and the Test Cases tab is filled. Say it in one line: "I am testing the agent now 🧪: 12 conversations by text, all at the same time, about 5 to 10 minutes, about 6 of the 50 free units. You can do something else, I will write." Never ask "shall I run the tests?" or "shall I run the remaining ones?", and never send the user to call instead.
0a. **The automatic test caller is part of every project, and nothing is created for it:** Knowledge Studio plays the customer itself, over WebRTC, several calls at once. For a build with voice cases, check **now**, before the text run, that it can call this agent: one `start_assessor_run` with `check_only` and the voice cases (`references/test-caller.md`, "Before the first run"). It cannot: `No test caller: <reason>` in the log, and the text run opens the user's own calls.
1. Read `references/run.md`. Write the run header when the run starts.
2. Before the run: check that the test data still answers, that a probe event is handled, and which tools the chat has. **Save the session timeouts that `references/run.md`, §8.2 names (the chat's; the call's only on an older template), set them to 60 s (180 s for more than four chats side by side), and restore them when the run ends** (the "yes" to the tests must have named it). Without this every case waits up to ten minutes.
3. **Text run first**, by you, in the sandbox chat: up to 20 callers at the same time with `tools/chat_run.py` (`references/run.md`, §8.2). First the smoke test, a few cases and one call for a build with voice; after a fix only the cases it touched; everything once, at the end, on one build. `tools/build.py` counts only the grades of the installed build. For a build with voice, go to voice when the text Fail rate is below 15%.
3a. **The user's first call.** About ten text cases side by side are good, and one voice call of the automatic caller is good: now invite the user to one call of their own, with a button (`references/run.md`, §8.4a). Your runs go on meanwhile.
4. **For a build with voice, start the automatic test caller** when the text run is below 15% Fail. Read `references/test-caller.md` first.
   - **Several calls at once is the default:** `calls_at_once` `5`. One at a time only for a case that must be alone, or to check whether a pause came from the run.
   - Inside the free units it needs no new "yes": tell the user the number of calls and start. Ask only when the run would cost money, and then name the price.
   - **A case in which the caller presses keys is not played by the test caller:** its cell is `NOT RUN`, and below it "The test caller cannot press keys on the phone's tone keypad." It counts in no rate, and a live tester plays it. The caller never says that it typed something. A text that arrives and the phone line itself are also checked by a person.
   - A case that cannot run is marked `BLOCKED` with its reason, and the run goes on with the next one. One blocked case never stops the run.
   - It really cannot run: say in one line what stops it, log it as `No test caller: <reason>` in the Implementation Log, go on with text, and only then use the user's own calls (`references/run.md`, §8.3, "No test caller").
4a. **The free units end, and you say so first.** A new account has 50 free units, and the test calls use them too. At about 20 calls or units, tests included, tell the user: to go on without a break, attach a card and choose at least Pay As You Go; a monthly plan is cheaper for regular use. **When the agent does not answer, this is your first guess**, before any debugging. Read `references/free-units.md` before the first run.
5. **A Fail: load `nfb-debug` and work on its fix at once, while the caller goes on with the cases below.** Fix ready: stop the run so that the open calls end (`after_current`), apply the fix, retest in the **same cell**, go on. At the end: Fail 15% or more, stay in this column and fix the Fails one by one; below 15%, open the next column for a full regression run. The full order: `references/run.md`, §8.2a.
5a. **For a build with voice, invite the user to call at 80% Success A + B**, happy paths first, then the Fails, while the automatic runs go on (`references/run.md`, §8.4, "The invitation").
5b. **After the first text run, and again after the first voice run: the health check with these calls**, `tools/health_check.py ... --calls` (`../nfb-health-check/SKILL.md`, "An agent that this project builds"). A grade says whether the case was solved; this finds the silence, the repeated question and the promise without an action in cases that passed. Check the calls played so far **before you install a fix**: the tool leaves out calls from before the last install. The run goes on meanwhile.
5c. **After the first full run on one build, the picture "before and after"** with its real numbers, once, in the message about the result (`tools/call_diagrams.py result`; `../nfb-plan/references/terms-and-diagrams.md`, section 5).
6. **One grade for each call, from a separate helper that has not seen the build, right after the call and while the next ones go on** (`references/run.md`, §8.2, step 4). You disagree: change this same grade and write the reason in the same cell; never a second number. **Write each case into the Test Cases tab as soon as it ends** (line 1 the grade alone, line 2 the link to the recording, line 3 the reason for a Success B or a Fail; `tools/result_cells.py add` writes it, §5.2). The recording ID is not the session ID: it is in `recordingUrl` of the `conversation_ended` event. A case that is not in the sheet was not run. The chats of `chat_run.py` end together: write their grades together, right after the run, with `chat_run.py cells`. Tell the user in one line how the run goes: at the start, at each Fail, about every ten minutes.
7. **Never build your own test caller:** no local web page or browser call with a synthetic microphone, no home-made script. Such a caller sends noise or no silence, the agent hears a caller who never stops talking and stays silent, and the run proves nothing. Voice runs are the test caller of Knowledge Studio (`references/test-caller.md`) or the user's calls.
8. A comparison with the business's live agent follows the live-agent rule of `nfb-harness`.

If the user changes a dialog or a rule between runs, load `nfb-change` before the next run.

## Grades in short

- **Fail:** the lead or the case was lost, wrong information that matters was given, or private data was given without identification. Nothing else is a Fail.
- **Success B:** the result was delivered, but not in the best way.
- **Success A:** the result was delivered in the best way.
- **NOT RUN:** no grade, in no rate; for example a keypad case in a run of the test caller.
- **RETEST:** the script, the test data, the caller or the platform failed, so the run proves nothing.

The full definitions are in the sheet reference. Use them, not this summary, when a case is close.

## Done when

- [ ] The session timeouts have their old values again, read back, and the "to restore" line in the log is closed.
- [ ] Every case has its four lines in "Before you call" (`../nfb-sheet/references/before-you-call.md`).
- [ ] Test Cases, the dialogs (column C): `tools/dialog_cells.py check` passes (`../nfb-sheet/references/requirements-and-test-cases-tabs.md`, "Column C").
- [ ] Every result cell of the newest run column: `tools/result_cells.py check` passes. The grades came from the separate helper, or the log says why not (`Graded without a helper: <reason>`).
- [ ] For a build with voice, the automatic test caller played the voice run or the log gives the reason (`No test caller: <reason>`).
- [ ] The log has the line `Health check, with the first calls: <n> RED`; its findings are rows of the Defects tab.
- [ ] The user was not asked to test by phone before 80% (the first call is not a test), and never had to ask for the tests.
- [ ] Every keypad case was played by a live tester on the current build, and none is a Fail.
- [ ] Every dialog ran at least once, on phone and on web where the case asks for both.
- [ ] The main dialogs ran by voice. A rate from text runs only is written and said as "text only", never as the agent's success rate.
- [ ] The Fail rate of the last full column is below 15%, with no account-specific patch.
- [ ] The units used are in `build-notes.md`; from about 20 on, the user knows that a card is needed.
- [ ] The user approved the happy paths by their own calls.
- [ ] The findings of the user and the business are new rows.

Next: `nfb-debug` for each Fail and Success B. `nfb-launch` when step 5.4 is Done (95%, keypad cases included: `references/run.md`, §8.3).

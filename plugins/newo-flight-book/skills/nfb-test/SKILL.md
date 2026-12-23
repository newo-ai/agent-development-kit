---
name: nfb-test
description: Steps 5.2-5.3 of the NFB Harness. Turn sample dialogs into test cases, run them on a Newo agent by sandbox chat, by the user's calls or by the AI assessor, and grade each one as Success A, Success B or Fail in the Flight Book. Use when test cases for a Newo agent are written, run, re-run or graded, or when automatic test calls are set up. Offered by the harness itself right after the agent is built. Only for a project run with a Flight Book.
---

# Steps 5.2-5.3: test the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** a built agent that passed its checks, and reviewed sample dialogs.

## Step 5.2: cases

1. Read `references/cases.md` and `../nfb-sheet/references/requirements-and-test-cases-tabs.md`.
2. One row per sample dialog, same ID, the whole dialog in one cell. **User lines bold blue, English in brackets when the agent speaks another language**: colour and check the column with `tools/dialog_cells.py` before you go on. Make the failure criteria concrete.
2a. A case that needs a special condition (outside opening hours, a search that answers nothing, a second call from the same phone) starts column C with it: `Condition: ...; how to set it: ...; how to undo it: ...`.
3. Compare with the list of typical cases. Every requirement has a case.
4. Set the direction: a case where the agent places the call has `(out)` in its ID, on the Sample Dialogs tab too. All others are inbound.

## Step 5.3: runs

0. **Offer the run yourself** as soon as the contract layer is applied, check R passed and the Test Cases tab is filled, with buttons: "Text run now" (recommended first), "AI assessor calls". In the same message settle once who approves the fixes of this run (`references/run.md`, "Before the run"). The user should not have to ask for tests. Do not ask the user for a call yet; a user who wants to call at this point may.
1. Read `references/run.md`. Write the run header when the run starts.
2. Before the run: check that the test data still answers, that a probe event is handled, and which tools the chat has. **Save the two unfinished-session timeouts, set them to 60 s, and restore them when the run ends** (`references/run.md`, §8.2). Without this every case waits up to ten minutes.
3. **Text run first**, by you, in the sandbox chat. Go to voice when its Fail rate is below 15%.
4. Voice run: the AI assessor (the user's own test agent) or the user's calls. Read `references/ai-assessor.md` before you offer it.
   - Read the assessor fields on the Executive Summary. Empty: look for the assessor the user already has, then offer to create one through Knowledge Studio, then write it into the Flight Book.
   - The direction picks the line: an inbound case goes assessor to agent over WebRTC; an SMS or phone-line case by phone; an outbound case is agent to assessor by phone, which is **not available yet**.
   - Before the "yes", say that it is paid, buys a US number, needs a monthly plan for phone runs, and that WebRTC runs are new (first complete call on 23.12.2026).
   - Before **every** run, a `ready` assessor included: say the number of calls and the estimated price, and get a "yes".
4a. **The free units end, and you say so first.** A new account has 50 free units, the assessor's account its own 50. At about 20 calls or units on either one, tests included, tell the user: to go on without a break, attach a card and choose at least Pay As You Go; a monthly plan is cheaper for regular use. **When the caller cannot dial or the agent does not answer, this is your first guess**, on both accounts, before any debugging. Read `references/free-units.md` before the first run.
5. **A Fail: load `nfb-debug` and work on its fix at once, while the caller goes on with the cases below.** Fix ready: let the current call end, stop the caller, apply the fix, retest in the **same cell**, go on. At the end: Fail 15% or more, stay in this column and fix the Fails one by one; below 15%, open the next column for a full regression run. The full order: `references/run.md`, §8.2a.
5a. **At 80% Success A + B, invite the user to call**, happy paths first, then the Fails, while the automatic runs go on (`references/run.md`, §8.4).
6. Grade from the agent's own session record. **Write each case into the Test Cases tab as soon as it ends** (the dialog, the grade, the full session ID). A case that is not in the sheet was not run. Never keep grades for a later batch. Tell the user in one line how the run goes: at the start, at each Fail, about every ten minutes.
7. **Never build your own test caller:** no local web page or browser call with a synthetic microphone, no home-made script. Such a caller sends noise or no silence, the agent hears a caller who never stops talking and stays silent, and the run proves nothing. Voice runs are the user's calls or the AI assessor (`references/ai-assessor.md`).
8. A comparison with the business's live agent follows the live-agent rule of `nfb-harness`.

If the user changes a dialog or a rule between runs, load `nfb-change` before the next run.

## Grades in short

- **Fail:** the lead or the case was lost, wrong information that matters was given, or private data was given without identification. Nothing else is a Fail.
- **Success B:** the result was delivered, but not in the best way.
- **Success A:** the result was delivered in the best way.
- **RETEST:** the script, the test data, the caller or the platform failed, so the run proves nothing.

The full definitions are in the sheet reference. Use them, not this summary, when a case is close.

## Done when

- [ ] The session timeouts have their old values again, read back, and the "to restore" line in the log is closed.
- [ ] Test Cases column B: `tools/dialog_cells.py check` passes (`../nfb-sheet/references/requirements-and-test-cases-tabs.md`, "Column B").
- [ ] Every dialog ran at least once, on phone and on web where the case asks for both.
- [ ] The main dialogs ran by voice. A rate from text runs only is written and said as "text only", never as the agent's success rate.
- [ ] The Fail rate of the last full column is below 15%, with no account-specific patch.
- [ ] The units used on both accounts are in `build-notes.md`; from about 20 on, the user knows that a card is needed.
- [ ] The user approved the happy paths by their own calls.
- [ ] The findings of the user and the business are new rows.

Next: `nfb-debug` for each Fail and Success B. `nfb-launch` when step 5.4 is Done (95%).

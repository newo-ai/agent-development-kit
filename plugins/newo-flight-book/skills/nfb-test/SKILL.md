---
name: nfb-test
description: Steps 5.2-5.3 of the NFB Harness. Turn sample dialogs into test cases, run them on a Newo agent by sandbox chat, by the user's calls or by the AI assessor, and grade each one as Success A, Success B or Fail in the Flight Book. Use when test cases for a Newo agent are written, run, re-run or graded, or when automatic test calls are set up. Offered by the harness itself right after the agent is built. Only for a project run with a Flight Book.
---

# Steps 5.2-5.3: test the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** a built agent that passed its checks, and reviewed sample dialogs.

## Step 5.2: cases

1. Read `references/cases.md` and `../nfb-sheet/references/requirements-and-test-cases-tabs.md`.
2. One row per sample dialog, same ID, the whole dialog in one cell. Make the failure criteria concrete.
3. Compare with the list of typical cases. Every requirement has a case.
4. Set the direction: a case where the agent places the call has `(out)` in its ID, on the Sample Dialogs tab too. All others are inbound.

## Step 5.3: runs

0. **Offer the run yourself** as soon as step 5.1 is done (the contract layer applied, check R passed), in the same message, with buttons: "Text run now" (recommended first), "AI assessor calls", "I will call myself". The user should not have to ask for tests.
1. Read `references/run.md`. Write the run header when the run starts.
2. Before the run: check that the test data still answers, that a probe event is handled, and that the session timeout is right (`references/scripted-voice-runs.md`). If the timeout must change, name it when you offer the run: the "yes" to the run covers it.
3. **Text run first**, by you, in the sandbox chat. Go to voice when it reaches 90% Success A + B.
4. Voice run: the AI assessor (the user's own test agent) or the user's calls. Read `references/ai-assessor.md` before you offer it.
   - Read the assessor fields on the Executive Summary. Empty: look for the assessor the user already has, then offer to create one through Knowledge Studio, then write it into the Flight Book.
   - The direction picks the line: an inbound case goes assessor to agent over WebRTC; an SMS or phone-line case by phone; an outbound case is agent to assessor by phone, which is **not available yet**.
   - Before the "yes", say that it is paid, buys a US number, needs a monthly plan for phone runs, and that WebRTC runs are new (first complete call on 23.12.2026).
   - Before **every** run, a `ready` assessor included: say the number of calls and the estimated price, and get a "yes".
5. While Fail is 15% or more: stop at the first Fail and load `nfb-debug`. Below 15%: run the whole suite, then fix.
6. Grade from the agent's own session record. **Write each case into the Test Cases tab as soon as it ends** (the dialog, the grade, the full session ID), before the next case starts. A case that is not in the sheet was not run. Never keep grades for a later batch.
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

- [ ] Every dialog ran at least once, on phone and on web where the case asks for both.
- [ ] The main dialogs ran by voice. A rate from text runs only is written and said as "text only", never as the agent's success rate.
- [ ] At least 90% of the graded cases are Success A or B, with no account-specific patch.
- [ ] Then, and only then, the user and the business test on their own. Their findings become new rows.

Next: `nfb-debug` for each Fail and Success B. `nfb-launch` when the bar is met and step 5.4 is Done.

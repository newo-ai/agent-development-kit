---
name: nfb-test
description: Steps 5.2-5.3 of the NFB Harness. Turn sample dialogs into test cases, run them on a Newo agent by sandbox chat, by the user's calls or by the AI assessor, and grade each one as Success A, Success B or Fail in the Flight Book. Use when test cases for a Newo agent are written, run, re-run or graded, or when automatic test calls are set up.
---

# Steps 5.2-5.3: test the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** a built agent that passed its checks, and reviewed sample dialogs.

## Step 5.2: cases

1. Read `references/cases.md` and `../nfb-sheet/references/requirements-and-test-cases-tabs.md`.
2. One row per sample dialog, same ID, the whole dialog in one cell. Make the failure criteria concrete.
3. Compare with the list of typical cases. Every requirement has a case.

## Step 5.3: runs

1. Read `references/run.md`. Write the run header when the run starts.
2. Before the run: check that the test data still answers, that a probe event is handled, and that the session timeout is right (`references/scripted-voice-runs.md`).
3. **Text run first**, by you, in the sandbox chat. Go to voice when it reaches 90% Success A + B.
4. Voice run: the user's calls, or the AI assessor if the user chose it (`references/ai-assessor.md`: read it before you offer it. Studio cannot create or start it yet **(planned)**, phone runs need a monthly plan and a US number, and it is paid: say all this first, then get a "yes").
5. While Fail is 15% or more: stop at the first Fail and load `nfb-debug`. Below 15%: run the whole suite, then fix.
6. Grade from the agent's own session record. Write each grade, with the full session ID, before the next call.

If the user changes a dialog or a rule between runs, load `nfb-change` before the next run.

## Grades in short

- **Fail:** the lead or the case was lost, wrong information that matters was given, or private data was given without identification. Nothing else is a Fail.
- **Success B:** the result was delivered, but not in the best way.
- **Success A:** the result was delivered in the best way.
- **RETEST:** the script, the test data, the caller or the platform failed, so the run proves nothing.

The full definitions are in the sheet reference. Use them, not this summary, when a case is close.

## Done when

- [ ] Every dialog ran at least once, on phone and on web where the case asks for both.
- [ ] At least 90% of the graded cases are Success A or B, with no account-specific patch.
- [ ] Then, and only then, the user and the business test on their own. Their findings become new rows.

Next: `nfb-debug` for each Fail and Success B. `nfb-launch` when the bar is met and step 5.4 is Done.

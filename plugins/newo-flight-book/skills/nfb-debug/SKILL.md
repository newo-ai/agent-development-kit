---
name: nfb-debug
description: Step 5.4 of the NFB Harness. Find why a Newo agent said or did something wrong by reading the context the model really had at that turn, name the layer (account, industry pack, core, platform), fix the class of the defect and retest. Use for any Fail or Success B, a wrong answer, a missed or wrong tool call, a loop, silence or a bad transfer of a Newo agent. Only for a project run with a Flight Book.
---

# Step 5.4: analyse and fix

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**The rule:** a bad agent line means a bad context at that turn. Never fix from the transcript alone.

Read `references/debugging-algorithm.md` in full before the first fix of a session. Then, for each defect:

1. **Dump** the real prompt of that turn. Chat and voice have different prompts.
2. **Walk the chain** and stop at the first broken link:
   - 1: the behaviour is in the sample dialogs (R2)
   - 1a: the dialog produced its fields, tools, gates and scenarios
   - 2: the dialog's lines are in the instruction
   - 3: the instruction was in the model's context at that turn
   - 4: it was there, and the model still deviated: size, contradiction or weak form
3. **Set apart** consequences of another defect, and artifacts of the channel or the test caller.
4. **Name the layer** with `references/grade-and-fix.md`. Fix only business data and this account's layer. Send core, industry pack and platform defects to Newo with the session ID. Do not work around them; the one exception is the last step of `references/before-a-core-change.md` (the contract cannot do it, the defect repeats often, the user still insists). **BEFORE YOU CALL IT A CORE DEFECT, ANSWER THE FIVE QUESTIONS** of `references/before-a-core-change.md`.
5. **Write the chain** into the Defects tab before you deploy.
6. **Fix the class**, not the one case. Tell the user in plain words what the fix changes and get a "yes" before you apply it; fixes from one run can share one "yes".
7. **Carry the fix through** with the skill `nfb-change`: documents, contract, greetings, connectors, read-back. Update R3 in the same cells.
8. **Retest** the same case: in the same cell, newest result on top, while the run goes on; in a new run column when you start a new run on a new build (Pack note C16).

## Stop and think again

- Three failed fixes for one case: record it as unresolved with what you tried, and go on.
- Most cases fail: stop patching. Build the as-is / to-be view (G12 in `references/grade-and-fix.md`).
- A case that once passed now fails: suspect drift in R1 or R2 first.

## Done when

- [ ] No open Fail has a cause in this account.
- [ ] The agent is at the target of step 5.4 (see the note in `../nfb-test/references/run.md`).
- [ ] Newo has the list of open core and industry defects, sent with the user's "yes".

Next: back to `nfb-test` for the run, or `nfb-launch`.

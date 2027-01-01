---
name: nfb-debug
description: Step 5.4 of the NFB Harness. Find why a Newo agent said or did something wrong by reading the context the model really had at that turn, name the layer (account, industry pack, core, platform), fix the root cause and the whole class of the defect, never one phrase, and retest. Use for any Fail or Success B, a wrong answer, a missed or wrong tool call, a loop, silence or a bad transfer of a Newo agent. Only for a project run with a Flight Book.
---

# Step 5.4: analyse and fix

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

## FIRST: HAS SOMEBODY SOLVED THIS ALREADY?

**YOU SEE A PROBLEM. BEFORE ANYTHING ELSE ASK: HOW CAN IT BE THAT THIS WAS NOT SOLVED BEFORE, IN ANOTHER AGENT OR ANOTHER INDUSTRY? DO NOT TRY TO CURE IT IN THE CORE. FIRST LOOK HOW THE SAME STEP IS DONE ELSEWHERE. VERY LIKELY THE SOLUTION IS THERE.** Only in the rare case that you really found a new defect do you send a ticket.

**The agent was made from a sample** (`contract/base.json`)? Then the first look is the shortest: `tools/samples.py diff` shows what you changed in the base. The broken step is among it: your change is the first suspect, and the base shows how it worked. It is not: the sample has the defect (`references/mine-or-the-template.md`, "An agent made from a sample").

Do it now, it takes minutes: `references/mine-or-the-template.md`, with the steps of several industries in `../nfb-contract-forge/references/known-steps.md`. **NO COMPARISON WRITTEN DOWN: NO TICKET AND NO CHANGE OF THE CORE.**

## NEVER A PATCH: THE ROOT CAUSE AND THE CLASS

**A FIX THAT NAMES ONE PHRASE, ONE QUESTION OR ONE TEST CASE IS A PATCH.** The next caller says it in other words, and the defect is back. Before you propose a fix, to the user or to yourself, write three lines into the defect's row (the first two under Root cause, the third under Fix):

1. **ROOT CAUSE:** why did the agent's setup allow this? Not which sentence came before it. Ask on: "And why was nothing there to catch it?"
2. **CLASS:** where else can the same happen: other actions, steps, channels, agents? Look at one of them at least, and write what you saw.
3. **GUARANTEE:** what makes the result certain when the model forgets? A gate, a required value, a condition, a value moved into data. **Better wording makes a miss rarer; it is never the guarantee for something that must happen** (a contact saved, a message to the team, a booking, a request).

- A line is empty, or line 3 says only "a clearer sentence" for something that must happen: go back to line 1.
- Neither the contract nor the settings can guarantee it: say so openly, and send it to Newo as a defect of the template with these three lines (`references/before-a-core-change.md`). A better sentence may help until then; it does not close the defect.
- For wording alone (a clumsy line, a question too many) a sentence is the right fix; lines 1 and 2 hold all the same.

## Then find the cause

**The rule:** a bad agent line means a bad context at that turn. Never fix from the transcript alone.

**The agent does not pick up, does not answer, or everything stopped at once?** That is not yet a defect. First guess: the 50 free units of the account are used up and no card is attached. Check it (`../nfb-test/references/free-units.md`, "Calls stopped"). Only when units and card are fine, go on here.

Read `references/what-went-wrong.md` and `references/debugging-algorithm.md` in full before the first fix of a session. Then, for each defect:

0. **Which of three is it?** The contract is wrong; the contract is right and was carried out badly; or nothing went wrong and only the transcript, the test caller or the judge is off. Not every error needs a cure (`references/what-went-wrong.md`).

1. **Dump** the real prompt of that turn. Chat and voice have different prompts. **Then ask it the question:** "Here is your instruction, here is your answer. You should have said X, you said Y. Why? Which words made you do it?" The answer is a quote from the context.
2. **Walk the chain** and stop at the first broken link:
   - 1: the behaviour is in the sample dialogs (R2)
   - 1a: the dialog produced its fields, tools, gates and scenarios
   - 2: the dialog's lines are in the instruction
   - 3: the instruction was in the model's context at that turn
   - 4: it was there, and the model still deviated: size, contradiction or weak form
2a. The contract itself is wrong (links 1a and 2): do not patch the sentence. Run the rows of the broken part of `nfb-contract-forge` again.
3. **Set apart** consequences of another defect, and artifacts of the channel or the test caller.
3a. **Take the solution that exists:** answer a, b or c of `references/mine-or-the-template.md`.
4. **Name the layer** with `references/grade-and-fix.md`. Fix only business data and this account's layer. Send core, industry pack and platform defects to Newo with the session ID. Do not work around them; the one exception is the last step of `references/before-a-core-change.md` (the contract cannot do it, the defect repeats often, the user still insists). **BEFORE YOU CALL IT A CORE DEFECT, ANSWER THE FIVE QUESTIONS** of `references/before-a-core-change.md`.
5. **Write the chain** into the Defects tab before you deploy.
6. **No change of the contract before the fix stands in three places:** a requirement (its ID, new or existing), the line of the sample dialog that shows the right behaviour, and the test case that will prove it (its dialog written with `tools/dialog_cells.py write`, so that the user lines stay bold blue). This holds for a remark from the user's own call too. A fix without a grade of its case in the sheet is not done, whatever the chat says.
6a. **Fix the class**, not the one case, by the three lines above. Say in plain words what the fix changes. A fix of your own test run on a test agent is covered by the creation "yes" (`../nfb-test/references/run.md`, "Before the run", with its limits); any other fix needs a "yes" before you apply it. Collect the fixes and install them together.
6b. **Ask "what text do I remove?" before "what do I add?"** Search the whole layer for a sentence that already covers this or says the opposite, and change that one. Write the size of the layer into `build-notes.md` with each version: a layer that grows with every fix is a warning, not progress.
7. **Carry the fix through** with the skill `nfb-change`: documents, contract, greetings, connectors, read-back. Update R3 in the same cells and write the Contract Design tab again after the install (`tools/contract_tab.py`).
8. **Retest** the same case in the same cell, newest result on top. A new column is only for a full regression run (`../nfb-test/references/run.md`, §8.2a).

## Stop and think again

- **The best is the enemy of the good.** Fix what is critical and what repeats. A nuisance seen once waits and is counted; tell the user gently why (`references/what-went-wrong.md`, "Is it worth a fix?").
- Three failed fixes for one case: record it as unresolved with what you tried, tell the user, and go on. The graded calls in the result cell are the attempts: count them before each new fix.
- Most cases fail: stop patching. Build the as-is / to-be view (G12 in `references/grade-and-fix.md`).
- A case that once passed now fails: suspect drift in R1 or R2 first.

## Done when

- [ ] No open Fail has a cause in this account.
- [ ] An agent made from a sample: every fix of the contract has its line in `contract/base.json`, `tools/samples.py check` has 0 RED, and a defect of the sample itself was passed on to Newo.
- [ ] Every defect has its comparison: where you looked, the text of the same step there, answer a, b or c.
- [ ] Every defect that was fixed has its three lines: root cause, class with one other place that you looked at, guarantee. No fix is made for one phrase.
- [ ] Every fix has its requirement, dialog line, case and grade, and the quote from the context that caused the defect.
- [ ] Nuisances seen once stand in the Defects tab with their count, unfixed.
- [ ] Contract Design shows the last install.
- [ ] The agent is at 95% Success A + B in a full column, and a live tester has played the keypad cases (`../nfb-test/references/run.md`, §8.3).
- [ ] Newo has the list of open core and industry defects, sent with the user's "yes".

Next: back to `nfb-test` for the run, or `nfb-launch`.

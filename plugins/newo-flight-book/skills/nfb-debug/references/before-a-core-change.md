# Before a change to the MUL core

**BEFORE YOU TOUCH THE MUL CORE, PUT ON THE ARCHITECT'S HAT.** The core runs in every agent of every business. A patch there for one agent's symptom can break the others, and it hides the real cause.

## The five questions, in this order

1. **WHAT IS THE WHOLE PICTURE?** First how the call was meant to go, then the detail. Dump the context the model really had at that turn (`debugging-algorithm.md`). Which instruction, tool or order made it act so, and who wrote it there: the account, the pack or the base contract?
2. **IS IT A DEFECT AT ALL?** Some defects exist only in the transcript: a word was too quiet, the transcriber missed it or got it wrong, the test caller behaved as no person would. Check the recording or the log first. Grade such a case as an artifact, not as an agent defect.
3. **IS IT WORTH FIXING?** **NOT FIXING IS A VALID DECISION.** Not every fix makes the whole more stable. A rare, harmless oddity stays, with one line in the Defects tab that says why.
4. **CAN THE CONTRACT OR THE TEMPLATE DO IT?** Try it there first, for the class of the defect and not for the one phrase: a condition on the tool or the step (`enabled_when`), a fact computed when the contract is installed, a gate, a phase, a rule that depends on a tool (`needs_native`), a tool's description, a commit phrase, a block in the layout.
5. **WHY EXACTLY CAN THEY NOT?** Name each mechanism you tried or ruled out, and the reason. Without this list there is no core change.

Example (23.12.2026). An agent with an empty knowledge base said "let me check that" and found nothing. The core was patched twice to answer faster. The cause was one line of the contract: it offered the search tool with nowhere to search. A condition on the tool removed the whole class, and the patches came out again.

## Only the core can do it

A patch of the core inside one account cuts that account off from Newo's updates, so it is the last resort. It is the one exception to "fix the template, not the account". Everyone may use it, partners too, but only after these steps, in this order:

1. **The contract cannot do it.** The five questions above are answered, with the list from question 5.
2. **The user insists: propose to go on testing first.** Say what the core change costs (no more updates from Newo), and offer to watch how often the defect comes back: "It happened in 1 call of 12. Let us run the next cases and see whether it repeats." Count it in the Defects tab.
3. **It repeats often and the user still insists.** Only now, with a "yes" for each step:
   - detach the agent's `naf` project from registry updates (work on its own copy of the version), change the core there, and test the changed path and the paths that share it;
   - send Newo support the ticket (below): the matter, the reasons, what really happens, the result of the change.

A rare defect does not reach step 3: it stays recorded in the Defects tab.

After the change:

- **Write in the Implementation Log and in `build-notes.md`:** the date, the version it was detached from, the files changed, the ticket, and what must happen to return to registry updates.
- When Newo publishes the fix, go back to registry updates and remove the copy.

**The ticket to Newo** (the user approves sending it; no caller data, no keys):

| Part | What it says |
|---|---|
| Situation | what the caller asked, what the agent did, what it should have done |
| Evidence | agent IDN, session ID, template version, the model's context at that turn |
| How often | in how many calls out of how many |
| Why not the contract | each mechanism tried or ruled out, with the reason |
| Who else | general (any agent) or only this business |
| Proposed change | what the core would do, and what it could break |
| What we did now | detached with a local change: the version it was detached from, which files |
| Result of the fix | the retest: how many calls, how many still show the defect, what else changed |

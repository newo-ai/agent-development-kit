# Before a change to the MUL core

**BEFORE YOU TOUCH THE MUL CORE, PUT ON THE ARCHITECT'S HAT.** The core is the shared code of every agent on the Newo template (project `naf`, registry `production_mul`). It runs in every agent of every business, so a patch for one agent's symptom can break the others, and it hides the real cause.

**NO COMPARISON, NO CORE CHANGE AND NO TICKET.** First look how the same step is done in the template and in other industries, and write it down (`mine-or-the-template.md`). Most defects end there, in the contract.

## The five questions, in this order

Write the answers into the defect's row in the Defects tab. The first answer that settles the defect ends the list.

1. **WHAT IS THE WHOLE PICTURE?** First how the call was meant to go, then the detail. Dump the context the model really had at that turn (`debugging-algorithm.md`). Which instruction, tool or order made it act so, and who wrote it there: the account, the industry pack or the base contract?
2. **IS IT A DEFECT AT ALL?** Some defects exist only in the transcript: a word was too quiet, the transcriber missed it or got it wrong, the test caller behaved as no person would. Check the recording or the log first. Only the transcript is wrong: grade what was really said. The test caller caused it: RETEST (`../../nfb-test/references/run.md`, §8.2a).
3. **IS IT WORTH FIXING?** **NOT FIXING IS A VALID DECISION.** Not every fix makes the whole more stable. A rare, harmless oddity stays, with one line in the Defects tab that says why. **Harmful is never an oddity, however rare:** a wrong answer in an emergency, another person's data, a booking, order or payment that is false. It goes to Newo the same day, and the agent does not take real callers until it is solved.
4. **CAN THE CONTRACT OR THE TEMPLATE DO IT?** Try the layers above the core in this order, for the class of the defect and not for the one phrase:
   - **this account:** a setting, the knowledge, or the account's contract layer: a condition on the tool or the step (`enabled_when`), a gate, a phase, a rule that depends on a tool (`needs_native`), a tool's description, a commit phrase, a block in the layout. This is yours to fix. It must remove the cause; a text that only hides a core defect is a workaround (G6 in `grade-and-fix.md`);
   - **the industry pack, then the base contract:** Newo changes these. Send the defect with the change you propose (`grade-and-fix.md`, §8.5).
5. **WHY EXACTLY CAN THEY NOT?** Name each mechanism you tried or ruled out, and the reason. Without this list there is no core change.

Example. An agent with an empty knowledge base says "let me check that" and has nothing to find. Faster code does not help: the contract offers the search tool with nowhere to search. One condition on the tool solves the whole class, without a change to the core.

## Only the core can do it

1. **Send the defect to Newo** (the ticket below), on the user's "yes". Newo's fix in a new template version is the normal way, and for most defects the last step: record the defect, go on with the next cases.
2. **The user does not want to wait: propose to go on testing first**, and count. "It happened in 1 call of 12. Let us run the next cases and see whether it repeats." Write the count in the Defects tab.
3. **It came back in at least two runs, and the user still insists after hearing the price** (next section): change the core in this account. This is the one exception to "Fix the template, not the account". Everyone may use it, partners too. A defect that did not come back stays recorded and waits for Newo.

## Changing the core in this account

Only on the test agent of this Flight Book, or on a staging copy (`../../nfb-change/references/test-copy.md`; there step 1 needs no "yes", because the copy goes back to its saved version). Never on a production account or on the agent that answers the business's real calls (`nfb-harness`, "Rules you never break"). The ADK's rules apply in full: [the core change policy](https://github.com/newo-ai/agent-development-kit/blob/main/docs/04-naf-change-policy.md); the requests are in [the API reference, "Change a skill" and "Publish"](https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md#change-a-skill-last-resort) **(to confirm: not yet run through `newo_request`)**.

1. **Tell the user the price, in plain words, and get the "yes":** this agent stops getting Newo's improvements and fixes until someone moves the change by hand; a mistake in this code can break every call; you will save the present version to go back to it.
2. **Save the way back:** the running version (`GET /api/v3/designer/customer-links?project_idn=naf`: registry, module, version), a download of its files, and an export of the project's attributes. Publishing a version replaces those attributes.
3. **Make the smallest change** on an own copy of that version. When no call is open, publish it: this is what takes the agent off registry updates. Compare the project's attributes with the export, and put lost values back.
4. **Test:** the failed case three times, then all test cases again, by chat and by phone. Write "detached" in the run header: the bar of §8.3 counts only builds without account patches.
5. **It got worse, or the defect is still there:** go back to the saved version, read it back, and tell the user.
6. **Write in the Implementation Log and in `build-notes.md`:** the date, the version it was detached from, the files changed, the ticket, and what must happen to return to registry updates. Update the agent's Version in the Agents tab.
7. **Report it twice**, each text on the user's "yes": the result goes into the ticket to Newo support, and a **NAF change notice** goes to the ADK repository ([issue form](https://github.com/newo-ai/agent-development-kit/issues/new/choose)). The notice is public: no agent IDN, no business name, no caller data.

**When Newo publishes the fix:** tell the user, and on their "yes" return to registry updates. It is a publish like the one above: export the attributes, compare them after it, run the test cases again. Leave the own copy where it is; nothing is deleted.

## The ticket to Newo

For Newo support, sent by the user (ADK skill `draft-support-request`). No keys, no caller data: take names, phones, e-mails and addresses out of the quoted context too.

| Part | What it says |
|---|---|
| Situation | what the caller asked, what the agent did, what it should have done |
| Evidence | agent IDN, session ID, template version, the part of the model's context at that turn that shows the cause |
| How often | in how many calls out of how many, in how many runs |
| Compared with | where the same step exists already (the template, which industries), its text there, and why that solution does not fit |
| Why not a layer above | each mechanism tried or ruled out, with the reason |
| Who else | general (any agent) or only this business |
| Proposed change | what the core would do, and what it could break |
| Only after a change in this account | the version it was detached from, which files, the retest: how many calls, how many still show the defect, what else changed |

---
Where the § references lead (open one only when the step needs it):
- §8.3: `../../nfb-test/references/run.md`

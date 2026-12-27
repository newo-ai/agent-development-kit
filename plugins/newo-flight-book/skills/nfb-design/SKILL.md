---
name: nfb-design
description: Stage 4 of the NFB Harness (steps 4.1-4.3). Run the short phase interview, write build-notes.md and the Requirements tab, write annotated sample dialogs, and derive the Newo agent's contract from them (fields, gates, tools, scenarios, layouts). Use when requirements, sample dialogs or the contract layer of a Newo agent are written, reviewed or changed.
---

# Stage 4: design the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** the phase-1 scope with levels, and the knowledge and test users when they apply.
**Result:** requirements agreed, sample dialogs reviewed, and a contract layer that passes its self-check.

The order is fixed: **requirements (R1) → sample dialogs (R2) → contract layer → scenario blocks (R3)**. Never write the contract first.

## Step 4.1: requirements

1. Read `references/interview.md`. Ask only about phase 1, and only what the site and the materials do not answer.
2. Write `build-notes.md` from the template in `references/build-notes.md`. Change it until the user says "yes".
3. Write the Requirements tab (`references/requirements-and-dialogs.md`). A conflict between sources stays OPEN until the user decides.

## Step 4.2: sample dialogs (the most important step)

The sample dialogs are what the agent is built from and tested against: the fields, gates, tools and scenarios are derived from them, and the test cases copy them. A wrong dialog gives a wrong agent, however good the rest is. Spend the user's attention here.

1. Read `references/method-checklist.md` once for the project, then `references/requirements-and-dialogs.md`.
2. **Walk the user through the main dialogs in the chat first.** Take the two or three most frequent and important ones. Show one at a time, in full, as a plain conversation in the agent's language (agent and caller lines only: no tools, fields, gates or other technical terms), and ask: "Is this how it should go? Say OK, or tell me what to change." Correct it until the user says OK, then show the next. Say once why: "The agent will behave the way these conversations go, so a wrong one here becomes a wrong agent."
3. Write the dialogs in four passes: (a) lines and times, (b) tools, results and fields, (c) gates, (d) scenarios. **Pass (b) needs the agent:** the tools are taken from its installed contract, never invented. Right after the user agreed to the lines (a), get the creation "yes" and create the agent and the test caller (`nfb-build`, rows 1 to 3, and row 9 at once when booking is the main target action: that pack has other tools); then go on with (b). No "yes" yet: write the need in words ("sends the request to the team") and mark the pass as not done.
3a. What no caller hears (a report, a webhook, the first message of an outbound call) goes in as a service row: `../nfb-contract-forge/references/two-sides.md`.
4. The user reviews after (b) and after (d). Link straight to the Sample Dialogs tab, and to the title row when you name one dialog. You check (a) and (c).
5. Ask for data in parts: read `references/collecting-data.md` before you write a greeting or a question.
6. Include the mandatory call-back dialog. Ask the business owner its question first.
7. An SDA dialog (an identified caller) needs the Test Users tab: fill it before the dialog (`../nfb-data/references/test-users-and-mock.md`).

## Step 4.3: contract

**The contract is made with the skill `nfb-contract-forge`.** Load it now. It walks through all dialogs line by line, finds the fewest fields, gates, tools and scenarios that carry them, builds the layer with a script and checks it. Run it again after every later change of a dialog or a requirement.

1. Read `references/contract.md`: the rules behind it. **Before anything is written:** how do the template and other industries do the same small steps (`../nfb-contract-forge/references/known-steps.md`)?
2. Start from the contract the agent already has, never from an empty file. For a new agent this means: it is created before pass (b) of the dialogs, and its installed contract is the base.
3. Reconcile R2 with the fields and gates. Run the self-check from its three angles and write the answers down.
4. The Contract Design tab is filled from the **installed** contract, so for a new agent it is filled in step 5.1, right after the install, not here. If the agent already exists, fill it now.
5. Build R3 with `references/scenario-blocks.md` after the layer is installed, from the live texts and later from a real call.

## Easy to get wrong

- Each required field costs leads: at most three or four besides the phone.
- A value asked only in prose, with no field and no gate, will be skipped.
- Write every question a step asks word for word.
- A gate opens on facts the platform knows, never on the model's judgement.
- Update R2 in the same cells. Never make a second copy of the tab.
- If the agent already exists, a change of R1 or R2 is not finished until `nfb-change` has carried it to the agent.

## Done when

- [ ] The user said "yes" to `build-notes.md` and the requirements.
- [ ] Every line that is not in English has its English translation in brackets.
- [ ] Each phase-1 requirement is covered by at least one dialog.
- [ ] The self-check has no open finding, and `nfb-contract-forge` is done up to row 10: the plan is decided, the layer is built.

Next: `nfb-build`.

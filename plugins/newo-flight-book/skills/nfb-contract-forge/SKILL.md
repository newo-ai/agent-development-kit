---
name: nfb-contract-forge
description: The Contract Forge of the NFB Harness, turns sample dialogs and requirements into the contract of a Newo agent (fields, gates, tools, scenarios) with a mental experiment, line by line over all dialogs, before the first test. With a sample agent as the base, only what a changed dialog asks for is changed. Use when the first contract layer of an agent is made, and again after every change of a sample dialog or a requirement (a dialog added, removed or reworded, a step moved, a webhook or field added), to decide what to add, remove or simplify, or that nothing changes. Only for a project run with a Flight Book.
---

# The Contract Forge: from sample dialogs to a contract that works

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break. The dialogs come from `nfb-sample-dialogs`; a dialog that is missing or wrong is written there.

**THIS IS WHERE AN AGENT IS WON OR LOST.** The user agrees to the dialogs, but callers talk to the contract. A dialog can be right in every line while the contract made from it cannot do it: a field that nothing asks for, a gate nobody can open, one place for two people's data. Find that here, by thinking, before a test finds it.

Work like an experienced architect: understand all dialogs first, then build the **smallest** contract that carries them. You look for the mistakes that repeat. The tests polish the rest.

## When to run it

| What changed | What to do |
|---|---|
| The first dialogs and requirements are approved | The whole order below |
| A dialog was added, removed or reworded, or its steps changed | Rows 1 to 9 (with 1a and 1b) for that dialog, then rows 4 and 5 for **all** dialogs, then 10 to 12 |
| A requirement changed | `references/two-sides.md` first: does a dialog change with it? Then as above |
| A test showed that the contract is wrong (`nfb-debug`) | The rows of the broken part, then 10 to 12 |

## With a base from the library: the short order

**There is a `contract/base.json`** (`tools/samples.py start`, `../nfb-harness/references/samples.md`): a contract that fits its dialogs is here already. You do not forge a new one, you follow the dialogs:

| # | Do |
|---|---|
| S1 | **Put the approved dialogs beside `contract/base/dialogs.md`.** For each dialog one line in `build-notes.md`: as in the base, changed (what exactly), new, or left out. |
| S2 | **As in the base: touch nothing.** |
| S3 | **The facts** of `base.json`: the value into the file, its source into `value_from`. |
| S3a | **A value of the business that you add or change goes into `nouns`, once** (`references/parameters.md`). |
| S4 | **Changed or new: rows 1 to 9 below for that dialog alone.** Find the part that carries it (`pieces` and `functions` in the card), change the smallest thing (row 3a holds here too), and write the line into `changes` of `base.json`: path, because (`SDU-04` or `R-12`), what. Another sample of the same industry does this step already: take the shape from there. |
| S5 | **Left out:** take out its words and switch its tool off. Nothing else may still speak of it. |
| S6 | Rows 4 and 5 once over all dialogs: does the change disturb a dialog that stayed? Then row 8a. |
| S7 | `tools/samples.py check` (0 RED), then `tools/build.py layer`: it writes `contract/install.json` with the layer and its settings. |
| S8 | Row 11. After the install `tools/build.py read` runs all checks; then walk through SDU-01 and every changed dialog in your head, on the installed texts ("The mental experiment" below). |

`plan.json`, `blocks.json` and the comparison table belong to the long way; here they are not needed. **Most dialogs differ?** Then the wrong base was picked, or the requirements were not known: run `samples.py pick` again before you go on.

**No sample for this industry: the whole order below.**

**In both ways** ask each time, in this order: can something be **removed**? Can something existing carry it? Only then: what is added? **"Nothing changes in the contract" is a good result:** write it in `build-notes.md` with the reason and stop. Never add a field, gate, tool or scenario "to be safe".

## The order without a base

The agent exists before you start row 1: its installed contract gives the real tool names. A dialog with an invented tool name cannot be checked.

| # | Do | Read first |
|---|---|---|
| 1 | **Read ALL dialogs and requirements**, then run `contract_forge.py read`: it lists every call, field, question, gate and scenario change, and what already looks wrong. | `references/worksheet.md` |
| 1c | **READY BLOCKS FIRST.** Phone number, name and e-mail, message to the team, transfer, text with a link, a person in crisis, languages, one question at a time: these are not written, they are taken. `tools/blocks.py pick`, then fill in the business facts. Do it before 1a: only what no block covers goes on to the comparison. | `references/blocks.md` |
| 1a | **FIND WHAT EXISTS, BEFORE YOU WRITE.** For each small step of the dialogs (a booking, a text, a phone number, a message to the team, a transfer, the ending) look how the template and other industries do it, and fill the comparison table. A contract starts from what was already learned. **The same for its settings:** each one you take from the template is compared with what the dialogs need (part 2a there). | `references/known-steps.md` |
| 1b | **Languages.** Take the answer from the languages row of the Requirements tab, never from an earlier agent: primary, secondary, multilingual yes or no, each with its source. The dialogs show the same languages. Differences go to the owner before you go on. | `../nfb-design/references/languages.md` |
| 2 | **Fields.** For each value: who says it, what the team does with it, required, asked or optional, the literal question, what a refusal gives. | `references/worksheet.md` |
| 2a | **ONE PARAMETER, ONE PLACE.** A value the business sets (from how many guests, how many minutes, a fee, the team's hours, a link) is generalised into one entry of `nouns`; every step, description, gate, computed field and adapter uses its name. Decide `parameters` in the plan. | `references/parameters.md` |
| 3 | **Actions and gates.** For each action: what must be true before it, what it returns, what the agent says for each result, how the model starts it. Take out every condition the action works without. **For everything that is sent out: which of the two kinds is it, does the same information go out twice, what does a refusal stop?** Tell the user once more, with your recommendation. **The requirements or an example agent send a lead in the middle of the call: explain kindly why the end is better, before you build it** (the reasons and the words are in the file). | `references/worksheet.md`, `references/two-kinds-of-sends.md` |
| 3a | **DECIDE BY STATE, NEVER BY THE WORDS THAT WERE SAID.** No code, no adapter and no gate looks at the wording of the caller or of the agent: no regular expression, no word list, no "ends with", no comparison with a prepared line, in no language. An event or the state decides; where the meaning counts, the model gives it through an argument with fixed values. | `references/decide-by-state.md` |
| 4 | **Count.** Is an action done twice in one call, for another person, order or address? Does a place in the memory get a second value while the first is still needed? | `references/repeating-actions.md` |
| 5 | **Scenarios: the fewest that work.** Start from one. Each further one needs a reason. | `references/scenarios-and-seams.md` |
| 6 | **Seams and silences.** At each line ask: who gives the agent its next turn? At each scenario change: what is carried over, what is said meanwhile? | `references/scenarios-and-seams.md` |
| 7 | **Step texts.** One step for one thing; what must never be skipped stands out. **An e-mail address by voice, or a chat next to the phone: `references/voice-and-chat.md`.** | `references/step-text.md` |
| 8 | **Requirements that no line shows:** reports, webhooks, the first message of an outbound call, time limits. | `references/two-sides.md` |
| 8a | **NO ANALYSIS AFTER THE CALL, unless a requirement asks for it.** A new agent writes no summary, category, statistics or End of Session Report. Is there a requirement in the business's own words? Yes: its number into `build.py start --analysis R-12`. No: leave both settings `False`, and do not offer it. | `references/two-kinds-of-sends.md`, "The analysis after the call" |
| 9 | **Walk through the known pitfalls** with your draft in hand. | `references/pitfalls.md` |
| 10 | **Build the layer** with `tools/build.py layer`: it puts the plan (`contract_forge.py layer`) and the blocks together. Add by hand only what it names. | `references/layer-rules.md` |
| 11 | Tell the user in plain words what changes, and install (`nfb-build`, row 11). On a new test agent an explicit creation "yes" that named this install covers it. Otherwise ask first. | `../nfb-build/references/apply-rules.md` |
| 12 | **`contract_forge.py check` on the installed contract, its texts, its report and the calendar setting. RED: no test run.** Then `walk` SDU-01 and every dialog with a repeated action or a refusal. | `references/worksheet.md`, "Check and walk" |

The passes use the dialogs as they stand in the sheet. A dialog that turns out to be impossible or unnatural is corrected there, in the same cells, and shown to the user: the contract is never bent around a wrong dialog.

## The mental experiment

Take one dialog. Be the platform, not the author. At **every** line answer:

1. What does the agent **know** now, and how did it get here: the caller's words alone, or a tool's argument? On a phone line words alone do not reach the contract.
2. Which text is in front of the model **now**: which scenario, which step? Does it say this very line?
3. Which gate is open, which is closed, and what exactly opens it? Can the caller's most likely other answer (no, "I don't know", a correction, another topic, silence) leave it closed for good?
4. Which tool can the model call here, with which arguments, and what comes back: success, refusal, nothing for ten seconds?
5. **Who speaks next, and why?**

Then the opposite question: what if this field, gate, tool or scenario were not there? If the dialog still works, take it out.

## Easy to get wrong

- **Copying the Gates column.** Gates drawn in a dialog are often too early or invented. Derive each one from "what must be true before this action".
- **A step that is recognised by its sentence.** "The call is over when the agent has said the goodbye line": a new closing, another language or one misheard word, and the line stays open. It is over because nothing is left to ask and the closing was given out: `references/decide-by-state.md`.
- **One shared action, several purposes.** A field that a quote needs must not block a complaint sent with the same tool: use `only_when`.
- **Your own version of a step the template already has.** A phone number, a text with a link, a message to the team, a transfer: take the template's way, and change only what a requirement asks for (`references/known-steps.md`).
- **Two texts of one action that disagree.** The tool says "when all is known", the step says "after the yes": the model follows the one closest to the call. Put them side by side (`references/known-steps.md`, part 4).
- **Replacing the template's steps.** The template's step carries the tool and its commit phrase. Fill its slot; do not write `phases` anew. (A sample brings its own steps with their tools and phrases: there you change the sentence in the step.)
- **A tool that starts in silence.** On a call the agent says what it heard before EVERY tool, one that only notes a value included: "Got it, Dental. One moment, please." A website chat lookup runs before its answer. The routing tool is the one that is forgotten: `references/step-text.md`, "Words before every tool".
- **A whole contract or layer copied from another agent or an older core.** Keys the installed core does not read do nothing (`ignored_layer_keys` in the install report), and the old mistakes come along. Take over what the business requires, through the dialogs; the shape comes from the base, or from the template and the blocks. A sample of the library is the exception: it was made to be copied, for the core it names.
- **A change of the base without a dialog behind it.** It worked; your improvement is not tested. `samples.py check` shows each one.
- **A `[[placeholder|with a second text]]`.** Only `[[setting]]` is filled in; everything else is read to the caller.
- **A day in a dialog, and no calendar in the contract.** The dialog says "Friday", the agent asks for the date. Setting, block and rule: `references/known-steps.md`, "A day or a time".
- **A read-back written for the phone, in an agent that also has a chat.** The step says what happens by voice and what in a chat; a general rule at the top is not enough. And letters are read with one table of all 26: `references/voice-and-chat.md`.
- **"Say so" in a step.** What must be said stands there word for word (`references/step-text.md`).
- **The reactions are lost on the way.** The dialogs congratulate, the contract only asks. Give each its place: `references/step-text.md`, "Reactions".
- **"What is the best number to reach you?" on a phone call.** The number came with the call. Its last four digits and a question for permission: `references/known-steps.md`, "The number the agent already has".
- **The same number in two texts.** "10 guests" in the step, 10 in the computed field, 11 in the adapter: one is changed, the others stay. `references/parameters.md`.
- **A rule under a key the platform does not read.** It installs without an error and does nothing.
- **A fix made of more text.** What holds: a must-ask turned into a gate condition, a rule moved into data, a text removed. More sentences seldom help with counting, completeness, number formats and scenario changes.
- **Green is not proof.** The script compares; it does not think. A green check with an unread dialog is worth nothing.

## Done when

**With a base:** `samples.py check` has 0 RED, every dialog has its line (S1), every change its dialog; of the list below all lines hold except the ready blocks, the comparison table and the plan file.

- [ ] Every moment that a ready block covers comes from the block, with no `<...>` left (`tools/blocks.py check`, 0 RED).
- [ ] The comparison table is filled for every other small step, and for each action "texts agree" stands in `build-notes.md`.
- [ ] Every setting taken from the template was compared with the dialogs.
- [ ] The sound behind the voice fits the industry: `contract/voice.json`, written with the layer, goes into both voice connectors together with it.
- [ ] Languages: the row, the dialogs, the account and both voice connectors agree (`tools/languages_check.py`, 0 RED after the install), and multilingual is off or has its source.
- [ ] Every line of every dialog was walked, and the plan file says `"decided": true` with no `<...>` left.
- [ ] On calls the agent says that it heard the request before a tool. In chats a lookup runs before the reply, and an action starts with its commit phrase. Only an emergency that the template orders first, and a case the owner wants silent, have their reason in the plan.
- [ ] No dialog and no step asks for the number the caller rings from; a call without a number has its own words, with the country code (`tools/caller_number.py`, used by `check`, 0 RED).
- [ ] Every value the business may change stands once in `nouns`, and nowhere written out (`tools/parameters.py`, 0 RED).
- [ ] Nothing decides by the words of a line: `tools/speech_words.py` on the code of the account's own projects, 0 RED, and every condition of the layer holds against the three questions of `references/decide-by-state.md`.
- [ ] Every action done twice in a call has a decision: second, list or message.
- [ ] Every send has its kind, one place where the information goes, and a gate with: does it apply, was it sent already, was it refused.
- [ ] The number of scenarios is written down with the reason for each one after the first.
- [ ] Every row of `references/pitfalls.md` was answered: no, or fixed.
- [ ] Requirements, dialogs, contract and test cases say the same (`references/two-sides.md`).
- [ ] `check` on the installed contract prints 0 RED (or the exception is in the log: `references/worksheet.md`, "Check and walk"); each LOOK has a one-line answer in `build-notes.md`.
- [ ] The Contract Design tab was written from the installed contract (`tools/contract_tab.py`).

Next: `nfb-build`, row 11a for a new agent; `nfb-change` for an existing one.

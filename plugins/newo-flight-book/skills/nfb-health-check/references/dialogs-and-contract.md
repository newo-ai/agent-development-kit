# Part 4: do the dialogs and the contract say the same?

You look and tell. **Nothing is repaired here**, neither a dialog nor the contract: which of the two is right is the owner's decision.

## Are the dialogs well made?

Read them as the caller, against `../../nfb-sample-dialogs/references/writing-dialogs.md`:
- Each frequent reason from part 1 has a dialog, and the template dialogs of the industry are there or were declined (`../../nfb-sample-dialogs/SKILL.md`).
- The way out is there: the caller says no, corrects a value, has a second request, the tool finds nothing or fails.
- On a call the agent says what it heard before a tool, asks one thing at a time, and reads a phone number back. 
- **A web chat in the Requirements:** each dialog of a call that takes a number, an address or an identity check, sends a link, or asks for a person has its `(T)` version, and the contract does what this version says (`../../nfb-sample-dialogs/references/templates-chat.md`, the first table). `tools/book_check.py` finds the missing ones; you read whether they fit.
- Exact values, no placeholders; the English in brackets when the agent speaks another language; a dialog in each second language.
- Tools, fields and gates stand in their rows.

## Does the contract do what they say?

No sample dialogs, or no Flight Book: there is nothing to compare with, and the agent is not from the harness (`after-the-check.md`). Use your time for the frequent reasons of part 1: they are the first dialogs of the new agent. Otherwise:

1. Compare with the script. The files are described in `../../nfb-contract-forge/references/worksheet.md`; the contract, the texts, the report and the layer are the **installed** ones, not files from the project folder.
   0. The project has a `contract/base.json`: `python3 <plugin folder>/tools/samples.py check --dir <project folder>` and `samples.py diff` take the place of steps 1 and 2.
   1. A decided `plan.json` from the build that still fits the dialogs: use it. None: `python3 <plugin folder>/tools/contract_forge.py read dialogs.json --contract contract.json --layer live_layer.json -o plan.json` in the private folder, then decide it by the worksheet, parts 1 to 3: what the **dialogs** ask for. Here the plan is only for comparing: no `layer`, no install.
   2. `python3 <plugin folder>/tools/contract_forge.py check plan.json --contract contract.json --dialogs dialogs.json --texts texts.json --report report.json --layer live_layer.json`, with `--settings settings.json` when a caller names a day or a time. It finds missing tools, fields, gates and questions. A RED line here is a difference to report, not an order to fix.
2. Then think each main dialog through the installed texts, line by line, as the model that has only these texts in front of it (`../../nfb-contract-forge/SKILL.md`). Where would it say something else, ask something more, or act too early?
3. Look at the calls of part 1: what does the agent really do at that place?

Write each difference in one row: the dialog and its line, what the contract does there, what callers hear today, how often it was seen, and which side looks right to you.

## Which side follows the other?

| What you found | Recommend |
|---|---|
| Callers fail there | **the contract follows the dialog**: a fix, by `../../nfb-change/SKILL.md` |
| Callers are fine and the owner is content with the agent as it is | **the papers follow the agent**: write the dialog and the requirement as the agent does it today. The contract stays |
| The agent does more or better than the dialog says | the papers follow the agent |
| The dialog holds a duty (a law, safety, a promise to a partner) and the agent does not do it | the contract follows the dialog, also when nobody complained. Say so at the top of the report |
| Nobody knows which was meant | ask, with the two behaviours as buttons and an example of each |

**An agent of the harness that works and pleases is not rebuilt because a sheet says something else.** But a sheet that says something else is a trap for whoever changes the agent next: one of the two has to follow.

## How to talk about it

Match the person (`../../nfb-harness/references/how-to-ask.md`):
- _The owner of a business:_ only what a caller hears. "In our sample call the agent asks for the name first. In real calls it asks for the day first, and nobody minds. Shall I write it down the way it works?" No word about contracts, gates or layers.
- _A technical person or a partner:_ the row with the dialog line, the scenario and the field, and what changing it touches.

Do not ask point by point. Up to three differences that callers notice, each with your recommendation; the small ones in one sentence: "Nine small differences where the agent works well: I write them into the dialogs. OK?" After the "yes" the dialogs, the requirements and the test cases change together, and the log says why.

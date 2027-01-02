---
name: nfb-change
description: Carry one change through every place of a Newo agent that depends on it, after sample dialogs, requirements, a greeting, a question order, a field, a language, a name or a rule changed. Finds all copies of the old behaviour (contract, greetings, connectors, test cases), changes them together, reads them back and checks each channel. Use after any edit of sample dialogs or requirements on an agent that already exists, and when the user says the agent still does it the old way. Only for a project run with a Flight Book.
---

# Change an agent that already exists

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Read the Implementation Log to the end before step 1** (a long one from its last `Summary` row: `../nfb-sheet/references/project-tabs.md`). Its link is in the agent's `project_attributes_agent_flight_book_url`. Somebody else may have changed the same place since you last looked.

**Why this skill exists:** one behaviour lives in several places. A new greeting in the dialogs and the scenario is not yet the greeting the phone says, and a chat test does not show it.

**The agent runs an older template version?** Read `references/old-agent-update.md` before step 1: what is allowed when it answers real calls, what to look for, and how to tell the user before anything changes.

**The agent was not built on the Flight Book harness** (no Flight Book, or no approved dialogs)? One urgent mistake is repaired here. Everything else: recommend the migration first (`../nfb-health-check/references/after-the-check.md`).

**"Make this agent better", with no named change?** Start with the health check: `../nfb-health-check/SKILL.md`. It ends with the changes to carry out here.

**The agent takes real calls and has a test copy?** Try the change on the copy first, without asking: `references/test-copy.md`. Ask before the live agent.

**NO COPY, NO UPDATE. The change goes to a production account?** First a full copy of it on this computer and its row in the Implementation Log, also for one setting: `../nfb-launch/references/move-to-production.md`, "The day", steps 1 and 2.

## Steps

1. **Write the change in one line:** old behaviour → new behaviour. If it goes against an agreed requirement, ask the user first. **The change repairs a defect?** First: has somebody solved it already (`../nfb-debug/references/mine-or-the-template.md`)?
2. **Make the list of places.** Read `references/impact-map.md` and take every row that fits. Then search for the old text itself: a distinctive piece of the old phrase in all settings (`newo_request` on the attributes with `match`), in the contract layer, in the connectors, and in the sheet. Add each hit to the list.
3. **Save the old values** in `build-notes.md`, for a roll-back.
4. **Change the documents first:** Requirements → every sample dialog that shows the behaviour, not only the one the user named → Test Cases. Same cells, translations included. Test Cases, column C: write with `tools/dialog_cells.py write`, then `check`, or the user lines lose their bold blue and a voice case's link `CLICK HERE TO CALL` plays the old dialog.
5. **Ask the other side, then the contract.** A changed requirement: does a dialog change? A changed dialog: is there a requirement for it? (`../nfb-contract-forge/references/two-sides.md`.) Then load `nfb-contract-forge` and run it for what changed: something may go, something may be simpler, often nothing changes, and then you write that down. **A new requirement changes dialogs, layer and cases in one go, never only the case.** Also: the reconciliation and self-check in `../nfb-design/references/contract.md`, and `../nfb-sample-dialogs/references/collecting-data.md` when the change touches a question or a greeting.
6. **Get the "yes", then change the agent.** Several changes: one list, one "yes", one install. Show the list of places, old → new, in plain words. After the "yes", when no call is open: contract layer, then settings, then connectors. Follow `../nfb-build/references/apply-rules.md`.
6a. After the install `tools/contract_forge.py check` prints 0 RED before the next test. New facts or answers that callers rarely ask for go into the knowledge base, not into the instruction; a change that takes a layout over its limit needs the user's decision first (`../nfb-health-check/references/layouts.md`, "Above the limit").
7. **Read back every place on the list.** Search for the old text again: there must be no hit. A masked value (`***`) cannot be read, so it counts as **not verified** until a call proves it.
8. **Test each channel with a new conversation:** one chat and one phone call, and a call-back if the returning greeting changed. A chat test proves nothing about the phone.
9. **Report** what changed, what you verified and in which channel, and what is not verified yet.

## Easy to get wrong

- The greeting and the first step of the scenario are one conversation. If the greeting asks for something, the first step takes the answer; it does not ask again.
- `reinstall_agent` installs the contract. It does not rebuild the phone copy of the greeting or the opening hours: the account setup does (`../nfb-harness/references/platform-tools.md`, "The account setup").
- A rule that forbids the new behaviour can stay in the persona, the speaking style or another scenario. Search for it too.

## Done when

- [ ] Every place on the list is changed or marked "not affected", with the reason.
- [ ] The old text has no hit in the settings, the layer or the sheet.
- [ ] Each channel that callers use was tested after the change.
- [ ] **The whole Flight Book follows the change:** the Contract Design tab was written again after the install (`tools/contract_tab.py`), its line 2 shows the last install time; the Executive Summary names the newest run; `tools/book_check.py check ... --report ...` has nothing to fix.
- [ ] The user lines of every changed dialog in Test Cases are bold blue: `tools/dialog_cells.py check` passes on the cells read back.
- [ ] The change is in the Implementation Log.

Next: back to the skill you came from, usually `nfb-test`.

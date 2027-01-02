# From the health check to a project

The check ends with a proposal, not with a list. **The first question decides most: was this agent built on the Flight Book harness?**

## Not built on the harness: migrate

**The first and clear recommendation is the migration:** a new Flight Book and a new agent, built from it. An old version is not repaired step by step, and it is not copied to a test account to be repaired there. It has no dialogs that somebody approved, so nobody can say what is right; every fix is a sentence more in a long prompt; and what newer agents have from the start does not reach it.

**How you know it.** One of these is enough:
- There is no Flight Book: no link in `project_attributes_agent_flight_book_url`, and the user knows of none.
- There is no installed contract: an older framework.
- The contract was not made from sample dialogs: the layer replaces the steps of most scenarios with long texts of its own, or the agent runs a private copy of the core.

A Flight Book that was only filled from the finished agent, without approved dialogs, does not count. An agent of the harness that is some versions behind is **not** old in this sense: it gets a refresh.

**The one exception:** the person who made the agent or owns it says, on purpose, that the old version stays. Ask once, with your recommendation first. Then repair, and write into the Implementation Log: `Old version kept: <who, reason>`. "It works well today" is a good reason to take time for the migration, and no reason to leave it out of the report.

**The launch is close, or the agent already takes calls:** give the user the choice in plain words, with your recommendation: go on with the old agent now and migrate next to it, or move the date and launch the new one. The old agent works until the new one is better in the same test cases.

### The path

| # | Step | Where |
|---|---|---|
| 1 | **A new Flight Book.** Its sources: the real conversations of part 1, the requirements and the sources that are in the old agent (facts, rules, routes, numbers, connections), and what the owner adds | `../../nfb-sheet/references/create-and-share.md` |
| 2 | **Sample dialogs** from the real conversations and these requirements, then the dialogs and edge cases of the nearest industry in the template library | `../../nfb-sample-dialogs/SKILL.md` |
| 3 | **The business approves the dialogs.** Nothing is built before that | the same |
| 4 | **The contract** from the approved dialogs, first from the ready blocks and known steps, on a new test agent | `../../nfb-contract-forge/SKILL.md`, `tools/blocks.py` |
| 5 | **The test cases,** one for each dialog, and the old agent's worst calls | `../../nfb-sheet/references/requirements-and-test-cases-tabs.md` |
| 6 | **The first run is the text run:** 10 to 20 callers at the same time, results after minutes, written straight into the run column. Fix, and run what the fix touched | `../../nfb-test/references/run.md`, "All text cases side by side" |
| 7 | **Voice runs on the new test agent.** Compare with the old agent's settings and existing conversations, or replay the cases on its isolated test copy. If a live check is needed, agree the window and get the user's explicit approval for each action that would reach real people or systems before the first call. Ask for the separate "yes" to the cutover. | `../../nfb-test/SKILL.md`, `../../nfb-launch/SKILL.md` |

**Take the content over, not the texts.** Facts, rules, routes, numbers, and what callers really say. Not the old prompt, and **never a whole contract or layer of another agent or an older core:** the new core does not read some of its keys and says so only in the install report (`ignored_layer_keys`), and the old mistakes come with it. A step that worked well is written anew as a dialog, and from the dialog into the contract.

## Built on the harness: repair or refresh

| Project | When | What happens |
|---|---|---|
| **Repair** | the agent does its work; a few clear mistakes, each in one place | the fixes one by one, the worst first: `../../nfb-change/SKILL.md` |
| **Shorten the layouts** | an instruction above its limit (H49), and the agent does its work otherwise | the user says "shorten it", then you do all of it: text that stands twice out, rarely asked knowledge into the knowledge base, shorter steps, on a test copy, with the same cases before and after: `layouts.md` |
| **The caller's own number** | H55 is RED | first see where it comes from: a dialog that asks for it, a step that lists the phone number among the things to collect, the switch `project_attributes_setting_phone_last4_check_enabled` that is off, or only the model in a call. Dialog and contract change together (`../../nfb-contract-forge/references/known-steps.md`, "The number the agent already has"); then one test call with a number and one without |
| **No analysis after the call** | H56 names it | first ask who reads the reports, the summary or the statistics, and whether another system takes them. Nobody: both settings `False`, on a test copy first, read again after every install. Somebody: a row in the Requirements, and it stays |
| **Decide by state** | H57 is RED | each condition on spoken words gets the state, the event or an argument with fixed values instead (`../../nfb-contract-forge/references/decide-by-state.md`). On a test copy, with one case in another wording and one in each further language. The line stands in the template and not in this account: one line to Newo |
| **Parameters into one place** | H54 is RED | each value once into `nouns`, its name everywhere else; the adapter and the FAQ in the same turn. First ask which of two different values is right today. On a test copy, with one case on each side of the limit: `../../nfb-contract-forge/references/parameters.md` |
| **Refresh** | several findings are things that a newer version brings, or that a new install puts right (missing phrases, translations, timings) | update and install again, then the settings that no install fills: `../../nfb-change/references/old-agent-update.md` |
| **Rebuild the contract** | every fix breaks another place; scenario texts that stay far above the limit after shortening (H16, H49); callers want something else than it was built for | the contract anew from the dialogs, in the same Flight Book: `../../nfb-contract-forge/SKILL.md`. Long texts come from fixes that were added at the end: split the scenario, let the answer of a tool stand at the tool, and take out what is said twice |

The smallest one that solves what callers notice.

**Always:** something is urgent (a wrong number, a promise that nobody keeps, a caller who gets another's data): that fix goes first, alone, also on an old agent.

## The proposal

At most ten lines, in the user's language:

> **I recommend: a new agent on the Flight Book harness, and the old one works until the new one is better.** The present one was built in an older way: it has no approved sample dialogs, and 6 of its 9 mistakes come from that. **Steps:** 1. I write the sample dialogs from your real calls; 2. you read and approve them; 3. I build and test the new agent; 4. you call it; 5. your "yes" to the change. **Your time:** about an hour, most of it for the dialogs. **Now, on the old agent:** the wrong transfer number, today. **Instead you could:** keep the old agent and repair these mistakes one by one; new ones will follow.

One question at the end, with the recommended project first. After the "yes": the plan rows and the log in the Flight Book, then the first step. The numbers of part 1 are the "before": repeat part 1 two to four weeks after the change, and compare.

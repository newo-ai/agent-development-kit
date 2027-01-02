# The samples: whole, working agents as the base of a new one

A new agent is not written from an empty page. `tools/library/` holds whole agents, without the name of any business: the sample dialogs, the contract that fits exactly these dialogs, the settings, and a card that says what the agent is good for. One of them is the base of the new agent. Its dialogs are changed to what this business needs, and the contract changes only where a dialog changed.

| Industry | Samples |
|---|---|
| Restaurant | `restaurant/tables-with-fallbacks` (**the usual one:** the agent books on the restaurant's reservation page on Google or in its booking system, and has a link, the team or a message when that fails), `restaurant/tables-in-system` (the agent finds, books, moves and cancels in the system itself), `restaurant/tables-by-link` (the agent only texts a link to the booking page) |
| Phone menu with answers (IVR support) | `ivr-support/routing-with-answers` |
| Interview (admissions, a first talk with an applicant) | `interview/fixed-questions`: a fixed list of questions, one at a time; the candidate decides when to go on. What to ask the owner first: `../../nfb-discovery/references/interview.md` |

`python3 tools/samples.py list` shows what is there today. **No sample for the industry: the normal way,** with the common support template, the template dialogs and the ready blocks. Say so in `build-notes.md`; never bend a sample of another industry.

## You choose, never the user

**DO NOT SHOW THE USER A LIST OF SAMPLES.** They know their business, not our agents. Ask about the business, and choose yourself.

1. **Step 1.5:** `samples.py questions <industry>` names the few facts that decide, the heaviest first. Most answers stand on the website or came up in the talk: take them from there and ask only what is left, one question per message.
2. Write them into `contract/requirements.json`:
   `{"industry": "restaurant", "functions": {"table_booking": "link", "large_party": "message"}}`
3. `samples.py pick contract/requirements.json` names **one** base, why it fits, and what has to change in it.
4. Tell the user in one sentence what they get, in words of their business: "Your agent will text guests the link to your booking page and help them finish there; I start from a restaurant agent that works this way." This is information, not a question.
5. `samples.py start <sample> --why "<that sentence>"`, once the agent exists.

A low fit is no reason to ask. The closest base is still better than an empty page; what differs is written anew.

## The dialogs first, then the contract

| # | Do | Where |
|---|---|---|
| 1 | The base's dialogs are the **first draft**: `contract/base/dialogs.md`. Put the business's own calls, words, facts and rules into them. Take out what the business does not have, add what its real calls show. | `nfb-sample-dialogs` |
| 2 | The user approves them, as always. | `nfb-sample-dialogs` |
| 3 | **The facts:** `contract/base.json` lists the places that belong to a business (the size of a large party, the address said aloud). Write the value into the file, and where it comes from into `value_from`. | `nfb-contract-forge` |
| 4 | **A dialog that is as in the base: nothing changes in the contract.** A dialog that differs: change exactly the part that carries it, with one line in `changes`: `{"path": "native_tools.send_link", "because": "SDU-04", "what": "asks for the e-mail as well"}`. | `nfb-contract-forge` |
| 5 | `samples.py check`: 0 RED before every install. `samples.py diff` shows all differences with their reasons. | `nfb-build` |

**A web chat?** `tables-in-system` and `tables-by-link` have both sides: their `(T)` dialogs and the chat side of the layer. With a web chat in the Requirements keep them, set `project_attributes_setting_scenario_channel_versions_enabled` to `True`, and change them like the rest. Without one leave the `(T)` dialogs out and write `False`; the chat side in the layer then does nothing. **`tables-with-fallbacks` is for calls only so far;** a restaurant that needs a web chat in the first phase takes one of the other two. **The interview is for calls only,** and a chat form of it does not exist: it lives from the pauses. **The phone menu has no chat side:** nobody can be connected in a chat, so there the agent answers and takes requests. Write it by `voice-and-chat.md`, part 2, with the dialogs of `templates-chat.md`.

**A difference without a dialog or a requirement behind it is a mistake.** "It seemed better" is no reason: the base works, and every free change takes away some of that.

## What is in a sample

| File | What it is |
|---|---|
| `sample.json` | the card: what it is good for and what not, its functions, its version, the core it needs, the facts to fill in, which dialog shows which function |
| `dialogs.md` | the dialogs with the tool calls and results |
| `contract/layer.json` | the account layer over the support template |
| `contract/settings.json` | the settings that go with it; `<...>` is filled in |
| `contract/routing_directory.json` | for a phone menu: departments, questions, rules |
| `contract/industry.json` | only for a sample with a whole contract of its own (the interview): it takes the place of the industry contract, and the layer stays empty. Change the words here, with a reason in `changes`, as in a layer: `industry.native_tools...` |
| `contract/project_settings.json` | in the project, when the connection has settings of its own (the questions of an interview): they travel inside its ZIP, so run `samples.py connect` again after every change |
| `voice` in the card, `contract/voice.json` in the project | the quiet sound of this industry, for both voice connectors |

**Connections:** `tools/library/connections/` holds the systems that a sample can talk to, each with a simulator. The interview does not work without its own, `interview-plan`: it holds the questions, measures the pauses and keeps the report. `samples.py connections` lists them and what is proven, `samples.py connect <name>` writes the project as a ZIP and its settings into the project folder; the steps stand in its `README.md`. The contract is the same on the simulator and on the real system: only the mode changes.

In the project, `contract/base/` keeps the sample as it was. **Never edit it:** it shows later whether a defect came with the base or with your change (`../../nfb-debug/references/mine-or-the-template.md`).

## Words before every tool

The rule that every sample keeps: the agent says that it heard the request, and only then calls a tool, in the same turn. That is why the samples have no silent tool that only notes a value: the values travel as arguments of the action itself. The one that saves another phone number says "Thank you." first. `samples.py check` looks for it in the contract and in the dialogs, the health check again in the installed agent (H44). Keep it in everything you add.

**One kind of tool stays silent, because its purpose is to wait:** `check_pause` of the interview. The person has just stopped speaking, nobody waits for the agent, and a word would take the pause away from them. The check lets a tool pass only when its `behavior` is `BLOCKING` and its `commit.silent` says in a sentence why. A lookup, a booking or a note never belongs there.

## Short instructions

The short layout is the standard of every sample, and what you add keeps it short: a booking up to 13,000 characters, questions up to 10,000, a phone menu up to 6,000. What this business says often goes into its facts; what callers rarely ask goes into the knowledge base. `tables-in-system` and `tables-by-link` are not shortened yet: do it while you adapt them, before the first test (`../../nfb-health-check/references/layouts.md`).

**`tables-with-fallbacks` is shortened already** and stays as it is. The start holds the first request, the questions and the way to a person, with under 5,000 characters of steps; the booking, a reservation they have, the page and the large groups are scenarios of their own. With everything around the steps the start is about 12,000 characters. Keep it there with the facts: `business_context` up to 1,500 characters, the menu and the long answers in the knowledge base.

**Two settings of it decide every transfer.** One transfer phone for everything: leave the list `setting_transfer_call_phone_numbers` empty, so that the platform takes the working-hours phone by rule; with a list a second model chooses, and it may choose none. The phone for closed hours stays empty too, unless somebody really answers there.

## Versions

- A sample has a version, and the installed contract names it. `samples.py update` says whether the library has a newer one.
- **Nothing changes by itself.** An agent with real callers stays as it is. Recommend the newer version when it repairs something that this agent's tests or calls showed, and bring it in with `nfb-change`: the same changes on the new base, then the cases again.
- `"status": "first version"` in a card means: made from agents that work, and not yet played as a whole in this form. Test it like any new agent, and never tell the user a success rate that is not in the card.
- **A defect of the sample itself** helps nobody when it is repaired in one project only. Write it under "For Newo" in `build-notes.md`, in neutral words: which sample, which dialog, what the caller said, what happened.

The samples may be used and changed for agents on the Newo platform: `tools/library/LICENSE`. An agent for another platform, or a product made from the samples, is not covered.

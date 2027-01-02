# Layouts: how long is the instruction, what is in it, what is missing?

The model does not read "the contract". For each scenario it reads one instruction, put together from a list of blocks: who the agent is, its style, the text of the scenario, facts about the business, hours, calendar, the rules for every turn. This list is the **layout**. An agent has several: one for a menu, one for questions, one for a booking. Each is checked by itself.

**Too long, and rules in the middle get lost,** each turn costs more, and two places start to contradict each other. **Too short, and the agent asks for the date, guesses the hours or has nothing to answer with.** So both are checked: H49 the length, H50 what is too much, H51 what is missing.

## How long

Characters of the instruction, without the descriptions of the tools (the tool names those beside it).

| Kind of scenario | Good up to | Limit |
|---|---|---|
| A phone menu, a fixed script | 6,000 | 6,000 |
| Questions and messages to the team | 10,000 | 12,000 |
| A booking, an order, a form to fill in | 13,000 | 15,000 |

**The short layout is the default.** A new agent, and every sample, is built below the limit from the start. Above it nothing is blocked, but nobody goes on in silence either: the user confirms it (next section).

**What one block may take,** so that the sum fits:

| Block | Booking | Questions |
|---|---|---|
| The fixed texts of the template: role, about yourself, every turn | 2,100 | 2,100 |
| `speaking_style`, reactions included | 1,000 | 1,000 |
| `business_brief`, two or three sentences | 400 | 400 |
| `scenario_text` | 6,000 | 3,500 |
| `business_context`: address, contacts, payment, house rules, products and services in one line each | 1,500 | 2,500 |
| `faq`: what callers ask most, about ten | 1,000 | 1,500 |
| `working_schedule`, `open_now` | 700 | 700 |
| `calendar` | 2,000 | none, unless a day is agreed |

## Above the limit: the user decides, knowingly

It is a LOOK and not a RED, and **it always becomes a question to the user**, with what it means and what you would do. Ask in the report of a health check; in a build before the first test; after a change before the install that takes a layout over its limit.

> "Mia's instruction for bookings is not in good shape now: about 33,000 characters, good is up to 13,000, at most 15,000. With so much text the agent is less stable: it forgets a rule now and then, and each call can go a little differently. **I recommend that I shorten it:** the answers about parking, the dress code and private events are rarely asked and move into the knowledge base, where she looks them up (about 6,000 less); the questions and answers stand there twice, once is enough (about 4,000 less); the steps of the booking get shorter without losing a rule (about 9,000 less). I do it on a test copy first and play the same cases again."
> Buttons: **Shorten it** (recommended) · Keep it long for now

- Say the numbers of this agent, and **two to four concrete things that go, with what each saves**. "We could optimize it" is no offer.
- **Where rarely asked knowledge goes:** up to 30 pages into the agent's own knowledge base (AKB), more into the search of Knowledge Studio (`../../nfb-data/SKILL.md`). In the instruction stays what callers ask in most calls.
- "Shorten it" is the "yes" for the whole list: go on with "How to do it" below, to the end, and report the lengths before and after. A live agent needs its own "yes" for the install, after the test copy passed.
- **"Keep it long"** is respected. Write it into the Implementation Log: `Long layout kept: <scenario> <characters>, <who>, <reason>`. Do not ask again until the scenario grew by more than 1,000 characters, the harness has a new version of its sample, or a test fails because a rule was not followed: then this is the first suspect, and you say so.
- The user is not there (a run by itself): do not decide for them. A build goes on with the short form; an existing agent stays as it is, and the question stands in the report.

## What must be in it

| Block | Booking | Questions | Menu | Without it |
|---|---|---|---|---|
| **A layout at all** (`scenario_layouts`) | RED | RED | RED | the whole old instruction goes to the model, several times as long and without its calendar. Forgotten most often for a scenario that the layer adds |
| `role`, `turn_rules` | RED | RED | RED | the agent does not know who it is; long answers, "done" before it is done |
| `speaking_style` (or the short one) | LOOK | LOOK | LOOK | it sounds like another person after a change of scenario |
| `anti_jailbreak` | LOOK | LOOK | no | "are you a robot?" gets an evasive answer |
| `scenario_text` | RED | RED | no | none of the steps reaches the model |
| `calendar`, and the setting that computes it | RED when a day is agreed | no | no | "which date is that?", or a wrong date |
| `working_schedule` | RED when a day is agreed | LOOK when no layout has it | only when the route depends on it | a table at midnight; "when are you open?" stays open |
| `open_now` | LOOK when a step depends on it | the same | the same | a promise to call back "in a minute" on a Sunday |
| Facts or a search | LOOK | RED when there is neither, nor a brief | no | a guess |

A block that is in the list and comes to the model **empty** is as bad as a missing one; only the real instruction shows that. So is a setting without a value inside a sentence ("Speak  by default").

## What is usually too much

In this order; the first three cost nothing in quality.

1. **The same text twice.** Most often the questions and answers: the block `faq`, and once more at the end of `business_context`. After an edit the two even differ until the next install.
2. **Headings with "null",** a brief that repeats the description, services of another line of business.
3. **Facts nobody asks in this scenario.** A menu needs no FAQ and no calendar; a closing needs no list of products.
4. **Knowledge in the instruction.** More than about ten answers, a price list, a menu, long rules: into the knowledge base. Before you take them out, prove with five real questions that the search finds them, and that the agent has words while it searches.
5. **Orders inside the FAQ** ("speak Spanish when ..."): a rule belongs in the scenario or the style, once (H24).
6. **The scenario text.** Cut last and with care: this is the tested behaviour. Remove what the template already says for every turn, a case that no dialog has, the third example of the same thing, a rule that a gate already enforces. Two goals in one scenario: split it (`../../nfb-contract-forge/references/scenarios-and-seams.md`).

**Never cut** to reach a number: an emergency rule, the words before a tool, a read-back of a value, a ready sentence that the owner approved, the answer for the case that the system did not book.

## How to do it

1. Read what the model really got: one test call through every scenario, then `newo_request` `GET /api/v1/analytics/logs` with `log_types=operation`, `message=update_session`, `per=1`, `from_datetime`, `to_datetime` around the moment in which the scenario ran, `max_chars` 200000. Save each answer into the private folder. Only your own test calls: an instruction can hold what the agent knows about a caller. Nothing comes back (a text chat, or a call that is too old): make a new test call.
2. `python3 <plugin folder>/tools/layout_check.py settings.json --instructions sent/*.json`. The health check takes the same files with `--instructions`. Without them the length is an estimate from the settings, and the line says which blocks are not counted.
3. Ask the user ("Above the limit"). More than one scenario: a small table with scenario, length, limit, what goes and what it saves. One "yes" for the whole list.
4. Steps 1 to 3 of the list above, install, measure again. Then the knowledge, then the scenario text, each with its own retest: **the cases of this scenario side by side, and one call.** A shorter text that fails a case that passed before goes back.
5. Write the new lengths into `build-notes.md` with the version, and into Scenario Blocks and Contract Design (section Layouts). A layout that grows with every fix is a warning.

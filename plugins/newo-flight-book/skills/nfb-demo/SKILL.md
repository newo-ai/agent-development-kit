---
name: nfb-demo
description: The short path of the NFB Harness for a demo agent. Builds a simple agent that the user can call after 5 to 10 minutes, with almost no questions - you decide everything from the website and Google, answer from a short FAQ, take messages, ask soft qualifying questions and lead to one link; a restaurant's demo books tables in a simulator. Use when the user chose the first of the three ways (the demo), or asks for a demo, a quick or simple agent, an agent for an event or a booth, or wants as few questions as possible. Not for an agent that takes a business's real calls.
---

# Demo agent: 5 to 10 minutes, almost no questions

If `nfb-harness` is not loaded in this session, load it first: its rules hold here too. This skill replaces stages 1 to 5 for a demo. Where a stage skill asks the user something, here **you decide**, write the decision down and go on.

**Result:** the user has a phone number and talks to an agent that greets for the business, answers about products, services and prices, asks a friendly question back, leads to one link or takes a message. **A restaurant's demo also books:** it finds free tables, books, moves and cancels in a simulator, so that the user hears how it works; nothing reaches the restaurant. It is a demonstration, not the finished product.

## What the user is asked

**Nothing more.** The website and the choice of this way (`../nfb-discovery/references/first-question.md`) are all you need: the choice is the "yes" to the new account with its number, the terms, the tests and the fixes. After the sign-ins (`../nfb-harness/references/housekeeping.md`) say in one line what comes, as information, and start in the same turn:

> "I am building **Mia** for Harbor Grill, with a US number. She answers questions about the menu, the hours and the place, and books tables in a pretend reservation book. Messages go only to your e-mail. **In 5 to 10 minutes you can call her.**"

The user came here without that choice, for example with "make me a quick demo": the message of `first-question.md` comes first, with the links to both documents, and its "yes". "I approve everything" said about your ideas is not that "yes". An agent of this business that exists stays as it is; the user wants to change exactly that one: this is no demo, go on with "Find the current stage" in `nfb-harness`.

**The end of each message.** The line with stage and step belongs to the long path. In a demo end with one short line instead: what you do now and about how many minutes are left.

Do not ask about: call reasons, phases, levels, NDA, transcripts, materials, working group, hours, voice, transfers, reports, test cases, the test caller. The user gives something by themselves (a script, a tone, a joke, a list of questions): take it, it wins over your own idea.

## Steps

| # | Do | Time |
|---|---|---|
| 1 | Knowledge Studio answers (`../nfb-harness/references/housekeeping.md`). **Google Sheets does not hold up a demo:** without it keep `session-log.md`, and offer the Flight Book after the first call. | |
| 2 | Read the website and the Google listing: at most 8 pages (home, services or menu, prices, FAQ, contact, booking). Decide everything in the table "You decide" (`references/recipe.md`). | 1 to 2 min |
| 3 | `create_agent` with your facts and the greeting. While it works (2 to 4 minutes): write the FAQ and four sample dialogs, and create the Flight Book. Name the account `<business> - demo [DEMO]` (`../nfb-harness/references/roles.md`). | 3 min |
| 4 | Write the settings of the recipe in one go, with the sound of the industry, run the account setup, read back. **A restaurant:** the sample and the simulator instead of the sales layer (recipe, part 6). | 2 min |
| 5 | Test it yourself, by text: the four checks of the recipe. Fix what fails, once. | 2 min |
| 6 | Give the user the phone number, two things to say, the link to the Flight Book, and one line with the card (`../nfb-build/references/payment-methods.md`). | |

The times come from Newo's own test without a simulator (recipe, part 5); your client, the website and the simulator can make it longer. Later than ten minutes: tell the user before, with a new time.

## The hand-over message

> "**<Agent name>** is ready: call **+1 …**. Try «How much is …?» and «I would like to leave a message».
> It knows only what is on your site, and it does not book, transfer or look anything up yet. _(A restaurant: "Try «A table for two on Friday at seven», then call again and move it. The reservation book is pretend: nothing reaches your restaurant.")_ <One honest line when something does not work, for example: "It cannot text the link, so it names your website.">
> What I decided for you is in the Flight Book: <link>. Tell me what to change."

Then collect the user's remarks from their call, fix them together, and check them yourself before you ask for the next call. A demo has no 80% bar: the user may call as soon as the four checks pass.

## The Flight Book of a demo

The same sheet from the same template, honest and short. The quickest way is one copy of the template file with the Drive connector (name and link: `../nfb-sheet/references/create-and-share.md`, its line "The project sheet"); you do not need the other sheet references for a demo. Never invent content to fill a tab.

| Tab | Content |
|---|---|
| Executive Summary | `Agent type` starts with the word **Demo** (`Demo receptionist`): `tools/book_check.py` then asks for the demo's tabs only |
| Implementation Plan | 1.1, 4.1, 4.2, 5.1, 5.2 and 5.3 with their real status; every other step `Not needed` |
| Requirements | your decisions, one row each, Source `my decision, from <page>`, Status `Agreed` after the user's choice of this way, else `OPEN` |
| Sample Dialogs | four dialogs, one for each check: a price question that ends at the link, a message for the team, a question the agent cannot answer, the opening hours. Empty the template's example text, columns I and J included |
| Test Cases | the four checks, each with its result cell (a chat: `No recording · <session ID>`) |
| Agents, Implementation Log | as always; in the log one line `No test caller: demo` |
| the rest | stay as in the template |

## Limits, said out loud

- **Never on the business's real line.** A demo has only four checks, no transfers and no approval for real callers. The user wants to forward real calls to it: that is the real path (below).
- **At an event or a booth the visitors are real people.** Before it, get the user's "yes" to that, put "this is a demo" into the greeting (then the account setup), and say how many free units are left: when they run out, the agent stops answering unless a card is attached.
- It never promises what it cannot do: no booked appointment, no discount, no availability. **A demo with the simulator tells callers that a table is booked, and none is:** so it is for the user and the people they show it to, never for guests.
- Health, legal and money questions: it gives no advice and takes a message.
- Reports and messages go only to the user (`../nfb-build/references/settings.md`, §6.6), never to the business's public address or phone.
- The business belongs to somebody else (a partner shows a prospect a demo): say so in the log, use only what is public, and never call yourself the business in anything you publish.

## From the demo to the real agent

When the user likes it, offer it once: "Shall we make it a real one? Either I do it alone, in one to two hours, or we go through it together, in about three." **Alone:** `nfb-auto`, **together:** `nfb-discovery`, with the **same** agent and the same Flight Book; its name changes from `[DEMO]` to `[STAGE]`: the steps marked `Not needed` become `Not started`; 4.1 to 5.3 go back to `In progress`, because the demo's short version does not finish them; test mode goes on again (`../nfb-build/references/settings.md`, §6.6) before you add booking, transfers or texts; `Agent type` loses the word Demo, step 5.1a comes at once (the payment methods, `../nfb-build/references/payment-methods.md`), your decisions in Requirements become questions to confirm (together) or stay decisions of yours (alone), and the test cases get their automatic calls (`../nfb-test/references/test-caller.md`).

## Done when

- [ ] The user has the number and the four checks passed, or you said which one did not.
- [ ] No setting or voice connector holds the business's own phone number or e-mail as a target, read after the account setup; or you told the user that you could not check the connectors.
- [ ] The Flight Book (or `session-log.md`) shows what you decided and what the agent cannot do.

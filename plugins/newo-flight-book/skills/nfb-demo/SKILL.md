---
name: nfb-demo
description: The short path of the NFB Harness for a demo agent. Builds a simple receptionist that the user can call after about ten minutes, with almost no questions - you decide everything from the website and Google, answer from a short FAQ, take messages, ask soft qualifying questions and lead to one link. Use when the user chose the demo, or asks for a demo, a quick or simple agent, an agent for an event or a booth, or wants as few questions as possible. Not for an agent that takes a business's real calls.
---

# Demo agent: about ten minutes, almost no questions

If `nfb-harness` is not loaded in this session, load it first: its rules hold here too. This skill replaces stages 1 to 5 for a demo. Where a stage skill asks the user something, here **you decide**, write the decision down and go on.

**Result:** the user has a phone number and talks to an agent that greets for the business, answers about products, services and prices, asks a friendly question back, leads to one link or takes a message. It is an answering machine that sells softly, not the finished product.

## What the user is asked

Two things, no more:
1. **The website** (or the Google Maps page, or two sentences about the business), when they did not give it.
2. **One "yes" to the creation**, because it makes a real Newo account with a phone number and accepts Newo's terms. Everything else goes into the same message as your decisions, not as questions:

> "I will create your demo agent **<agent name>** for <business>, with a <country> phone number. It answers questions about <three topics>, takes messages, and leads callers to <the link: book a visit>. I set it up, test it and fix what fails; messages go only to your e-mail. This makes a new Newo account and accepts Newo's [Terms of Service](https://newo.ai/terms-of-service) and [Privacy Policy](https://newo.ai/privacy-policy); the first 50 units are free (a call of up to 3 minutes is one unit). In about ten minutes you can call it. Create it?"
> Buttons: **Yes, create it** · Change something first

Skip the message only when the user has already said "yes" in this chat to exactly this: the new account, the number and the terms. "I approve everything" said about your ideas is not that "yes": the message above was never shown.

**Before this message** check `../nfb-harness/references/which-agent.md`. The business already has an agent and the user has not said "new": that question comes first, on its own, with the new agent recommended. The older one is only read. The user chooses the older one: that is a change of an existing agent, not a demo; leave this skill and go on with "Find the current stage" in `nfb-harness`.

**The end of each message.** The line with stage and step belongs to the long path. In a demo end with one short line instead: what you do now and about how many minutes are left.

Do not ask about: call reasons, phases, levels, NDA, transcripts, materials, working group, hours, voice, transfers, reports, test cases, the test caller. The user gives something by themselves (a script, a tone, a joke, a list of questions): take it, it wins over your own idea.

## Steps

| # | Do | Time |
|---|---|---|
| 1 | Send the first question or start at once with the website. Knowledge Studio must be connected (`../nfb-discovery/references/connectors.md`). **Google Sheets does not hold up a demo:** without it keep `session-log.md`, and offer the Flight Book after the first call. | 1 min |
| 2 | Read the website and the Google listing: at most 8 pages (home, services or products, prices, FAQ, contact, booking). Decide everything in the table "You decide" (`references/recipe.md`). | 2 min |
| 3 | Send the creation message above and get the "yes". | |
| 4 | `create_agent` with your facts and the greeting. While it works (2 to 4 minutes): write the FAQ and four sample dialogs, and create the Flight Book. | 3 min |
| 5 | Write the settings of the recipe in one go, run the account setup, read back. | 2 min |
| 6 | Test it yourself, by text: the four checks of the recipe. Fix what fails, once. | 2 min |
| 7 | Give the user the phone number, two things to say, and the link to the Flight Book. | |

The times come from Newo's own test (recipe, part 5); your client and the website can make it longer. Say "about ten minutes", and tell the user when it takes longer.

## The hand-over message

> "**<Agent name>** is ready: call **+1 …**. Try «How much is …?» and «I would like to leave a message».
> It knows only what is on your site, and it does not book, transfer or look anything up yet. <One honest line when something does not work, for example: "It cannot text the link, so it names your website.">
> What I decided for you is in the Flight Book: <link>. Tell me what to change."

Then collect the user's remarks from their call, fix them together, and check them yourself before you ask for the next call. A demo has no 80% bar: the user may call as soon as the four checks pass.

## The Flight Book of a demo

The same sheet from the same template, honest and short. The quickest way is one copy of the template file with the Drive connector (name and link: `../nfb-sheet/references/create-and-share.md`, its line "The project sheet"); you do not need the other sheet references for a demo. Never invent content to fill a tab.

| Tab | Content |
|---|---|
| Executive Summary | `Agent type` starts with the word **Demo** (`Demo receptionist`): `tools/book_check.py` then asks for the demo's tabs only |
| Implementation Plan | 1.1, 4.1, 4.2, 5.1, 5.2 and 5.3 with their real status; every other step `Not needed` |
| Requirements | your decisions, one row each, Source `my decision, from <page>`, Status `Agreed` only after the user's "yes" to the creation message, else `OPEN` |
| Sample Dialogs | four dialogs, one for each check: a price question that ends at the link, a message for the team, a question the agent cannot answer, the opening hours. Empty the template's example text, columns I and J included |
| Test Cases | the four checks, each with its result cell (a chat: `No recording · <session ID>`) |
| Agents, Implementation Log | as always; in the log one line `No test caller: demo` |
| the rest | stay as in the template |

## Limits, said out loud

- **Never on the business's real line.** A demo has only four checks, no transfers and no approval for real callers. The user wants to forward real calls to it: that is the real path (below).
- **At an event or a booth the visitors are real people.** Before it, get the user's "yes" to that, put "this is a demo" into the greeting (then the account setup), and say how many free units are left: when they run out, the agent stops answering unless a card is attached.
- It never promises what it cannot do: no booked appointment, no discount, no availability.
- Health, legal and money questions: it gives no advice and takes a message.
- Reports and messages go only to the user (`../nfb-build/references/settings.md`, §6.6), never to the business's public address or phone.
- The business belongs to somebody else (a partner shows a prospect a demo): say so in the log, use only what is public, and never call yourself the business in anything you publish.

## From the demo to the real agent

When the user likes it, offer it once: "Shall we make it a real one? That takes one to two hours of your time: your scenarios, your systems, tests." On a "yes" load `nfb-discovery` and go on with the **same** agent and the same Flight Book: the steps marked `Not needed` become `Not started`; 4.1 to 5.3 go back to `In progress`, because the demo's short version does not finish them; test mode goes on again (`../nfb-build/references/settings.md`, §6.6) before you add booking, transfers or texts; `Agent type` loses the word Demo, step 5.1a comes at once (the payment methods, `../nfb-build/references/payment-methods.md`), your decisions in Requirements become questions to confirm, and the test cases get their automatic calls (`../nfb-test/references/test-caller.md`).

## Done when

- [ ] The user has the number and the four checks passed, or you said which one did not.
- [ ] No setting or voice connector holds the business's own phone number or e-mail as a target, read after the account setup; or you told the user that you could not check the connectors.
- [ ] The Flight Book (or `session-log.md`) shows what you decided and what the agent cannot do.

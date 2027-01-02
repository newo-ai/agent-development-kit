---
name: nfb-auto
description: The automatic way of the NFB Harness. Builds a full agent in about one to two hours with almost no questions - you choose the whole sample agent of the industry, decide everything else by its best practice and the website, connect a simulator of the reservation system first, let the user call, ask for the access to the real system at that moment, prove it with one test reservation, test, fix and hand over. Use when the user chose the second of the three ways (full agent, automatic), or says "do it all yourself", "decide for me", for an industry that has a sample agent (restaurants and bars, phone lines that answer and connect). Not for a demo (nfb-demo) and not when the user wants to decide step by step (nfb-discovery).
---

# The automatic way: a full agent, and you decide

If `nfb-harness` is not loaded in this session, load it first: its rules hold here too. The user chose this way in `../nfb-discovery/references/first-question.md`; the housekeeping is done (`../nfb-harness/references/housekeeping.md`).

**Result:** an agent with a phone number that does the real work of this business. A restaurant's host finds free tables, books, finds, moves and cancels reservations, first in a simulator and then in the business's own system; large parties, messages and questions are handled as the best agents of this industry do it. The user changes afterwards what they want.

**You decide, they are free.** Every open point has a good answer in the sample, on the website or in the usual practice. Take it, write it down as your decision, and go on. A plan, the dialogs, a list of requirements are shown by a link and never stop the work.

## When the user hears from you

These messages and no others, besides a short line about every ten minutes:

| When | Message | Do you wait? |
|---|---|---|
| The account exists | the agent's name and number, and the card (`housekeeping.md`, part 3) | no |
| The dialogs stand | one line with the link: "These are the conversations your agent will have. Change what you like, at any time." | no |
| **The moment:** it works on the simulator | "Call it now", and the access to the real system | no: the tests go on |
| The access is there | the one test reservation: day, time, name | no: the choice at the start covers this one |
| A question only the business can answer, and a wrong guess would harm a guest | **all such questions in one message,** each with your recommendation: "If I hear nothing, I take this" | no: build with the recommendation |
| The end | the report (below) | yes |

## The order

`../nfb-harness/SKILL.md`, "The build", holds here as well: `tools/build.py` names the next step. What differs from the way with the user is in this table. Times are estimates until they are measured.

| # | Do | Time |
|---|---|---|
| 1 | **Read the site** and the Google listing: hours, place, areas, menu, large parties, orders, events, policies, which booking system. `samples.py questions <industry>`, answer them yourself, `contract/requirements.json`, `samples.py pick`. | 5 min |
| 2 | **Create** in the same minutes (`../nfb-build/SKILL.md`, rows 1 to 3d): one new organization, account and number. Nothing of an earlier agent is used again. `build.py start ... --yes "<the user's choice, word for word>"`, `samples.py start`. Then the card. | 5 min |
| 3 | **The Flight Book** from the template, the dialogs of the base with this business's facts, the requirements with their source: `my decision, from <page>`. `../nfb-sample-dialogs/SKILL.md` for the form, without its questions and its approval; a dialog that differs from the base stands in `contract/base.json`. | 15 to 25 min |
| 4 | **The settings** (`../nfb-build/SKILL.md`, rows 4 to 10) and the sound behind the voice, `contract/voice.json`, in both voice connectors. Every number and e-mail is the user's own. | 10 min |
| 5 | **The simulator** (below), then the contract: `build.py layer`, `build.py read --before`, install, `build.py read`, the checks. | 15 to 25 min |
| 6 | **Prove the actions by chat,** on the simulator: book; then with the same phone number find, move, cancel; a full time; a request that fails. Look into the log: a right sentence without a request is a Fail. | 10 min |
| 7 | **The moment** (below): the user may call, and is asked for the access. | |
| 8 | **The tests go on meanwhile:** the text run of all dialogs, a few automatic calls, a fix at once after a Fail (`../nfb-test/SKILL.md`, `../nfb-debug/SKILL.md`). | 20 to 40 min |
| 9 | **The real system** (below), as soon as the access is there. | 10 min |
| 10 | The report. | |

**Limits without a new question:** up to 20 test chats and 9 automatic calls, inside the free credits. More, or money beyond them: ask once, with a number and a sum.

## What you decide

| Point | How |
|---|---|
| The base | `samples.py pick`. One sentence to the user, never a list |
| A restaurant with the button "Reserve a table" on Google Maps and a provider behind it | `table_booking` = `page`, `existing_reservation` = `link`, `large_party` and `person` = `transfer` when somebody takes calls: the usual way, without any access (`../nfb-discovery/references/restaurant-booking.md`, part 3) |
| A restaurant whose owner can give an access to the booking system, and no such button, or the user wants the direct connection at once | `table_booking` = `system`, `existing_reservation` = `system`, whenever a connection to it is ready (`samples.py connections`) or the business can give you an interface |
| A restaurant whose system lets nobody in | the page of the restaurant by text message: `table_booking` = `link` (`../nfb-discovery/references/restaurant-booking.md`). Say so in the line about the dialogs |
| Name, voice, greeting | the name fits the place; the voice fits the name; the greeting of the base with this business's name |
| Large party, late guests, another number of guests, lost items, complaints | as in the base: a message for the team, or a call to it in the hours in which somebody picks up |
| A person on the line | nobody is named on the site: a message. A number on the site is **not** a number to connect to: ask in the one message with questions |
| The sound behind the voice | of the industry, quiet (`tools/sound.py`) |
| Languages | the language of the site. A second one only when the site has it |
| What the site does not say | the agent says that the team knows it. Never invent a price, a policy or an hour |

## The simulator first

The agent needs something that answers before any access exists. `samples.py connections` lists what is ready; each has a simulator with a book of its own, and `samples.py connect <name>` brings it into the project. Install it by its `README.md`, with what it asks for: the link of the reservation page, or the areas, the seating times and the largest party of this restaurant.

**The reservation page on Google** (`samples.py connect restaurant-booking-ways`): the free times are the real ones, only the booking is pretended. There is no access to ask for, so the second part of "The moment" is another question: "**To book for real I need a mailbox** that the reservation page may write to. Which one?" Step 9 is then its `README.md`, "The real page".

**Another reservation system than the ready ones:** for the simulator take the ready one of the same industry; the contract asks the same five things of every system. When the access comes, the real connection is a project with the same five events (`../nfb-launch/SKILL.md`, "Real systems"): that takes longer, so say it: "Your system needs a connection of its own. That is about <time> more." No interface for others: stay with the page by text message, and tell the user plainly that the agent cannot book there itself.

**An agent without such a system** (a phone line that answers and connects): steps 5 and 9 fall away. The moment is then: "Call it now", and the numbers it may connect to.

## The moment: call it, and the access

As soon as step 6 is good. One message, two parts:

> "**Mia is ready for your first call: +1 …** 🎉 She finds, books, moves and cancels tables, for now in a pretend book, so nothing reaches your restaurant. Try: «A table for two on Friday at seven», and then call again and move it.
>
> **To book for real I need the access to SevenRooms.** Your SevenRooms contact gives you three things for a new integration: client ID, client secret, venue ID. Please type them here `<link to the settings of the agent>`, group *Module - SevenRooms*, fields *Client ID*, *Client Secret*, *Venue ID*. **Never into this chat.** Write «saved» when they are there."
> Buttons: Saved · I have to ask for it first · Stay with the pretend book for now

- The names of the fields and where the owner finds the values: `owner_types` in `connection/connection.json`. Create the fields **before** you send the message, or the link shows nothing.
- **Ask for an access of its own for this agent.** Another system may already use the old one.
- They have to ask for it first: give them two sentences for the vendor that they can forward. Go on with the tests; the report then says that the real system is the open step.
- You never read, print or repeat the values.

## The real system: one reservation through everything

Only after "saved". The choice at the start covers **one** reservation: two guests, a quiet weekday at least two weeks ahead, a time without a card, the name `Test Newo`, the user's own phone. Say it in one line before you start.

1. The mode of the connection to the real one. Free tables, book, find, move, cancel, each by chat, each seen in the log.
2. Ask the user to look into their system: is it there, and after the cancel, is it gone?
3. **The cancel fails:** tell the user the day, the time and the name in the same minute, so that they cancel it themselves. Do not try a second reservation.
4. **The mode back to the simulator.** All other tests run there. Real guests come only when the user says so (`../nfb-launch/SKILL.md`).

## Never

- Never call, text or write to the business, its staff or its guests; its numbers and addresses stay out of the settings.
- Never a second account, a second number, or an earlier agent of this business as the base: what an earlier one has is not read unless the user asks for it.
- Never another way to the platform than Knowledge Studio.
- Never a tool before the agent has said a few words: the one rule of the samples without an exception.
- Never an answer "it works" for something that you saw only on the simulator.

## The report

> "**Mia, C_NE_…, +1 …** is ready 🎉 [The Flight Book](<link to the book>)
> **Proven in your SevenRooms:** free tables, book, find, move, cancel, with one test reservation (cancelled). *or:* **Still on the pretend book:** I wait for the access.
> **Tests:** 18 of 20 conversations good (90%), 4 of 5 calls. [The two that are not](<link to their rows>): <one line each>.
> **I decided for you:** [12 points](<link to the rows in Requirements>). The three that matter most: <…>.
> **Next:** tell me what to change, or say «go live»."

Under 90%: say it first, with the reason and what you try next. What was missing in this harness, or was wrong: under "For Newo" in `build-notes.md`, with the measured times of the steps.

## Afterwards

Changes: `../nfb-change/SKILL.md`. Real guests: `../nfb-launch/SKILL.md`, with a human approval, the card, and the business's own numbers only then. From here on the project is like any other: the steps of stages 1 to 5 that you did alone are `Done`, with "decided by the harness" in the notes of the row.

## Done when

- [ ] The user has the number, the Flight Book, the results, the decisions and one next step.
- [ ] Find, book, move and cancel were seen in the log: on the simulator, and in the real system or it is named as open.
- [ ] No test reservation stands in the real system; the mode is the simulator.
- [ ] The sound fits the industry, and the health check before the first test has 0 RED.
- [ ] Every decision of yours stands in Requirements with its source.
- [ ] No number and no e-mail of the business is in the settings or the connectors.

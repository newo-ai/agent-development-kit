---
name: nfb-sample-dialogs
description: Step 4.2 of the NFB Harness. Compose the sample dialogs of a Newo voice agent, the conversations it is built from and tested against. First the calls as the business knows them (interview, real calls), then the dialogs of the sample agent that is its base, or the template dialogs of its industry, then the usual defaults (a caller who cannot receive texts, a second language, a rough day, a call-back), all approved by the user. Use when sample dialogs are written, completed, reviewed or changed, or when the user asks which conversations an agent should be able to have. Only for a project run with a Flight Book.
---

# Sample dialogs: which conversations the agent can have

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**THE AGENT IS BUILT FROM THESE DIALOGS AND TESTED AGAINST THEM.** The fields, gates, tools and scenarios are derived from them, and the test cases copy them. A wrong dialog gives a wrong agent; a missing one gives a caller the agent has no answer for. Spend the user's attention here.

Three skills belong together: this one writes the dialogs, `nfb-contract-forge` turns them into the contract, `nfb-debug` finds out why a call went another way.

**Needs:** the agreed `build-notes.md` and requirements (step 4.1). **Result:** the Sample Dialogs tab, approved by the user.

## The order

**The business first, the base second.** The owner knows how their calls go, and their words make the agent sound like them. But in an interview people tell the usual call; nobody thinks of the caller with a landline. The base and the templates bring those.

**Is there a sample agent for this industry** (`../nfb-harness/references/samples.md`)? Then you do not write dialogs, you change them: its dialogs and its contract belong together, and each line you leave as it is needs no new contract.

| # | Do | Read first |
|---|---|---|
| 1 | **Collect the calls as the business sees them:** the interview, transcripts and recordings, its own instructions for the staff, the site. One line for each situation: what the caller wants, how often, how it ends. **A new agent instead of an older one** (`../nfb-health-check/references/after-the-check.md`): its real conversations from the health check are the first source, with their shares; its requirements and sources the second, its worst calls become cases. **Collect the warm phrases of the staff too,** each with its moment. | `build-notes.md` of the project |
| 1a | **Languages.** Take the answer from the languages row of the Requirements tab: primary, secondary, multilingual yes or no, each with its source. No row, no source, or found only in an earlier agent's texts: ask the owner first; no dialog in that language until then. | `../nfb-design/references/languages.md` |
| 1b | **Take the base:** `tools/samples.py pick contract/requirements.json` chooses it from the facts of step 1.5. You choose, **the user is never asked which one**. Its dialogs, `contract/base/dialogs.md` (before the agent exists: `dialogs.md` of the sample), are the first draft of the tab. No sample for the industry: rows 2 and 3 use the template dialogs alone. | `../nfb-harness/references/samples.md` |
| 2 | **Agree the two or three main dialogs in the chat,** one at a time (below). First settle the greeting with its sentence about languages (`references/situations.md`, part 3): it opens every dialog. With a base: show its dialog of that situation, with the words, facts and rules of the business in it. Without one: look up the template of just these situations for the order of the questions. | `references/template-dialogs.md` |
| 3 | **Compare the whole list with the base and the templates:** every dialog of the base is kept, changed or left out, with the reason; then the general ones, those of this industry, and the nearest industry. Fill the comparison table (below). | the industry files that `references/template-dialogs.md` names |
| 4 | **Go through the defaults:** texts and links, languages, days and times, calling back, closed hours. | `references/situations.md` |
| 5 | **Show the user what you add,** as one list with your recommendation, and get the "yes". They approve the added dialogs like their own. | "The missing dialogs" below |
| 6 | **Write the tab in four passes** (below), with the reactions to the person in the agent's lines: a congratulation, joy about a guest, regret. | `references/writing-dialogs.md`, `references/caller-lines.md`, `references/collecting-data.md`, `references/warm-speech.md` |
| 7 | **Check,** then go on with the contract. | "Done when" |

A change of a dialog later: `nfb-change` leads, and this skill holds the rules for the lines.

## The main dialogs, in the chat

Take the two or three most frequent and important ones. Show one at a time, in full, as a plain conversation in the agent's language (agent and caller lines only: no tools, fields, gates or other technical terms), and ask: "Is this how it should go? Say OK, or tell me what to change." Correct it until the user says OK, then show the next. Say once why: "The agent will behave the way these conversations go, so a wrong one here becomes a wrong agent."

The situation is the business's, the shape comes from the base, or from the template of that situation, not from an empty page: it holds the order of the questions that works. Put the business's own words and rules into it.

Showing them here, as a conversation, is what users like best in the whole project. Never send only a link to the tab instead.

## The tour: get to know your Flight Book (step 4.2a)

Many users get the link and never open it. So when the tab holds the dialogs, the **next message is only this**, with one thing to do. The book stands on a line of its own, like a card:

> Your conversations are written 🎉 Now have a look at the home of your project:
>
> **[📘 OPEN THE FLIGHT BOOK · Olive Bistro](<link to Sample Dialogs>)**
>
> - [Sample Dialogs](<link to the tab>): how your agent talks. Change what you do not like, or tell me.
> - [Test Cases](<link to the tab>): each conversation becomes a test. **In column C you will find "CLICK HERE TO CALL"**: one click, and you talk to the agent in the browser. I tell you when it is ready for it.
> - [Implementation Plan](<link to the tab>): where we are and what comes next.
>
> Two minutes are enough. Did it open?

Buttons: "Yes, I see it", "It does not open", "Later". It does not open: `../nfb-sheet/references/create-and-share.md`. "Later": go on, and show the card once more with the first test results. Do not wait for the answer with your own work. Then the step is Done. Continuing a book that has no row 4.2a: do the tour once, a row is not needed.

## The missing dialogs

For each template and each default decide: is it in the business's own list already, does it fit, is it left out? Keep the table in `build-notes.md`:

| Situation | From the business | Template | Decision |
|---|---|---|---|
| Table for tonight | yes, main call | base TL-01 | the base, with their greeting and their rule for the terrace |
| No texts on this number | no | G-04 to G-06 | add |
| Pickup order | no | RS-06 | left out: no pickup (requirement R-12) |

Then one message to the user: "These calls did not come up in our talk, but callers of businesses like yours make them. I recommend adding them:", one line for each, in plain words, with what the agent does at the end. Buttons: add all, choose. A dialog the owner wants to go another way than the template: `../nfb-design/references/standard-first.md`. What the business must decide (who sees a request for tonight?) is asked after that, one question per message, each with your recommendation. The user reads the dialogs in the tab afterwards.

**Do not add everything.** Leave out what this business cannot meet. One to three dialogs are enough for a simple agent, ten to fifteen or more are usual for an industry agent.

**No template for this industry?** Take the general ones and the nearest industry. Write under "For Newo" in `build-notes.md` which situations were new, in neutral words, so that the next agent of this industry starts with them.

## The four passes

(a) lines and times, (b) tools, results and fields, (c) gates, (d) scenarios. The user reviews after (b) and after (d); you check (a) and (c). Link straight to the Sample Dialogs tab, and to the title row when you name one dialog.

- **Pass (b) needs the agent:** the tools are taken from its installed contract, never invented. Right after the user agreed to the lines (a), get the creation "yes" and create the agent (`nfb-build`, rows 1 to 3, and row 9 at once when booking is the main target action: that pack has other tools); then go on with (b). No "yes" yet: write the need in words ("sends the request to the team") and mark the pass as not done.
- What no caller hears (a report, a webhook, the first message of an outbound call) goes in as a service row: `../nfb-contract-forge/references/two-sides.md`.
- **Everything that is sent out is one of two kinds, and you explain them to the user here:** what the caller asked for (a booking, a ticket) happens inside the call, and they hear the result; a silent record for the business (a lead, a CRM entry, a summary) goes out after the conversation ends and has no spoken line. Never the same information twice without the business's own "yes". **Their description or their example agent sends the lead in the middle of the call? Explain kindly, and strongly recommend the end:** callers correct their number or e-mail later in the call, and some take their consent back in the last sentence. The reasons and the words for the user are in the same file, "Send it as soon as you have it". Read `../nfb-contract-forge/references/two-kinds-of-sends.md` before pass (b).
- **Every person in a dialog comes from the Test Users tab,** also a caller who only gives a name. For an SDA dialog (an identified caller) fill it before the dialog, with the data the mock knows (`../nfb-data/references/test-users-and-mock.md`).

## References

| File | What it holds |
|---|---|
| `references/writing-dialogs.md` | the tab: columns, rows, colours, titles, literal values, translations (§5A.2) |
| `references/caller-lines.md` | how pauses, interruptions, slips and second calls are written |
| `references/collecting-data.md` | how much one question may ask |
| `references/warm-speech.md` | how the agent reacts to a happy event, a wish to come, trouble or a loss, by industry |
| `references/situations.md` | the defaults: texts and links, languages, days and times, calling back, closed hours |
| `references/template-dialogs.md` | how to use the templates; which industry file fits; the general dialogs G-01 to G-20 |
| `references/templates-restaurant.md` | restaurants and bars |
| `references/templates-restaurant-booking.md` | restaurants whose agent books in the system itself: RB-01 to RB-14 |
| `references/templates-clinic.md` | dental and medical practices, and other businesses that live from appointments |
| `references/templates-home-services.md` | repair, installation, cleaning and other visits at the customer's place |
| `contract/base/dialogs.md` of the project, from the sample `interview/fixed-questions` | a structured interview with a fixed list of questions: IV-01 to IV-25 |
| `references/templates-chat.md` | every industry, when the Requirements have a web chat: CH-01 to CH-11, and which dialogs of the calls need a `(T)` version |
| `references/templates-other.md` | support desks, phone menus, hotels, shops, property, outbound calls |

## Easy to get wrong

- **Starting with the base or the templates.** The user then approves a stranger's calls and does not tell you their own: row 1 comes first.
- **Rewriting the base for taste.** Real calls, facts, rules and the owner's words are reasons to change a line; "sounds nicer" is none.
- **Asking the user which sample they want.** They cannot know. Ask about the business.
- **Correct and cold.** The caller mentions a birthday, and the agent asks for the number of people. The reaction stands in the line, or nobody says it (`references/warm-speech.md`).
- **Stopping after the interview.** The calls nobody mentioned are the ones that fail.
- **Copying a template's names, prices or hours.** Names and numbers come from the Test Users tab, facts from the business.
- **A dialog in a language nobody asked for.** One language: no foreign dialogs. A language that stands only in the old agent's texts is a question, not a dialog (`../nfb-design/references/languages.md`).
- **A price, an address or an hour nobody gave you.** Ask for it, or let the agent say that it does not have it. Never fill it in.
- **"I can't text you, so the team will call."** Two questions come before that (`references/situations.md`).
- **"The link is on its way. Goodbye!"** The caller is left alone with it. Help them open it, or say that it comes in three minutes (`references/situations.md`, part 1a).
- **Asking for the exact date when the caller said "Friday".** Friday is a complete answer.
- **"What is the best number to reach you?"** The call brought it along. Last four digits, and "May I use it for ...?" (`references/situations.md`, part 2).
- **The phone dialog used for the chat.** A chat has its own dialogs, `SDU-04 (T) · ...`. In a chat a typed number is not read back, and "the number you're calling from" does not exist.
- **A sentence such as "says that it cannot".** Write the words the agent says. What is not written out is not said.

## Done when

- [ ] The user approved the main dialogs in the chat, and the list of the added ones.
- [ ] The comparison table names every dialog of the base, and every template of the general file and of the industry: used, changed, or left out with the reason.
- [ ] Words of the agent stand before every tool call on a call, a tool that only notes a value included.
- [ ] In no dialog of a call does the agent ask for the number the caller rings from, except where the title says that none arrives (G-21), and there with the country code. `tools/contract_forge.py read` names every such line.
- [ ] Every default of `references/situations.md` that applies has its dialog; the call-back question was asked.
- [ ] Callers name a day or a time: G-13, G-19 and G-20 each have a dialog that names the template in its source row, or a line `No rough day G-NN: <reason>` in the log.
- [ ] The languages of the dialogs are those of the languages row, each with its source: `tools/languages_check.py` with the requirements and the dialogs has no RED.
- [ ] The reactions fit the business: one dialog with a happy event (hospitality), one with trouble; the user agreed to the tone.
- [ ] No silent record goes out in the middle of a dialog, unless the business decided it after hearing the reasons, and the Requirements name who and why.
- [ ] Every send has its kind, inside the call or after it, agreed with the user; no information goes out twice without a row in Requirements; a caller who refuses the record has a dialog when callers of this business say so.
- [ ] An e-mail address by voice: one dialog has an address with letters such as Y, U, W, one a correction, one an unclear answer to the read-back. The client wants a chat (the question was asked; the answer stands in Requirements): every dialog that takes a phone number, an e-mail address or an identity check, or that sends something on a call, has its `(T)` version, and so has "I want to talk to a person"; CH-07 and CH-08 (`references/templates-chat.md`) are there too. No chat: no `(T)` dialogs (`../nfb-contract-forge/references/voice-and-chat.md`).
- [ ] Each phase-1 requirement is covered by at least one dialog.
- [ ] Every line that is not in English has its English translation in brackets; the caller's values stand there literally.
- [ ] `tools/book_check.py` has no `FIX` for the tab.

Next: `nfb-contract-forge`.

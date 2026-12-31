# The link "CLICK HERE TO CALL"

The first line of a voice dialog cell in Test Cases (column C). Website chat cases `(T)` hold the dialog without a call link. The demo page goes in column B when available. **A tester clicks it, sees the case and speaks with the agent through the microphone**, without dialling. The page is a part of Knowledge Studio and shows, above the dialog, who the person is, whom they call and when.

## The form

| Line of the cell | What stands there |
|---|---|
| 1 | `CLICK HERE TO CALL`: all capitals, bold, underlined, 12 pt, the same blue as the user lines (#0000FF), with the link on these words |
| 2 | empty |
| 3 and on | the dialog as always: `A:` plain black, `U:` bold blue |

**The agent comes first.** No link is written before the agent exists: a link to a placeholder (`C_NE_XXXXXXXX`) opens a page for an agent that nobody has. Until then the cell holds only the dialog. Example rows of the template are deleted together with their links; `tools/book_check.py` names a link that is left.

**Every voice case has it as soon as the agent exists**, in older books too (`Start a Web Call` in green or `CLICK HERE TO START A CALL` are the words of an older book: `tools/dialog_cells.py fix` gives them the new words and look, the address stays; when only the words are old, one `findReplace` request over the tab does it and keeps the link and the blue lines); `tools/book_check.py` asks for it. A line in the log does not replace it: a case that nobody can play in a web call is marked in its ID, `(T)` for a website chat or `(out)` for a call that the agent makes. No column of its own. Only in Test Cases: the Sample Dialogs tab has no links.

## How to write it

**All links of the book, one command:** `python3 <plugin folder>/tools/sheet_sync.py links read.json`. Its first lines name the one read it needs. It takes the case, the caller, the goal and the dialog from the tabs, writes nothing that is right already, and prints the requests or a carrier file for the write. You type nothing and no text goes through you. Read again, run it again: `0 cells to write` is the proof, and the tool keeps it. **Do it in the turn in which the agent exists and Test Cases is filled, and again after every change of a dialog, a case or the agent.** A test run waits until it is done (`tools/book_state.py`).

A single cell, or a pass: `tools/dialog_cells.py write` builds the address, the line with the link and the blue lines in one write. The object for each case and the way for cells that already hold their dialog stand at the top of that file. Then read back and run `check`.

| Part | What to give |
|---|---|
| `agent` | the IDN of the agent in row 2 of the tab. **A copied book still has links to the old agent:** write all cells again |
| `case` | the ID in column A |
| `phone` | the number of the case's test user (Test Users tab), with the country code. The agent sees it as the caller's number |
| `title` | the short name of the case, the large heading of the page: "Book a table on the patio". Take what stands behind the last ` · ` in the title row of the dialog (Sample Dialogs tab), shortened to a few words; a case without a dialog gets one from its goal. Up to 120 characters |
| `email` | the e-mail address of the test user, only when the case uses it. Without a `+` in it |
| `pass` | once for the whole file, only after the user's "yes": "The pass", below **(to confirm)** |
| `org` | whom the person calls, in words: "Olive Bistro, a restaurant". Once for the whole file, up to 120 characters |
| `name` | the name of the test user, up to 80 characters |
| `situation` | who the person plays and what has happened so far, a small story of 1 to 3 sentences with its facts, spoken to the person, "You are ..." in their language: "You are a guest of the restaurant. You have no reservation yet." Then every fact of `You know`: "Your e-mail is jordan.ellis@example.com." Up to 600 characters |
| `goal` | what the person wants from this call: "Book a table for four next Tuesday at 7 PM, on the patio." Up to 300 characters |
| `date`, `time`, `zone` | only when the case depends on the day or the hour, date and time together ("Another day or hour", below) |

`email`, `pass` and the last row stand in a link only when they are needed; all others in every link, and the tool writes none without them. **`title`, `org`, `situation` and `goal` are in the language of the people who test**, as a rule the client's. A link of an older book that has only the agent, the case and the number still opens, but does not say who the person plays: `check` names it, and it is written again.

- **The same facts as in column B and in the dialog.** `You are` and `Goal` of "Before you call" say it in a few words, `situation` and `goal` in whole sentences. A person who reads "a table for four" and then the line "for two, please" does not know what to say.
- **The page shows only what the link carries.** The tester does not open the Test Users tab: a fact that the agent asks for and that stands neither in column B nor in `situation` stops the call. When a test user changes, write column B and the link again.
- **Say what the person knows, not what the agent should do.** `situation` may name an earlier call or a booking; the right answer of the agent stays in Expected behaviour.
- **The link carries a copy of the dialog.** It does not follow the cell: after every change of a dialog write the cell again with its link. `check` and `tools/book_check.py` name a link with an old dialog, another case or another agent.
- A greeting longer than 100 characters stands in the link as `A: (greeting)`. A dialog of more than 12,000 characters is left out of the link; the tester reads it in the cell.
- **Only invented data.** An address is kept in browser histories and logs. A dialog with a real person's name, number or card gets no link and does not belong in the book either.

## The pass (to confirm)

The tools are in Knowledge Studio since 29.12.2026; nobody has yet made a call from a link with a pass for this harness **(to confirm)**. The tool `create_test_call_pass` is missing in the connection, or answers `not_available_yet`: write the links without a pass and go by "Who can open it", below.

**With a pass everybody who has the book can call from it**, without an account in Knowledge Studio. It opens voice calls to this one agent and nothing else. It ends after 30 days (`days`: at most 90), or earlier when the person who made it loses the access to the agent, and allows 60 calls an hour and 200 a day.

**Only for a test agent in test mode, and only after a "yes".** What a test agent is: `../../nfb-test/references/run.md`, "Before the run". Read the test mode now, never from memory. An agent that real customers call gets no pass: its links stay without one. Ask once, and do not wait for the answer: the links work without a pass for the members of the organization.

> "Shall I make the test links work for everybody who has the Flight Book, without a sign-in? Whoever has it can then call <agent>, for 30 days or until I close it. The calls use the units of its account. Without this, only members of your Knowledge Studio organization can call from the links."

The "yes" covers this one pass. A new one after its end needs a new "yes".

1. **Look first whether there is one:** `list_test_call_passes` shows the agent, the numbers, the end and who made it (`made_by_you`), never the pass itself. It is shown once, when it is made; after that it stands only in the links of the book. There is one, but no link of the book holds it: ask whether another book of this agent uses it. If not, revoke it (step 6) and make a new one after the "yes". A second pass does not end the first one.
2. None yet, and the user said "yes": `create_test_call_pass` with `customer_idn`, `test_agent` = `true` and `confirm_test_agent` = the same IDN. It needs a Google sign-in and the role owner or editor in the agent's organization. **Give the test users numbers of the form +1 xxx 555-01xx:** they always work. Another number, for example of another country, goes into `phones` (up to 50) only when the agent is a Staging agent or a marked test stand, and is never a real person's. For any other agent the tool refuses it and makes no pass: call again without `phones`. One more such number needs a new pass, a changed dialog does not.
3. Give it to `tools/dialog_cells.py write` as `"pass"` next to `"agent"`, for all cases at once. It stands behind the "#", in every link of the book. Later leave `"pass"` out and give the read answer of the **whole** column C as the second file: a changed cell keeps its pass, a new case takes it from the others.
4. **It is a key: it stands in the links and nowhere else.** Never in the chat, the Implementation Log, `build-notes.md`, a commit or the `brief` of the automatic caller. Delete every file of yours that holds it as soon as it is used: the one you gave to the tool, the saved read answers of the tab, and the saved output of `write`. In the log write only: `Test-call pass created, ends <date>`, and who said "yes".
5. Knowledge Studio limits neither the length of a call nor how many run at once. What the agent books or sends goes where the agent is connected.
6. **Revoke it** (`revoke_test_call_passes` with `customer_idn`) when the tests are over, before the agent takes real callers (the pass does not notice that an agent goes live), and when the book went to somebody who should not have it. One call by an owner or editor of the agent's organization ends all passes of the agent, those of colleagues too.
7. **Then write all links again.** A link with a pass that was revoked or has ended opens for nobody, not even for a member who is signed in. Without a pass: `{"sheetId": ..., "agent": ..., "pass": "", "cells": {"C9": {}, "C10": {}, ...}}` with the read answer of column C as the second file. With a new pass: the same with the new one. No check sees that a pass has ended: compare the date in the log.

## What it can test

- **The caller's number:** yes, it is the one in the link. The rule of waiting holds as for a phone: two calls from the same link are the same caller to the agent. So two testers do not play the same case at the same time. **In a new book give every case its own invented number** (both calls of a caller who comes back stand in one case; two cases share a number only when the agent must find a customer by it): then nobody waits between cases.
- **A text on the tester's own phone, the keypad, a call that the agent makes (`(out)`):** no. The link stays, and `Line` in column B says which phone the case needs (`before-you-call.md`).
- **Another day or hour:** only on an account that Newo has marked as a test stand, with a template that can take it (a new function, few agents have it). With a pass for a test agent the page asks for it on every agent **(to confirm)**. Everywhere else the page says that the call goes at the real time: play the case at the hour that it needs, or grade it RETEST. After the call the page says whether the agent had the date and time.

## Who can open it

With a pass that has not ended: everybody (above). Without one:

- **Every member of the Studio organization the agent is connected to** (owner, editor or viewer), signed in to Knowledge Studio. The agent stands there as the Production or the Staging agent. A tester who is not a member plays the cases by phone, or the owner invites them.
- **Newo staff** can also open the link of an agent that stands on their own list of test agents in Studio (`add_test_agents`), without being a member. The list is personal: the agent must be on the list of the person who opens the link, not only on the list of the one who wrote the book.
- **A Production agent, and an agent from the own list,** ask for a tick on the page before each call, and can be called only from an invented number of the form +1 xxx 555-01xx. So give the test users such numbers from the start.
- **Before you tell the user to use the links**, ask them to open one and to make a short call. Which browsers and phones work beside Chrome on a computer is **(to confirm)**. When it does not call, say so and give the agent's phone number: the cases are played by phone as before.

**The automatic caller does not get this line.** Leave it out of the `brief`: it would read it aloud.

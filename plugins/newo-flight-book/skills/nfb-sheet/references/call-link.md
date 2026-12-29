# The link "CLICK HERE TO CALL"

The first line of the dialog cell in Test Cases (column C). **A tester clicks it, sees the case and speaks with the agent through the microphone**, without dialling. The page is a part of Knowledge Studio and shows, above the dialog, who the person is, whom they call and when.

## The form

| Line of the cell | What stands there |
|---|---|
| 1 | `CLICK HERE TO CALL`: all capitals, bold, underlined, 12 pt, the same blue as the user lines (#0000FF), with the link on these words |
| 2 | empty |
| 3 and on | the dialog as always: `A:` plain black, `U:` bold blue |

**Every case has it as soon as the agent exists**, in older books too (`Start a Web Call` in green or `CLICK HERE TO START A CALL` are the words of an older book: `tools/dialog_cells.py fix` gives them the new words and look, the address stays; when only the words are old, one `findReplace` request over the tab does it and keeps the link and the blue lines); `tools/book_check.py` asks for it. The one exception stands in the Implementation Log as `No web calls: <reason>` (an agent that only answers chats). No column of its own. Only in Test Cases: the Sample Dialogs tab has no links.

## How to write it

Never by hand: `tools/dialog_cells.py write` builds the address, the line with the link and the blue lines in one write. The object for each case and the way for cells that already hold their dialog stand at the top of that file. Then read back and run `check`.

| Part | What to give |
|---|---|
| `agent` | the IDN of the agent in row 2 of the tab. **A copied book still has links to the old agent:** write all cells again |
| `case` | the ID in column A |
| `phone` | the number of the case's test user (Test Users tab), with the country code. The agent sees it as the caller's number |
| `org` | whom the person calls, in words: "Olive Bistro, a restaurant". Once for the whole file, up to 120 characters |
| `name` | the name of the test user, up to 80 characters |
| `situation` | who the person plays and what has happened so far, 1 to 3 sentences that start with "You are ...": "You are a guest of the restaurant. You have no reservation yet." Then every fact of `You know`: "Your e-mail is jordan.ellis@example.com." Up to 600 characters |
| `goal` | what the person wants from this call: "Book a table for four next Tuesday at 7 PM, on the patio." Up to 300 characters |
| `date`, `time`, `zone` | only when the case depends on the day or the hour, date and time together ("Another day or hour", below) |

All but the last row stand in every link; the tool writes none without them. A link of an older book that has only the agent, the case and the number still opens, but does not say who the person plays: `check` names it, and it is written again.

- **The same facts as in column B and in the dialog.** `You are` and `Goal` of "Before you call" say it in a few words, `situation` and `goal` in whole sentences. A person who reads "a table for four" and then the line "for two, please" does not know what to say.
- **The page shows only what the link carries.** The tester does not open the Test Users tab: a fact that the agent asks for and that stands neither in column B nor in `situation` stops the call. When a test user changes, write column B and the link again.
- **Say what the person knows, not what the agent should do.** `situation` may name an earlier call or a booking; the right answer of the agent stays in Expected behaviour.
- **The link carries a copy of the dialog.** It does not follow the cell: after every change of a dialog write the cell again with its link. `check` and `tools/book_check.py` name a link with an old dialog, another case or another agent.
- A greeting longer than 100 characters stands in the link as `A: (greeting)`. A dialog of more than 12,000 characters is left out of the link; the tester reads it in the cell.
- **Only invented data.** An address is kept in browser histories and logs. A dialog with a real person's name, number or card gets no link and does not belong in the book either.

## What it can test

- **The caller's number:** yes, it is the one in the link. The rule of waiting holds as for a phone: two calls from the same link are the same caller to the agent. So two testers do not play the same case at the same time. **In a new book give every case its own invented number** (unless the case goes on with an earlier call, or the agent must find a customer by the number): then nobody waits between cases.
- **A text on the tester's own phone, the keypad, a call that the agent makes (`(out)`):** no. The link stays, and `Line` in column B says which phone the case needs (`before-you-call.md`).
- **Another day or hour:** only on an account that Newo has marked as a test stand, with a template that can take it (a new function, few agents have it). Everywhere else the page says that the call goes at the real time: play the case at the hour that it needs, or grade it RETEST. After the call the page says whether the agent had the date and time.

## Who can open it

- **Every member of the Studio organization the agent is connected to** (owner, editor or viewer), signed in to Knowledge Studio. The agent stands there as the Production or the Staging agent. A tester who is not a member plays the cases by phone, or the owner invites them.
- **Newo staff** can also open the link of an agent that stands on their own list of test agents in Studio (`add_test_agents`), without being a member. The list is personal: the agent must be on the list of the person who opens the link, not only on the list of the one who wrote the book.
- **A Production agent, and an agent from the own list,** ask for a tick on the page before each call, and can be called only from an invented number of the form +1 xxx 555-01xx. So give the test users such numbers from the start.
- **Before you tell the user to use the links**, ask them to open one and to make a short call. Which browsers and phones work beside Chrome on a computer is **(to confirm)**. When it does not call, say so and give the agent's phone number: the cases are played by phone as before.

**The automatic caller does not get this line.** Leave it out of the `brief`: it would read it aloud.

# The link "Start a Web Call"

The first line of the dialog cell in Test Cases (column C). **A tester clicks it, sees the case and speaks with the agent through the microphone**, without dialling. The page is a part of Knowledge Studio.

## The form

| Line of the cell | What stands there |
|---|---|
| 1 | `Start a Web Call`: bold, 12 pt, green (#188038), with the link on these words |
| 2 | empty |
| 3 and on | the dialog as always: `A:` plain black, `U:` bold blue |

Every case has it, or none in the book. No column of its own. Only in Test Cases: the Sample Dialogs tab has no links.

## How to write it

Never by hand: `tools/dialog_cells.py write` builds the address, the green line and the blue lines in one write. The object for each case and the way for cells that already hold their dialog stand at the top of that file. Then read back and run `check`.

| Part | What to give |
|---|---|
| `agent` | the IDN of the agent in row 2 of the tab. **A copied book still has links to the old agent:** write all cells again |
| `case` | the ID in column A |
| `phone` | the number of the case's test user (Test Users tab), with the country code. The agent sees it as the caller's number |
| `date`, `time`, `zone` | only when the case depends on the day or the hour, date and time together |
| `org` **(planned)** | whom the person calls, in words: "Olive Bistro, a restaurant". Once for the whole file, up to 120 characters |
| `name` **(planned)** | the name of the test user, up to 80 characters |
| `situation` **(planned)** | who the person plays and what has happened so far, 1 to 3 sentences that start with "You are ...": "You are a guest of the restaurant. You have no reservation yet." Up to 600 characters |
| `goal` **(planned)** | what the person wants from this call: "Book a table for four next Tuesday at 7 PM, on the patio." Up to 300 characters |

The last four stand together or not at all. The page shows them as cards above the dialog: who you are, whom you call, when you call. **Do not use them before the page can show them:** with them the dialog moves behind a `#` in the address, and the page of today would show no dialog. Links without them go on working.

- **The same facts as in column B and in the dialog.** `You are` and `Goal` of "Before you call" say it in a few words, `situation` and `goal` in whole sentences. A person who reads "a table for four" and then the line "for two, please" does not know what to say.
- **Say what the person knows, not what the agent should do.** `situation` may name an earlier call or a booking; the right answer of the agent stays in Expected behaviour.

- **The link carries a copy of the dialog.** It does not follow the cell: after every change of a dialog write the cell again with its link. `check` and `tools/book_check.py` name a link with an old dialog, another case or another agent.
- A greeting longer than 100 characters stands in the link as `A: (greeting)`. A dialog that is too long for an address is left out of the link; the tester reads it in the cell (behind the `#` there is room for 12,000 characters).
- **Only invented data.** An address is kept in browser histories and logs. A dialog with a real person's name, number or card gets no link and does not belong in the book either.

## What it can test

- **The caller's number:** yes, it is the one in the link. The rule of waiting holds as for a phone: two calls from the same link are the same caller to the agent. So two testers do not play the same case at the same time. **In a new book give every case its own invented number** (unless the case goes on with an earlier call, or the agent must find a customer by the number): then nobody waits between cases.
- **A text on the tester's own phone, the keypad, a call that the agent makes (`(out)`):** no. The link stays, and `Line` in column B says which phone the case needs (`before-you-call.md`).
- **Another day or hour:** yes, when the agent's template can take it (a new function, not on every agent yet). After the call the page says whether the agent had the date and time. When it had not, it answered by the real time: grade the case RETEST and play it at the hour that it needs.

**Who can open it.** Today: people of Newo who are signed in to Knowledge Studio and have the agent in their list of test agents, and only agents that Newo has allowed for the page. For everybody else **(planned)**. Open one link yourself before you tell the user to use them. When it does not call, say so and give the agent's phone number: the cases are played by phone as before.

**The automatic caller does not get this line.** Leave it out of the `brief`: it would read it aloud.

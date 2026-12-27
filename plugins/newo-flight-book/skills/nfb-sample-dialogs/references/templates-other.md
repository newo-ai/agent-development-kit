# Template dialogs: other industries

Lists of situations to compare with the business's own. For the dialogs take the template named in the row and change what is special. An industry that you build for the first time: note the new situations for Newo in neutral words (`../SKILL.md`, "The missing dialogs").

## Support desk (customers with an account, an order, a device)

| Situation | Start from | What is special |
|---|---|---|
| A question about how something works | G-09 | the answer from the knowledge base, two sentences at most, then "Did that help?" |
| It does not work | G-01 | what happens, since when, what was tried; the known remedy first, then the team |
| The status of an order or a ticket | C-02 | the caller is identified first (SDA); only what the system returned |
| A complaint | H-07 | what happened, what the caller wants; no promise |
| A change of address, bank or contract data | G-01 | by the agent only when the caller is identified and the system does it; else the team |

## Phone menu without keys (IVR): the agent finds the right department

| Situation | Start from | What is special |
|---|---|---|
| The caller names the reason | G-08 | one dialog for each department, the most frequent first |
| The reason fits two departments | G-08 | exactly one question that separates them |
| The caller names a person or a department | G-08 | no question about the reason |
| Closed now | G-01 | when it opens, and a message |
| Nobody answers | G-08 | the message, without asking for the reason again |

## Hotels

| Situation | Start from | What is special |
|---|---|---|
| A room | RS-01 | arrival, nights, people; the link, or a request |
| A question about the stay (breakfast, parking, pets, late arrival) | G-09 | facts, short |
| A guest in the house needs something | H-02 | the room number, at once to the reception |
| Changing or cancelling | RS-04 | the conditions of the rate are a matter for the team |

## Shops and showrooms

| Situation | Start from | What is special |
|---|---|---|
| Is it there, and what does it cost? | G-09 | live data or "I can't see the stock"; never a guess |
| Opening hours, the way there | G-09 | the branch first, when there are several |
| A return | G-01 | the rule from the facts, then the team |
| Advice | C-01 | two or three questions, one proposal, a visit or a call back |

## Property (rent, sale, management)

| Situation | Start from | What is special |
|---|---|---|
| Interested in one listing | C-01 | which one, a viewing; the questions the business wants, one at a time |
| Looking for something | G-02 | area, size, price; two or three fitting ones, no list read aloud |
| A tenant reports damage | H-01, H-02 | urgent or not |

## Law offices, insurance, advisers

| Situation | Start from | What is special |
|---|---|---|
| A new client | C-01 | the subject in one sentence, the deadline if there is one; no advice |
| An existing client | G-01 | the name of the person in charge |
| A claim | H-01 | what, when, where; somebody hurt: emergency first |

## The agent calls out (reminders, collections, surveys): `(out)` after the number

| Situation | What is special |
|---|---|
| The right person, and yes | who calls and why, but the reason only after the person is confirmed |
| The right person, not now | a time for another call |
| The right person refuses | accepted at the first no |
| Somebody else answers | nothing about the reason, also not that it is private |
| Voicemail | a text the user approved word for word, without the reason when it is private |
| Do not call again | confirmed and recorded, the call ends |

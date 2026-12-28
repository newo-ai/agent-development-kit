# Template cards: the short path for a known type of agent

A type of agent that Newo has built and tested before is not designed again. Its contract, dialogs and test cases exist; a new client brings facts, not a new design. Each card says when the type fits, what to ask the owner, and what it cannot do.

**(planned: the templates named here come to an account with Newo's standard base. Look in the installed contract whether the one you need is there. It is not: go the normal way, and use the card only for the questions.)**

## The short path

1. **Find the card.** The type fits when every line under "It fits when" is true. One is not: the normal way.
2. **Ask the owner only the questions of the card,** one per message, each with your recommendation. What the website answers is shown, not asked.
3. **Dialogs and test cases** are those of the template with the client's words (`nfb-sample-dialogs`). Add what `../../nfb-sample-dialogs/references/situations.md` asks for and the template does not have. The owner approves them as always.
4. **Install the template, write the settings, run the checks** (`nfb-build`). The client's own layer stays **empty**.
5. **A wish the template does not know:** first `../../nfb-design/references/standard-first.md`. It stays: `nfb-contract-forge` for that one difference; every line of the layer names its requirement.
6. **Run the test cases.** A defect that another client would meet too goes to Newo (`../../nfb-debug/references/mine-or-the-template.md`), not into this client's layer.

Another client's agent is never the sample: not its contract, not its dialogs, not its name.

## Card: structured interview

**It fits when** the agent asks a fixed list of questions in a fixed order; people, not the agent, judge the answers; the whole interview is in English.

**It does:** says that it is an AI and that the call is recorded; asks each question word for word; waits through pauses; repeats a question; accepts "I don't know" and "skip"; stops at the first wish to stop; keeps a time limit. Dialogs: `../../nfb-sample-dialogs/references/templates-interview.md`.

**It does not:** give a score or an opinion, answer questions about fees or dates, take messages, transfer, speak another language, or go on after a dropped call where it stopped.

| Ask the owner | Needed | Without an answer |
|---|---|---|
| The list of questions, in the order and the exact words | yes | no agent |
| The name of the school or company, as people should hear it | yes | no agent |
| Where the answers go: which e-mail address | yes | no agent |
| The greeting: show the finished text (who speaks, that it is an AI, that it is recorded, "Are you ready to begin?") and get the "yes" | yes | made from the name |
| What happens after the interview, and by which way (the closing says it) | yes | show the standard closing, get the "yes" |
| Is there a time limit? | no | none |
| May the agent ask one question more about an answer? About which questions, and how many in the whole interview? | no | no further questions |
| The voice, the interviewer's name, the time zone | no | the standard |

Say to the owner: "The questions are read out as you write them. Please read them aloud once: a question of three sentences is hard to remember on the phone." A long one: recommend to split or shorten it; they decide.

**The people who are interviewed** learn at the start that an AI speaks, that the call is recorded and that people review the answers. The owner checks which rules on recording and on automated interviews apply to them; you give no legal advice. Never leave these sentences out of the greeting.

**What the team gets** (planned): the standard e-mail after the call, with each question and the answer word for word.

## Card: restaurant

**It fits when** the business is a restaurant, bar or café, and the calls are about tables, large parties, hours and the menu.

**It does:** the way to a table that this restaurant has (the agent books itself, a link, or a request to the team), a large party to the team, questions from the facts. Dialogs: `../../nfb-sample-dialogs/references/templates-restaurant.md`; an agent that books itself: `../../nfb-sample-dialogs/references/templates-restaurant-booking.md`.

**It does not:** promise a table that no system confirmed, take food orders, promise anything about allergies.

| Ask the owner | Needed | Without an answer |
|---|---|---|
| The way to book: first look, then ask (`restaurant-booking.md`) | yes | a request to the team |
| From how many people the team takes over | yes | no agent |
| Where requests go, and who sees one for the same evening in time | yes | no agent |
| The opening hours, and those of the kitchen when they differ | yes, from the website | show what you found, get the "yes" |
| What to offer when no table is free | no | a request to the team |
| The name of the agent, the voice, a second language that guests really use | no | the standard; one language |

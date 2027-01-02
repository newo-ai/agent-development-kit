# Template cards: the short path for a known type of agent

**A restaurant or a phone menu has a whole sample agent instead of a card:** `../../nfb-harness/references/samples.md`. The card here is for the interview only.

A type of agent that has a tested template is not designed again: the template brings the contract, the dialogs and the test cases, and a new client brings facts. Each card says when the type fits, what to ask the owner, and what it cannot do.

**(planned: the templates named here come to an account with Newo's standard base. Once the agent is created, look in its installed contract whether the one you need is there. Until you have seen it there, and when it is not: go the normal way, with the whole interview, and take the card as a help for good questions.)**

## The short path

1. **Find the card.** The type fits when every line under "It fits when" is true. One is not: the normal way.
2. **The questions of the card take the place of the design interview** (`nfb-design`, step 4.1): one per message, each with your recommendation. What the website answers is shown, not asked. They do not replace what step 1.5 agrees (call reasons, stage, AI position), the "Ask the owner" lines of the template's dialog files, or a duty of the business (a recording notice, a disclaimer).
3. **Dialogs and test cases** are those of the template with the client's words (`nfb-sample-dialogs`). Add what `../../nfb-sample-dialogs/references/situations.md` asks for and the template does not have. The owner approves them as always.
4. **Install the template, write the settings, run the checks** (`nfb-build`). The client's own layer stays **empty**. The addresses from the card go into the notes; until the agent is approved, its messages and reports go only to the testers (`nfb-harness`, "A test agent never reaches a real person").
5. **A wish the template does not know:** first `../../nfb-design/references/standard-first.md`. It stays: `nfb-contract-forge` for that one difference; every line of the layer names its requirement.
6. **Run the test cases.** A defect that another client would meet too goes to Newo (`../../nfb-debug/references/mine-or-the-template.md`), not into this client's layer.

Another client's agent is never the sample: not its contract, not its dialogs, not its name.

Each card below is made from `templates/<name>.manifest.json` in the plugin folder. Do not edit it here: change the manifest, then `python3 scripts/template_cards.py` in the repository.

<!-- card: interview -->

## Card: structured interview

**(planned: not in the standard base yet)**

**It fits when:**

- The agent asks a fixed list of questions in a fixed order.
- People, not the agent, judge the answers.
- The whole interview is in English.

**Not for:**

- Another language than English.
- A talk whose next question depends on the answer.

**It does:**

- Says that it is an AI and that the call is recorded.
- Asks each question word for word, and repeats it when asked.
- Waits through pauses.
- Accepts "I don't know" and "skip".
- Stops at the first wish to stop.
- Keeps a time limit, and lets the person finish the answer.

**It does not:**

- Give a score or an opinion.
- Answer questions about fees or dates.
- Take messages or transfer.
- Go on after a dropped call where it stopped, or keep the answers of that call.

**Languages:**

- English

| Ask the owner | Needed | Without an answer |
|---|---|---|
| The list of questions, in the order and the exact words | yes | no agent |
| The name of the school or company, as people should hear it | yes | no agent |
| Where the answers go: which e-mail address | yes | no agent |
| The greeting: who speaks, that it is an AI, that the call is recorded, "Are you ready to begin?" | yes, show it and get the "yes" | made from the name; without the "yes" no real person is interviewed |
| What happens after the interview, and by which way? The closing says it only when the owner confirms it | no, show it and get the "yes" | the neutral closing, which promises nothing |
| Is there a time limit? | no | no limit |
| May the agent ask one question more about an answer? About which questions, and how many in the whole interview? | no | no further questions |
| The interviewer's name | no | no name: "an AI interviewer" |
| The voice | no | the standard voice |
| The time zone | no | the one of the business address |

**The dialogs:** always IV-01 to IV-09, IV-11; with `follow_ups` IV-12; with `time_limit` IV-10.

<!-- end of card -->

Dialogs: `../../nfb-sample-dialogs/references/templates-interview.md`.

**A person who calls again:** the template has one answer, the interview begins again (IV-11). Tell the owner, and write their "yes" as a requirement; this is the call-back question of `../../nfb-sample-dialogs/references/situations.md`, part 5.

Say to the owner: "The questions are read out as you write them. Please read them aloud once: a question of three sentences is hard to remember on the phone." A long one: recommend to split or shorten it; they decide.

**The people who are interviewed** learn at the start that an AI speaks, that the call is recorded and that people review the answers. The owner checks which rules on recording and on automated interviews apply to them; you give no legal advice. Never leave these sentences out of the greeting.

**What the team gets** (planned): the standard e-mail after the call, with each question and the answer word for word.

Dialogs: `../../nfb-sample-dialogs/references/templates-restaurant.md` (RS), `../../nfb-sample-dialogs/references/templates-restaurant-booking.md` (RB), `../../nfb-sample-dialogs/references/template-dialogs.md` (G).

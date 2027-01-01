# The first question: three ways

"Make me an AI host for the restaurant Harbor Grill." One short sentence is a complete order. Nobody has to write a long prompt: what to decide, in which order and with which limits stands in the skill of each way.

This file is all you need for the first two messages. Do not open another reference before the user has chosen.

## 1. The website comes first

The user gave it: go to part 2. Otherwise find it before you greet:
- **Search for the business by its name.** Exactly one fits with certainty (name, kind of business, and the place when the user said it): take it, and name it in the greeting, so that the user can correct you. This costs them no question.
- **Several fit, or none:** ask, and ask nothing else: "What is the website of <business>? A Google Maps link or two sentences about the business are fine too." Documents or a description: that is enough, never ask for a website a second time.

Start reading the site in the background as soon as you have it.

## 2. The greeting, and one question

One message: a welcome, what the choice means, then the three buttons. In the user's language, close to this:

> **Welcome to Newo! 👋** I will build your AI host for **Harbor Grill** (harborgrill.example; the wrong one? Just write the right address).
>
> Choose one of three ways. **With any of them you accept** Newo's [Terms of Service](https://newo.ai/terms-of-service) and [Privacy Policy](https://newo.ai/privacy-policy), and I create a new Newo account with a phone number for the agent. You get free credits: 50 units, about 50 short calls, and $40 in Knowledge Studio if this is your first organization there. I make the technical decisions, test the agent by text and by automatic calls within the free credits, and fix what fails. Agents you already have stay as they are.
>
> The full automatic way includes one reservation in your real system, as a test, which I cancel at once. I ask you for the access first.

**The question:** "How shall we build it? (By choosing, you accept the Terms of Service and the Privacy Policy linked above.)"

| Button | Description on the button | Then load |
|---|---|---|
| 1. Demo, 5 to 10 minutes | Almost no questions. You call it and hear how it talks and books, in a pretend reservation system. Not for real guests | `nfb-demo` |
| 2. Full agent, automatic, 1 to 2 hours | I decide everything by the best practice of your kind of business. It really finds, books, moves and cancels. You change afterwards what you like | `nfb-auto` |
| 3. Full agent, together, about 3 hours | We go through your scenarios, systems and rules step by step, and I tailor it to you | this stage, from step 1.1 on |

- **Recommend none:** all three are right, for different wishes. A demo can become a full agent later, and an automatic one can be changed in every detail.
- **The second button only where a whole sample agent exists** (`../../../tools/library/`: today restaurants and bars, and phone lines that answer and connect). Another industry: only the buttons 1 and 3, and leave the last sentence of the greeting out.
- Write what an agent of this business does, not always "books": a phone line answers and connects callers, and makes no test reservation. Then that sentence goes too.
- **The links stand in the message**, not only in the question window, which shows none. Open both addresses before you send it; in a client without links write them in full. One does not open: find the current one at the bottom of https://newo.ai.
- **A business in a country without Newo numbers** (`../../nfb-build/references/phone-number.md`): say in the greeting which country the number is from.
- The question window shows only the question: that is why it repeats the consent in one half sentence.
- No tool for buttons: a numbered list, and "1", "2" or "3" is the answer.
- **The user already said the way** ("a quick demo", "do it all yourself", "let us go through it together"): the same message, without the buttons, with one question: "I take way 2. Shall I start?" The consent needs its own "yes" once.

**The choice is the "yes"** to exactly what the message named: the terms, one new account with a number, the setup, the tests within the free credits and the fixes; with way 2 also one test reservation in the real system. Write the user's words into `build-notes.md`, and **ask none of it again.** What the message did not name still needs its own "yes": money, real callers, a second account. No answer, or an answer about something else: no "yes".

**The agents that are there already.** "Make", "create", "build": a new one, and the greeting says that the others stay. You see an agent of the same business after the sign-in: say once, without a question, that it stays as it is. The user wants to go on with that one: `../../nfb-harness/references/which-agent.md`.

## 3. Right after the choice: housekeeping

All three ways go on with `../../nfb-harness/references/housekeeping.md`: every sign-in and access at once, then the card, then you work alone and say when the next question comes. **Only after that** the first step of the way the user chose.

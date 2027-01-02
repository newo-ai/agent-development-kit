# Step 5.1a: attach your payment method

Two accounts were created: the **agent** (a Newo account) and its **Knowledge Studio** organization. Each has its own payment method. Both start with a free part, and when it is used up, that account stops. So the user hears it at the beginning, not when the agent falls silent in the middle of the tests.

**When:** in the turn in which both accounts exist, right after the message with the agent's name and number (`create.md`, "Name and number at once"). With the three ways it is the second part of the housekeeping (`../../nfb-harness/references/housekeeping.md`, part 3), announced before. Do not wait for the answer: go on working. Say it short; explain only what the user asks about.

## 1. Fill the row

Row `5.1a` of the Implementation Plan, `Attach your payment method`, below 5.1 (a letter, so that 5.2 to 5.4 keep their numbers). Status `In progress`, and in `Materials and links`, with the agent's IDN:

```text
Agent: https://portal.newo.ai/customer/<IDN>/dashboard (menu Billing, Manage Payment Methods)
Knowledge Studio: https://app.knowledge.newo.ai/o/<IDN>/settings/billing
Please attach a payment method in both.
```

Write the addresses out, not behind a word: `tools/book_check.py` looks for both.

## 2. Say it, short

One message, in the user's language, both links in it:

> "One thing for you, about 5 minutes: please add your bank card in both accounts, your agent `<link>` and Knowledge Studio `<link>`. **Nothing is charged for the agent now:** 50 units are free, about 50 short calls, and after them you pay only for what you use (pay as you go). Knowledge Studio gives you $40 to start with and holds $1 for a moment to check the card. I need it to finish the tests without a stop, and an agent for real callers cannot run without it. You can cancel at any time. I go on working meanwhile."

**They do not want to,** and they know what it means: accept it at once. "That is fine. I try to finish with the free credits; it may be enough or not." Then play the most important cases first, text before voice, and say in time when the units run out. No second try before about 20 units.

**Look at the balance before you name a bonus.** The bonus is given once per person, for one organization only, and a new business gets a Knowledge Studio organization of its own. So the user's second organization starts at $0. The amount depends on the day on which the **person** signed up to Knowledge Studio: $40 from 28.12.2026 (UTC) on, $20 before. Take what the billing page of this organization shows; you cannot see it: ask whether this is their first organization there.

No bonus here: leave the bonus out and say "Knowledge Studio starts at $0 for this business, because the sign-up bonus was given to your first one. It needs the payment method before I use anything there that costs money."

## 3. When the user asks

Answer the question that was asked, in two or three sentences. Never the whole list.

| Question | Answer |
|---|---|
| Why two accounts? | The agent takes the calls. Knowledge Studio is the workshop: through it I create, set up and test your agent for you, without you clicking through settings. A large knowledge base is made there too, when you have many articles. |
| What is free? | Agent: 50 units, once. A call of up to 3 minutes is 1 unit, a text chat usually 0.5; tests count. Knowledge Studio: the sign-up bonus, once per person and for one organization only, valid for 90 days from the creation of that organization. It pays for the work on the knowledge base and its tests. |
| What will I pay later for the agent? | On Pay As You Go $0 a month, and the price per unit after the free ones. A monthly plan has a lower price per unit. Read https://newo.ai/pricing on that day, and `../../nfb-test/references/free-units.md`, "Warn". |
| What will I pay later for Knowledge Studio? | No monthly fee: you pay for what is used, for example for building articles, tests and searches. No more tests, and the agent does not search there: nothing is used. The prices are on its page `…/o/<IDN>/settings/prices`; name what stands there, also what is listed as "billing starts later". |
| Will you charge me when I attach the card? | Knowledge Studio: the bank holds $1 for a moment to check the card and releases it. The card is charged only when the balance falls below zero, then at least $20 at a time. Agent, on Pay As You Go: only from the 51st unit on. |
| Am I bound to anything? | No long-term contract. You can cancel at any time. |
| Can I do it later? | Yes, while the free part lasts; I tell you in time. After that the agent does not answer and the tests stop until it is done. |
| Who tests my agent? | I do, by text, and then an automatic test caller of Knowledge Studio that speaks with it and plays your customers. It needs no account and no number of its own; its calls count as calls of your agent, and Knowledge Studio charges them by the minute from its own balance (`../../nfb-test/references/free-units.md`). |

A question that is not in the table: read the price page, or say that you do not know. Never promise an amount.

## 4. What you never do

- Never take card details in the chat, never type them into a page, never choose or buy a plan for the user.
- The payment method is not a "yes" to spend. What a run costs beyond the free part is asked each time (`../../nfb-test/references/run.md`, "Before the run").
- Never stop the work because of this step while the free part lasts.
- Never tell the terms of one account as those of the other: the bonus, the $1 hold and the $20 are Knowledge Studio only.

## 5. When the step is done

- One is attached: Progress 50%, and the row says which one is open. Both: `Done`. The user's word is enough.
- Only the owner of an account can do it. No Billing in the menu of the agent, or a partner pays for the customer: the partner does it; write that into the row.
- Not needed at all (Newo or the partner pays for this account): `Not needed`, with the reason in the row.
- Still open: say it again at about 20 units, at about 40 units, and before 6.2 at the latest. **No real callers before it is done.**
- A demo agent: one line with the link in the hand-over message, and the row stays `Not needed`. The user wants the real agent: this is the first thing you ask (`../../nfb-demo/SKILL.md`, "From the demo to the real agent").

# Free units: warn in time, and look here first when calls stop

A new Newo account starts on Pay As You Go with **50 free units, once**. When they are used up and no payment card is attached, the agent is blocked: no calls, chats or text messages, in or out. **This will happen in every project that tests seriously.** It is not a defect of the agent, the contract or the platform. The user must hear it from you **before** it happens. It is no case for Newo support either: a card solves it.

The payment methods were asked for right after the creation (step 5.1a, `../../nfb-build/references/payment-methods.md`). Both attached: count on, but leave out the warning.

**Test calls use the units of the tested agent.** The automatic test caller belongs to Knowledge Studio and has no account and no units of its own that the user would have to watch.

**An automatic test call also costs money in Knowledge Studio, by the minute.** It is paid from the balance of the Knowledge Studio organization the agent is connected to, not from the agent's units: two accounts, two counts. The price per minute stands on the page `…/o/<IDN>/settings/prices`; read it there on the day of the run, never from memory. Count: calls x about 3 minutes x that price, retests included. A text run with `chat_run.py` has no test caller and so not this cost: one more reason to run by text first.

## Count
| What | Units |
|---|---|
| A call under 30 seconds, or voicemail | 0.2 |
| A call from 30 seconds to 3 minutes | 1 |
| Every further 3 minutes started | +1 |
| A chat or text conversation | 0.5 for up to 15 turns, +0.5 for every further 15 messages of the agent |

Source: [Understand units and usage](https://help.newo.ai/en/articles/15303077-understand-units-and-usage), read on 23.12.2026. It makes no exception for tests: count test calls, test chats, web calls and the user's own calls too.
- The Newo MCP is connected already: `get_customer_usage` gives `unit_balance`, `units_spent` and `subscription`. "No current billing cycle": call it again with `start_at` and `end_at`.
- Otherwise (do not ask for it): Knowledge Studio does not show the balance. Count it from the sessions of the account since it was created (`GET /api/v1/bff/sessions` with `newo_request`; type and length of each), and say "about".
- Write the count into `build-notes.md` after each run, or after every ten calls: `units: about 22 of 50, no card`.

## Warn: at 20 calls, not at 50
**When the agent has had about 20 calls or used about 20 units, tests included, whichever comes first, tell the user in your next message.** Do not wait for the end of the run, and do not stop the run for it. The message, in the user's language:

> "We have used about 22 of the 50 free units of this agent, test calls included. When they run out, it stops answering calls and chats until a payment card is attached. To keep working without a break, please add a card and choose at least Pay As You Go. For regular use a monthly plan costs less per unit. Shall I show you where?"

- **Say it again** at about 40 units, and before a run that needs more units than are left. Such a run does not start before the card is there: offer a shorter one that fits. In between do not repeat it. The user attached a card: write it in `build-notes.md` and stop warning. The card is not a "yes" to spend: past the free units each run needs one (`run.md`, "Before the run").
- **Before the first run**, one sentence in the start message: "The first 50 units are free; this run uses about 12."
- **Prices** only from https://newo.ai/pricing, read again on that day. On 23.12.2026: Pay As You Go $0 a month and $1.75 a unit after the free ones; AI Receptionist $299 a month with 200 units, then $1.50 a unit; so the monthly plan is cheaper from about 170 units a month ($299 / $1.75). On Pay As You Go the card is charged $1.75 at unit 51, then $87.50 for every 50 units, and the rest at the end of the month (the same article): say it when the user asks what will be charged.

**Where the user does it**, in the Newo portal (portal.newo.ai), in the account that needs it:
1. **Billing** in the left menu, the Subscription card, **Manage** (or **Select Subscription**), then the plan ([guide](https://help.newo.ai/en/articles/13786148-activate-your-subscription)).
2. Only the card: **Billing**, **Manage Payment Methods**, **Add New Card** ([guide](https://help.newo.ai/en/articles/16666228-manage-your-payment-methods)).

Only the owner of the account can do it. No Billing in the menu: the account belongs to a partner, and the partner does it. **Never take card details in the chat, and never choose or buy a plan yourself.**

## Calls stopped: the first guess is the units
The signs: the tested agent does not pick up, hangs up at once, or does not answer in the chat; everything worked an hour ago and nothing was changed. **Your first guess is that the free units of the agent are over.** Check it before anything else, before the contract, the connectors and the logs:

1. Stop the run. Place no more calls to "try again".
2. `newo_request` `GET /api/v1/customer/profile`, in the agent's organization. Read `is_blocked`, `agent_status` and `subscription`. A healthy account shows `false` and `active` **(to confirm: what exactly a blocked one shows)**. Then the units, as in "Count".
3. **Blocked, or about 50 units used and no card:** tell the user at once, in one message, what to do:
   > "Your agent has used its 50 free units, so it does not answer any more. Nothing is broken, and nothing is lost. Please attach a card in the Newo portal (Billing), then write "done", and I go on from case 9."

   Do not send the user to Newo support, do not report a platform defect, do not change the agent.
4. You cannot see it for sure (no usage tool, the profile looks healthy, the count is close to 50): still name it first, as a guess, and ask the user to look at Billing.
5. After "done": read the profile again and make **one** probe call or chat. The agent comes back by itself with its number and its settings; no install is needed. Then go on from the first case without a result. An account on a paid plan can also be blocked by a failed payment: [what happens then](https://help.newo.ai/en/articles/16666230-what-happens-if-a-payment-fails).
6. The cases that hit the block are not graded: `BLOCKED (free units used up)`, never Fail. One line in the Implementation Log: when it stopped, when it went on.

**Units and card are fine:** only now look for another cause: what Knowledge Studio says about the case (`test-caller.md`, "A run"), an open session or a line limit, events that are not delivered ("Subscriptions not found", check Z of `../../nfb-build/references/checks-s-ak.md`; that is not a billing message), and then the agent itself.

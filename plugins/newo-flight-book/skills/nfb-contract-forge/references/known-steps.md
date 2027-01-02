# Known steps: how other agents and industries already do it

**READ THIS BEFORE YOU WRITE A CONTRACT.** Almost every dialog is made of small steps that many agents have: a booking, a text, a phone number, a message to the team, a goodbye. Their contract already holds what was learned with real callers. Find each such step, take its shape, and change only the words and what a requirement asks for. Only a step that you find nowhere is written from nothing.

## 1. Make the comparison first

**First the ready blocks** (`blocks.md`): a step that a block covers needs no row here. Go through the sample dialogs, list every other small step, and fill this table in `build-notes.md` **before** the first line of the layer:

| Small step (dialogs) | Where it exists already | What I take | What differs, and which requirement asks for it |
|---|---|---|---|
| Message to the team (SDU-02, SDU-05) | the template's `relay_message`; "Message to the team" below | gate, phrase, the caller's yes | the "yes" is added; the message also holds the order number (R-14) |

Where to look, in this order:

1. **The contract that is installed on this agent:** its tools, gates and scenarios before your layer, and the texts made from them.
2. **The table below:** the same steps in the support, appointment and restaurant contracts of the template. This is how you see other industries without opening their agents.
3. **An earlier agent that the user named as theirs:** read only. Never open another business's agent.

An empty last column is the best result.

## 2. The steps

| Step | What must be known before | The caller's yes | While it runs, and after |
|---|---|---|---|
| **Look up a free time** | the day, and the time or a part of the day; what the industry adds (first visit or not, number of guests) | none: nothing is changed | one short sentence that names the day and time and says that you are checking, with the call; then offer only times that came back |
| **Book** | one exact time that was offered; the fields of the industry | to **this** booking, with day and time said aloud. A yes to a phone number or to a time is not a go-ahead | "I'm submitting your booking right now", with the call; "booked" only after the result |
| **Find an existing booking** | that the caller has one; the platform asks for what is missing | none | "One moment, I'm looking up ..."; read back only what came back |
| **Move a booking** | which booking (found first), one exact new time that was offered | to moving exactly this one to exactly that time | the phrase with the call; then the result as it is |
| **Cancel a booking** | which booking (found first) | to cancelling exactly this one, with weekday, date and time said aloud. It cannot be undone | the same |
| **Message to the team** | what they want, the name, the phone number | to passing on **this** message, read back in a few words | never announce it earlier: the only words about passing it on are the phrase, said with the call. Closed now: say so and when it opens; the team gets it then, with no promise when they answer |
| **Text with a link** | that the caller wants it, and the number it goes to | to the number | "I'm texting you the link right now", with the call; "sent" only after the result, then help with the link; it waits: "in about three minutes" ("After the link" below); it did not go out: say so and offer the message to the team. The number cannot get texts: "No texts on that number" below |
| **A day or a time** ("Friday", "at the weekend", "in the evening") | nothing; a named day is complete | none of its own; weekday and date are said once, in the read-back | the date comes from the computed calendar, never from a question: "A day or a time" below |
| **Phone number** | the caller ID, when there is one | to its last four digits, as a question of its own. No, or no caller ID: ask, read the new number back in full, and wait for the yes | never read out the rest; never a yes from another question. The words of the question: "The number the agent already has" below |
| **Keep a value** (name, date, number of people) | that the caller said it | none | no tool of its own: the value goes into the action as an argument. A noting tool that is really needed: first say back what was heard, then the call (`step-text.md`, "Words before every tool"). Only what was really said, never a guess |
| **Transfer to a person** | that the caller asked for a person, or the situation needs one | the request itself; no second question | before the routing tool: "Got it, Dental. One moment, please."; after its result one sentence that names where the call goes. Nobody answers, closed, or test mode: a line for each |
| **Emergency** | nothing | none | the emergency number first, in the same reply; no advice; then name and number for the team. The rule stands in the scenario that takes the **first** request, and the gate of the message opens in an emergency without a name or a number. The number comes from the setting `project_attributes_setting_emergency_services_number` |
| **End of the call** | nothing is still running | the caller says that there is nothing else | thank and ask "anything else?" in one turn, **without** a goodbye; say goodbye only after the no; the platform hangs up after it |
| **The caller calls again** | what the business wants remembered | that the call is about the unfinished request | a step of its own, which the template does not have: "The caller calls again" below |

_Read from the template's contracts on 26.12.2026. The contract installed on your agent wins when it says more. It says less, for example it has no yes: take the fuller shape from here into your layer, and tell Newo (`../../nfb-debug/references/mine-or-the-template.md`)._

### The number the agent already has

**The rule (Newo, 02.01.2027), for every agent:** the call brings the caller's number along. The agent says only its last four digits and asks whether it may use it, and for what. It never asks for the number as if it did not know it, and never says the rest of the digits. The same when the number is known from an earlier conversation with this person.

A rule such as "do not ask for a number you already have" is not enough: while the number stands in the list of what is still to be collected, the agent asks for it. Do two things:

1. **Take it out of the list.** The step collects only what is really missing: the name, the day, the reason.
2. **Give it a last question of its own, word for word,** after the rest is known and before the action. Say what the number is for, so that the caller knows what they agree to:
   - any purpose: "I see you are calling from the number ending in [last four digits]. May I use it for [what it is for]?"
   - a message to the team: "Can the team reach you on the number ending in [last four digits]?"
   - a restaurant booking: "I see your phone ends in [last four digits]. May I use it for this booking?"
   - a text: "Is the number ending in [last four digits] right for the text?"

They say no: ask for the other number, read it back in full, wait for the yes.

**No number arrived.** This is normal, and by design, in three cases: a web call, a hidden number, a phone line over SIP that does not pass the number on. Only then does the step ask for it, and for all of it: "What is your phone number, with the country code?" Read it back in full and wait for the yes. They leave the country code out: take the one of the business's country, do not ask again. Write this case into the step next to the other one; a step without it leaves the model to guess. **The line never passes a number on:** write the reason into Requirements and its ID into the plan (`no_caller_id`).

In the account: `project_attributes_setting_phone_last4_check_enabled` is `True`, so that the contract itself gives the model the four digits and waits for the yes (`../../nfb-design/references/interview.md`). `contract_forge.py check` is RED when a dialog or a text of the contract asks for the number without looking whether there is one.


### No texts on that number

The team is the last step. The order, one question at a time (why, and the dialogs: `../../nfb-sample-dialogs/references/situations.md`, part 1):

> NO TEXTS ON THAT NUMBER: first ask "Is there another number at hand that can receive texts?" Yes: take it, read it back, and after their yes send the link there. No: ask "Do you have a computer or another device with internet at hand?" Yes: say the short web address from your business facts, slowly and in words, what to press there, and offer to say it once more. No to that as well: take a request for the team, and say "The team will get it, but I can't promise when they get back to you."

- The address stands in the business facts. There is none: leave the second question out of the step.
- A general rule of the template may forbid links in speech. The step then names this one address as the exception.
- The number the link goes to is an argument of the action (`pitfalls.md`, T10).

**(planned: part of the support template, not yet proven in a live call.** The installed contract has these questions already: add nothing.**)**

### After the link

Two results, two ways to go on (why, and the dialogs: `../../nfb-sample-dialogs/references/situations.md`, part 1a):

> THE TEXT HAS BEEN SENT (its result says so): stay with them, one question per turn, and wait for each answer. "Please tell me when you see the text." They see it: "Please tap the link. Does the page open?" It opens: ask whether the page shows what they want, for a booking a free time on the day they named. It does: "Would you like me to stay on the line while you fill in the form, or will you manage on your own?" Never ask for a card number or a password. Nothing free there: offer another day on that page, or a request for the team. As soon as they say that they are fine or will do it later, go to the goodbye. THE TEXT WAITS (the result says that it is queued): ask none of this. Say once: "The text will come in about three minutes. If it hasn't come by then, please call us again."

- It belongs into **every** step that sends a link, not only into the booking.
- The tool has texts of its own for "sent" and "queued". They must say the same (part 4).

**(planned: part of the support template, not yet proven in a live call.** The installed contract has it already: add nothing.**)**

### What may be sent

One general rule says what an agent may send by text message and by e-mail, content and links. **It is no question for the user:** tell them in one line that it holds. Ask only when the business wants something unusual, such as documents or results.

- **May be sent:** anything the business publishes openly (its website and pages, booking, ordering or payment page, menu, price list, address, directions, opening hours, public phone and e-mail); to this person, the details of their own booking, request or order and what they told in this conversation.
- **Never:** anything about another person, except someone this person is booking for in this conversation (a child, family, a guest of their party); card or ID numbers, passwords, codes, health details, internal notes, anything not confirmed.
- **In doubt:** do not send, say so, pass it to the team.

**(planned: the platform holds this rule itself and checks every written text against it.)** So do not copy it into the contract or a step. What goes where, for `sms` and for `email`:

| Setting | What stands in it |
|---|---|
| `project_attributes_setting_<sms or email>_send_information_allowed_content_items` | only what is **different** for this business: more, or less. Nothing different: with the planned check it stays empty |
| `project_attributes_setting_<sms or email>_send_information_allowed_content` | exact wordings and links |

- **Until the check is released** leave in the first setting what the creator wrote there, and add only what the dialogs send and the list does not name: empty, it permits nothing yet.
- An agent that already works for the business keeps its own list, unless the user wants a change.
- The settings only permit. That a text is sent at all is decided by the function (on or off) and the step.

### A day or a time

**A caller names a day in any dialog? Then three things must be there. One missing, and the agent asks for the date again and again, or says a wrong one:**

| What | Where | How to see it |
|---|---|---|
| **The calendar is computed** | the setting `project_attributes_setting_calendar_injection_is_enabled` is `True`. The support template leaves it `False` | read the setting back |
| **It reaches the model** | the block `calendar` in the layout of **every** scenario in which a day is named: `layouts.<layout>.blocks` in the layer (with `_merge: true`, the whole list, `calendar` before `turn_rules`), or `"needs_context": ["calendar"]` on the tool that takes the day | the installed contract, `layouts`; on a call the block is there **and not empty** |
| **A rule what to do with it** | the step that takes the day | the text of the scenario |

The rule, to copy:

> A DAY THEY NAME IS COMPLETE: take its date from your calendar (a weekday alone is the next such day), say weekday and date once when you say the details back, never ask for the date. A ROUGH DAY OR TIME (at the weekend, the end of the week, in the evening): never ask which day exactly; <the sentence for this agent>. A CLOSED TIME: say when it opens and name the nearest open time in the same sentence.

The sentence for this agent, one of four (`../../nfb-sample-dialogs/references/situations.md`, part 4):

- a, a table that needs a clock time: "offer a real day with a clock time from the calendar and the opening hours, then check it"
- b, an appointment from a search: "search that whole part of the day and offer the free times that come back; name no time of your own before that"
- c, a request for the team: "it is complete, pass it on as they said it"
- d, only a link: "ask nothing about the day, send the link"

"Take the day" is not a rule. `contract_forge.py check` prints RED for each of the three. The setting works from the next call on.

### Book in a system

For an agent that sees free times and books them. The dialogs: `../../nfb-sample-dialogs/references/templates-restaurant-booking.md`. Check your step against every part, also when it comes from the template, and keep all of them when you change it:

| Part | How it holds |
|---|---|
| **What is free is worked out by the code,** not by the model | The connection writes one short sentence into a field that the model sees: where the wished time is free, where it is taken, the nearest times there. A model on a call does not compare two lists of twenty times |
| **A refusal says why** | The reason ("taken in that area", "only on the page", "not known") goes into a field of its own, and the step has a way on for each reason. With "failed" alone the agent can only pass it to the team |
| **One attempt, one result** | The later result replaces the earlier one (`answered_by_exclusive` on the tool): after a second, good attempt the first "failed" is gone |
| **Closed is not full** | The opening hours come before the search; the text of the empty answer asks for them as well |
| **No answer is not "nothing free"** | Two lines, one for each |
| **A yes to one thing** | A yes to two times chooses none. A yes to the phone number confirms the number. Only a yes to the last read-back books (part 3) |
| **Not known whether it is booked** | The connection looks the booking up itself. Still not known: the guest is told not to count on it, the team checks, and that time is never sent again |
| **What the system cannot do** | It is off for this provider, and the step says who does it instead |

### The caller calls again

The model sees a short summary of the earlier conversation. Without a step that uses it, the agent asks everything anew. First settle with the business owner whether callers are recognised, and for how long (`../../nfb-sample-dialogs/references/situations.md`, part 5). Then add one sentence at the start of the scenario:

> The earlier conversation ended with an unfinished request: name it with the details already given, and ask whether the call is about that. On a yes, go on from the first thing still missing.

On a no, start as on a first call. Test it with two calls where the second caller does **not** repeat the details; if they do, the call proves nothing.

## 2a. What the template switches off, your dialogs may need

A template carries settings as well as steps, and they fit the usual agent, not yours. "It comes from the template" is no reason. Put every setting that you take over next to the dialogs and ask: **does a line need what this switches off?** Write the ones that differ into the comparison table.

| A dialog has | The setting or part to look at |
|---|---|
| a day or a time of day | the calendar ("A day or a time") |
| "we are open until ...", "closed now" | the blocks for the opening hours and "open now" in the layout |
| a text, a transfer, a booking | the function is on, and its tool is not in `disabled_tools`. For a text or an e-mail also: what may be sent ("What may be sent") |
| a question answered from the knowledge base | the search is on, and there is a base to search |
| a caller who is recognised | the session and memory settings of the call-back dialog |
| a second language | the languages of the account and of both voice connectors; the multilingual switch stays off (`../../nfb-design/references/languages.md`) |

## 3. A yes stands in five places, or it does not hold

An action that sends, books, changes or cancels something needs the yes in all of them. One sentence in a step is not enough: the model follows what stands closest to the call.

| Place in the contract | What it says |
|---|---|
| `commit.after` of the model's tool | "... are known **and** the caller has said yes to passing it on" |
| `consent_arg` of that tool, with its parameter in `schema` (true only after the yes) and its field under `fields` | the yes travels inside the call |
| `confirm_what` of that tool | what is said aloud in the question. The platform makes from it the instruction "ask once, and only after the yes ..." |
| `consent_field` and `consent_refusal` of the action under `platform_tools` | without the yes nothing runs, and the agent hears what to ask. The field is a `signal` of its own for this action, with `latest_turn_only`, and stands in `consume_after_fire`: an old yes never starts a second action |
| the step of the scenario, and the tool's `description` | the same order, in the same words |

The shape to copy: a tool of your own contract that already has it. In the template these are booking, moving and cancelling. The keys and how they merge: `layer-rules.md`.

## 4. Do the texts agree?

For **each** action put its texts side by side: `commit.after`, `description` and its parameters, `confirm_what`, the gate, the step of the scenario. Read them as one instruction and ask:

- Does one say "at once" or "when all are known" and another "after the yes"?
- Do they name the same conditions, in the same order?
- Does one promise what another forbids?

Then read **the texts about the business** (the facts, the FAQ, the business story, the agent's role) with one question: does a sentence there tell the agent to do something? "For large groups collect date, name, phone and e-mail" is an order, and the model follows it instead of the scenario. Look for collect, ask, take, get, confirm, send, transfer, offer. A fact says how the business works ("Large groups are arranged by the team"); what the agent asks stands in the step.

Any "yes, they differ" is fixed **before** the install, at the source of the wrong text. Write "texts agree" for each action into `build-notes.md`.

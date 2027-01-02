# Situations to settle for every agent

The defaults below hold in every industry. The business may choose another way: then its way is a requirement in R1, and the dialog shows that. Otherwise do it like this without a long discussion.

## 1. The caller cannot receive the text

Whenever the agent offers a link by text, some callers are on a landline or have no mobile phone with them. The team is the last step, not the first:

1. **"Is there another number at hand that can receive texts?"** Yes: take it, read it back in full, wait for the yes, send the link **there**.
2. No: **"Do you have a computer or another device with internet at hand?"** Yes: say the short web address, slowly and in words ("example dot com, slash, reservations"), say what to press there, and offer to say it once more.
3. No: take a request for the team, and say honestly that they will get it but that you cannot promise when they answer.

One question at a time, in this order. A caller who says at once "just take a message" gets step 3 at once.

**The short address.** Only one that can be said and remembered: the site's name and one word. Never the long link of a booking system with codes in it. Look for it on the website (a page such as /reservations, /book or /appointments), or ask for it in the interview. The site's name alone is enough when the booking button is easy to see on the first page: then the agent says what to press. There is none: recommend that the business sets one up on its own site (it only has to lead to the booking page); until then leave out step 2. Write the address into the business facts, or the agent has nothing to say.

**Dialogs:** three short ones, G-04 to G-06. **(planned: the support template's own default, not yet proven in a live call.** Look into the installed contract; when it lacks the order, your layer brings it: `../../nfb-contract-forge/references/known-steps.md`, "No texts on that number"**)**

## 1a. The link is out: help the caller to use it

A link that nobody opens is a lost booking. So the agent does not end the call with "the link is on its way". What it says depends on whether the text really left:

**Warm line: the text was sent.** The agent stays and takes the caller to the page, one question per turn, waiting for each answer:

1. "Please tell me when you see the text."
2. "Please tap the link. Does the page open?"
3. "Do you see a free table for tonight at seven?" In general: is what they came for on that page? Nothing free: G-16.
4. "Would you like me to stay on the line while you fill in the form, or will you manage on your own?"
5. The goodbye; or the agent stays and answers questions about the page. It never asks for a card number or a password.

"I'll do it myself", "later", "I'm driving" ends this at once, at any question. A text **without** a link (an address, a confirmation) needs only the first question.

**Cold line: the text waits.** The first text after a long quiet time (about two hours without a call) leaves about three minutes later. The agent says so once and does not keep the caller: "The text will come in about three minutes. If it hasn't come by then, please call us again. Anything else?" It never says "sent", and it does not send again.

**Dialogs:** every agent that sends links gets G-02 (warm), G-17 (cold) and G-18 (the agent stays on the line). Show them to the user with your recommendation, like every added dialog; the contract is made from what they agree to. **(planned: the support template's own words for both lines, not yet proven in a live call.** Until the installed contract has them: `../../nfb-contract-forge/references/known-steps.md`, "After the link"**)**

## 2. The agent uses a phone number

For a booking, a text, a call back or a message to the team. **The number is already there:** the call brings it along. In every dialog of a call the agent says its last four digits and asks for permission: "I see you are calling from the number ending in 0142. May I use it for this booking?" It never asks "What is your phone number?" and never says all the digits; nor does it when the number is known from an earlier call.

Three dialogs, because each shows a fault that the happy path hides:

1. _Another number instead of a yes_ (G-03). The agent asks about the last four digits, and the caller answers with a different number. The agent reads the new number back in full, waits for the yes, and the text or message carries the **new** number (its digits stand in the tool's row).
2. _"The text has not come"_ (G-07). The agent does not say that it is checking, unless a tool can check. It names the last digits of the number the text went to, and offers to send it again or to take another number. The second text does not come either: no third one, but the short address and then the team, as in part 1.
3. _No number arrives_ (G-21): a web call, a hidden number, a phone line that does not pass it on. Only here does the agent ask for the number, for all of it, with the country code. Write into the title why there is none; `tools/contract_forge.py` and the health check read it there.

Ask the business once whether its line passes the caller's number on (SIP lines and some forwardings do not). It never does: a requirement says so, and G-21 becomes the way of every dialog.

## 3. Languages

The languages row of the Requirements tab decides; no second language without a source (`../../nfb-design/references/languages.md`):

| The agent speaks | Dialogs | Greeting |
|---|---|---|
| **one language** | none in another language. They cost tokens and test time and prove nothing | nothing about languages |
| **one more language, often** | at least one in which the caller speaks it **right after the greeting**: the most frequent case (G-12) | recommend one short sentence in that language: "También hablo español. (I also speak Spanish.)" |
| **several or many** | the same, for the most frequent of them. Others only when the business names them as important | recommend one general sentence: "I can speak many languages." The multilingual switch stays off |

- In that dialog the agent answers in the caller's language from its first answer to the goodbye, and the action happens like in the primary language.
- Settle in one question in which language the team wants its messages.
- The call still opens in the primary language. The sentence in the greeting is short and stands at its end, before the question.
- Name a language in the greeting only when the agent was heard speaking it well. Rare languages: `../../nfb-build/references/voice-and-languages.md`, §6.10.
- A caller of a one-language agent speaks another language: the agent says in its own language what it speaks. That needs no dialog.

## 4. Days and times

Callers say "Friday", "at the weekend", "tomorrow evening", "around seven". That is an answer, not a reason for a question.

- **A named day is complete.** Friday is the next Friday. The agent says weekday and date once, when it says the details back, and never asks "Which date is that?"
- **A rough day or time is never answered with "Which day exactly?"** What the agent does instead depends on what it does with the day:

| | The agent | "At the weekend, in the evening" |
|---|---|---|
| a | **books a table or another place that needs a clock time** and checks what is free | offers a real day with a clock time, then checks it: "How about Saturday, January ninth, at seven?" |
| b | **books an appointment from a search** | searches the whole part of the day and offers the free times that came back. It names no clock time of its own before that |
| c | **sends a request that the team arranges** | takes it as it was said: a rough answer is complete. No exact time is offered or asked for |
| d | **only texts a link to a page where the caller chooses** | asks nothing about the day and sends the link |

- **A closed time, for all four:** the agent says when the business is open and names the nearest open time. In c and d it goes on with what the caller then wants.
- **What the caller agreed to is what goes out,** in the check, the booking, the link or the message.
- "Friday" on a Friday, or "next Friday": one question, with both dates in it.

**Dialogs, mandatory for every agent whose callers name a day or a time:** a named weekday (G-02), and three rough ones, each a dialog and a test case of its own: a weekend evening (G-13), a time when the business is closed (G-19), "late" (G-20). Name the template in the source row (`template G-13`): `tools/book_check.py` looks for the three. Which kind the agent is, a to d, stands in the expected behaviour of the case. One really cannot happen here (open day and night): one line in the Implementation Log, `No rough day G-19: <reason>`.

Write the date the agent says as a real one that fits, and say in column F `date as on the day of the call`: the test runs on another day.

**In the contract** this needs more than a sentence: the computed calendar must reach the model (`../../nfb-contract-forge/references/known-steps.md`, "A day or a time"). A right dialog alone does not bring it.

## 5. The caller calls again

**A mandatory call-back dialog.** A caller whose call dropped, or who calls back a few minutes after a finished call, is common, and an agent that does not handle it asks the same questions again. Every agent gets this dialog:
1. **Ask the business owner first, and record the answer as a requirement in R1:** must the agent recognise a caller who calls back shortly after an earlier call, and within what time? If yes: which part of the earlier call must it remember (the caller's name, the request, the fields already collected, the result already given, a promise made), and how does it go on (welcome back and "what else can I help with" after a finished call; carry on from the next open question after a dropped call)? If no: the agent greets as on a first call and the earlier answers are not used.
2. **Write the dialog that follows from the answer.** If the agent recognises the caller: `SDU-NN · CALL BACK` with two short calls from the same number, the first one dropped or finished, the second within the agreed time, with the happy path after the call-back: which facts are carried over (named on their rows, source `remembered` or this conversation), which question is NOT asked again, which line the agent opens with. If it does not: the dialog shows a plain second call that asks again, so the test sheet guards that choice too.
3. **Derive from it, as for every dialog:** the fields carried over (and their persona scope), the tools and gates that must already be open on the second call, the scenario the second call starts in, and the account settings that switch recognition on or off and set its window (the reconnect and session timeouts, the persona memory of the earlier answers). Read those settings back on the live agent after each apply; a dialog that says "recognised" on an agent whose settings switch it off is a failed install, not a model defect.
4. **Give it a step in the contract.** The template shows the model the earlier conversation, but has no step for it: `../../nfb-contract-forge/references/known-steps.md`, "The caller calls again".
5. **Test it with two calls in ONE test case** (the line between them: `caller-lines.md`; two separate cases are two different people), from the same caller number, the second placed within the window; grade the second call's opening line and the questions it did not ask again.

## 6. Closed now

Callers phone at night and on Sundays, and the agent answers. It says that the business is closed and when it opens, and goes on helping: questions, the link and messages work at any hour. What it does not do: transfer, or promise a call "soon". The message ends with "The team will get it when we open on Monday", without a promise when they answer. One dialog, when the agent takes messages or transfers: G-01 or G-08 at night. An urgent case at night has its own line: who is on duty.

**A transfer at night names who answers.** Somebody is on duty and the agent does connect: the dialog says who it is, "We are closed now. I'm connecting you with our after-hours manager." "We are closed" and then "I'm connecting you with a manager" contradict each other, and the caller does not know whom they will reach. The phrase of the transfer in the contract is the same one; when day and night differ, each has its own.

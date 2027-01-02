# Template dialogs: how to use them, and the general ones

A template dialog shows one situation in the shortest call that carries it: the order of the questions, where the yes stands, what is said at the end. Every new agent starts from them, in every industry, and changes as little as the business asks for: what is common to all agents was already learned there.

**How to use one**

1. Take the dialog of the situation. Put in the business's own words, facts and rules. Keep the order of the questions and the place of the yes, unless a requirement asks for another way.
2. Replace every name and number with those of a test user (Test Users tab). The names here are examples.
3. `→` marks an action. In the tab it becomes a tool call and its result, with the real tool of the installed contract, on rows of their own (`writing-dialogs.md`).
4. **Write the whole call,** from the greeting to the goodbye. Where a template starts in the middle, the lines before it are those of the dialog it names or of your main dialog.
5. Write the title and source row: `Synthetic - template G-04, covers R-08`, or the real call when there is one.
6. `<...>` in an agent's line is a fact of this business: fill it in. In a caller's line there is never one.
7. The agent speaks another language: write the lines in it, with the English translation in brackets.
8. **Put the reactions in:** joy about a guest, a congratulation, regret. The general dialogs below show the order of the questions and leave most of them out; which reaction fits where: `warm-speech.md`.

The lines are proposals, not proven texts. The user approves each dialog that stays.

**The industry files.** Each begins with a list of the situations, the usual order first. Read the one that fits, and the nearest other one:

| Business | Read | Nearest |
|---|---|---|
| restaurant, bar, café | `templates-restaurant.md` | `templates-other.md`, Hotels |
| practice, hairdresser, physiotherapist, others with appointments | `templates-clinic.md` | `templates-home-services.md` when calls are urgent |
| repair or cleaning at the customer's place | `templates-home-services.md` | `templates-clinic.md` when the agent books |
| workshop where customers bring the thing (cars, bicycles, phones) | `templates-clinic.md` (the appointment) | `templates-other.md`, Shops; G-15 ("Is it ready?") |
| a fixed list of questions to an applicant (admissions, a first interview) | the dialogs of the sample `interview/fixed-questions` (`../../nfb-harness/references/samples.md`) | none: the general dialogs do not fit |
| any business with a chat on its website, **in addition** | `templates-chat.md` | none |
| shop, hotel, property, law office, insurance, support desk, phone menu, outbound calls | `templates-other.md` | the file its rows name |

## The general situations

| ID | Situation | Take it when |
|---|---|---|
| G-01 | A message to the team | always |
| G-02 | A link by text, warm line; a named weekday | the agent sends links |
| G-03 | Another number instead of a yes | the agent uses a phone number |
| G-04 | No texts here: another number | the agent sends links |
| G-05 | No texts here: the short address by voice | the agent sends links and there is a short address |
| G-06 | No texts, no internet: the team | the agent sends links |
| G-07 | The text has not come | the agent sends texts |
| G-08 | The caller wants a person: asked once what it is about | always; with or without a transfer |
| G-09 | A question the agent cannot answer | always |
| G-10 | The caller changes their mind | the agent takes several details |
| G-11 | The call drops, the caller calls again | always, after the owner's answer (`situations.md`, part 5) |
| G-12 | A second language right after the greeting | the agent has a second language |
| G-13 | A rough day: "at the weekend, in the evening" | **always when callers name a day or a time** |
| G-14 | Not for this business: a wrong number, a sales call | the business gets such calls |
| G-15 | "Is it ready?", "Where is it?" | customers wait for something, and the agent cannot see it |
| G-16 | The page shows nothing that suits | the agent sends links to a booking page |
| G-17 | A link by text, cold line: it comes in about three minutes | the agent sends texts |
| G-18 | The agent stays on the line while the caller fills in the form | the agent sends links to a page with a form |
| G-19 | A time when the business is closed: "in the morning" | **always when callers name a day or a time** |
| G-20 | "Late" | **always when callers name a day or a time** |
| G-21 | No number arrives: a web call, a hidden number | the agent uses a phone number |

Add from your own knowledge of the business: an emergency (`templates-clinic.md`, C-05; `templates-home-services.md`, H-02), an unhappy caller, silence, an interruption.

## G-01 · A message to the team

```
A: Thank you for calling <business>. This is <agent>. How can I help you?
U: I have a question about my last invoice, somebody should call me.
A: Of course. What is the question about the invoice, in a few words?
U: There is a delivery fee on it that I did not order.
A: And your name, please?
U: Olivia Reed.
A: Can the team reach you on the number ending in 0101?
U: Yes.
A: So the team should call you about a delivery fee that you did not order. Shall I pass this on?
U: Yes, please.
A: I'm passing your message to the team right now.
→ message to the team: the fee, Olivia Reed, number from caller ID
A: Your message is with the team. Is there anything else I can help you with?
U: No, thank you.
A: Thank you for calling. Goodbye!
```

## G-02 · A link by text, warm line; a named weekday

```
A: Thank you for calling <business>. How can I help you?
U: I'd like to come in on Friday at eight, two of us.
A: Friday, January eighth, at eight, for two people. I can text you the link to book it. Is the number ending in 0102 right for the text?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID; result: sent
A: The link has been sent. It is booked once you finish on that page. Please tell me when you see the text.
U: Got it.
A: Great. Please tap the link. Does the page open?
U: Yes, it does.
A: Do you see a free time on Friday at eight?
U: Yes, there is one.
A: Would you like me to stay on the line while you fill in the form, or will you manage on your own?
U: I'll do it myself, thank you.
A: Thank you for calling. Goodbye!
```

The questions after the text, and when to stop: `situations.md`, part 1a. "I'll do it myself" already at the first one: straight to the goodbye.

"Friday" is a complete day: no question about the date. The agent says the details back because the business asked for them here. When the page alone takes the day and the number of people, leave them out: "I can text you the link to our booking page. Is the number ending in 0102 right for the text?" Said back, they sound like a booking.

## G-03 · Another number instead of a yes

As G-02 up to the question about the number:

```
A: Is the number ending in 0103 right for the text?
U: Send it to 650 555 0133.
A: That is 650 555 0133. Is that right?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to 650 555 0133; result: sent
A: The link has been sent to the number ending in 0133. Please tell me when you see the text.
```

Then as in G-02.

## G-04 · No texts here: another number

```
A: I can text you the link. Is the number ending in 0104 right for the text?
U: This is a landline, it can't get texts.
A: No problem. Is there another number at hand that can receive texts?
U: Yes, my wife's: 650 555 0144.
A: That is 650 555 0144. Is that right?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to 650 555 0144; result: sent
A: The link has been sent to the number ending in 0144. Please tell me when it is there.
U: Yes, my wife has it.
```

Then as in G-02, from "Please tap the link".

## G-05 · No texts here: the short address by voice

```
U: This is a landline, it can't get texts.
A: No problem. Is there another number at hand that can receive texts?
U: No.
A: Do you have a computer or another device with internet at hand?
U: Yes, my laptop.
A: Then open <example dot com, slash, reservations>. Press "<Book>" there and choose the day. Shall I say the address once more?
U: Yes, please.
A: <example dot com, slash, reservations>. Did it open?
U: Yes, I see it.
A: Very good. It is booked once you finish on that page. Anything else?
U: No, thanks.
A: Thank you for calling. Goodbye!
```

## G-06 · No texts, no internet: the team

```
A: Is there another number at hand that can receive texts?
U: No, only this one.
A: Do you have a computer or another device with internet at hand?
U: No.
A: Then I'll take your request for the team. What name is it for?
U: Noah Carter.
A: Can the team reach you on the number ending in 0106?
U: Yes.
A: So, two people on Friday, January eighth, at eight, for Noah Carter. Shall I pass this on?
U: Yes.
A: I'm passing your request to the team right now.
→ message to the team: 2 people, Friday January 8, 8 PM, Noah Carter, number from caller ID
A: The team has your request. It is not a booking yet, and I can't promise when they get back to you. Anything else?
U: No.
A: Thank you for calling. Goodbye!
```

## G-07 · The text has not come

After the text went out:

```
A: The link has been sent. Please tell me when you see the text.
U: Nothing has come yet.
A: I sent it to the number ending in 0107. Shall I send it again, or to another number?
U: Again, please.
A: I'm texting you the link right now.
→ text with the link, again; result: sent
A: I've sent it once more. Please tell me when you see it.
U: Now it's here. I'll do the rest myself, bye.
A: Thank you for calling. Goodbye!
```

The second one does not come either: go on as in G-05, then G-06.

## G-08 · The caller wants a person

The caller only asks for a person and gives no reason: the agent asks once what it is about, and says what it can do itself. Two dialogs, no more.

**The agent can do it:** the talk goes on in the dialog that already exists for that reason.

```
A: Thank you for calling <business>. How can I help you?
U: Hi, can I speak to a person, please?
A: Of course! May I ask what it's about? I can <book a table> or answer most questions right away.
U: Oh, good. I'd like a table for four next Tuesday at six.
→ on as in the dialog of a new booking, from the second line
```

**The agent cannot do it, or the caller does not want to say:** connected at once.

```
U: Hello, can I talk to someone?
A: Of course! May I ask what it's about? I can <book a table> or answer most questions right away.
U: I'd rather not explain. Just connect me, please.
A: I'm transferring you to our team now.
→ transfer
```

- **Never a third dialog.** Do not write "a person, then a question", "a person, then a cancellation" and so on. In the contract the question is one general rule in front of the scenarios; the answer is then handled by the scenario that is there and tested.
- **Once.** No reason, a second request or the key 0: connect, with no other question, not even "shall I connect you?".
- **Not asked at all** when the reason is already said, the caller names a person or a department, complains, has an emergency or cannot hear the agent.
- The question does not say "I can connect you": on some lines such words start the transfer.
- An owner who wants every such caller connected at once: leave the question out, and the second dialog begins with the transfer.

What follows depends on the transfer. Nobody answers: "Nobody can take the call right now. Shall I take a message for them?", then as in G-01. Outside the hours of the transfer, after the same question: "I can't connect you right now, but I can pass a message to the team." No transfer at all: "I can't transfer calls, but I can pass a message to the team. What is it about?" Never "right now" when it is never possible.

## G-09 · A question the agent cannot answer

```
U: Do you also have it in a version for left-handed people?
A: I don't have that information. Shall I pass your question to the team, so that somebody gets back to you?
U: No, it's fine, I'll look on the website.
A: All right. Is there anything else I can help you with?
U: No, thanks.
A: Thank you for calling. Goodbye!
```

## G-10 · The caller changes their mind

```
A: Friday, January eighth, at six, for two people. Is the number ending in 0110 right for the text?
U: Oh wait, make it eight o'clock, and we'll be three.
A: Friday at eight, for three people. Is the number ending in 0110 right for the text?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID
```

A change is not a yes to the number: the question comes again.

## G-11 · The call drops, the caller calls again

```
A: Friday, January eighth, at eight, for two people. Is the number ending in 0111 right for the text?
[The line drops. The caller calls back 20 s later from the same number, +1 650 555 0111.]
A: Welcome back. You wanted to come on Friday at eight, with two people. Are you calling about that?
U: Yes.
A: Is the number ending in 0111 right for the text?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID
A: The link has been sent. Please tell me when you see the text.
```

Then as in G-02. "No, something else": the agent goes on as on a first call. The first call was finished: "Welcome back. What else can I help you with?" The owner wants no recognition: the second call starts as a first one.

## G-12 · A second language right after the greeting

```
A: Thank you for calling <business>. También hablo español. (I also speak Spanish.) How can I help you?
U: Hola, quiero hacer una cita. (Hello, I'd like to make an appointment.)
A: Claro. ¿Para qué día le gustaría? (Of course. Which day would you like?)
U: Para el viernes por la mañana. (Friday morning.)
```

Then the main dialog of this agent to its end, every line in the caller's language.

## G-13 · A rough day

```
U: I'd like to come at the weekend, in the evening, two of us.
A: How about Saturday, January ninth, at seven?
U: Rather Sunday.
A: Sunday, January tenth, at seven, for two people?
U: Yes, that's good.
```

This is kind a of `situations.md`, part 4: a table needs a clock time, so the agent offers a day **and** a time, and the caller corrects it. The check carries what the caller agreed to: Sunday, January tenth, 7 PM, two people. The other kinds:

```
b, an appointment from a search:
U: Friday, some time in the morning.
A: I'm looking at Friday morning, January eighth.
→ free times: Friday January 8, morning
A: I have nine o'clock or ten thirty. Which would you like?

c, a request that the team arranges:
U: At the end of the week, rather in the morning.
A: The end of the week, in the morning. And your name, please?

d, only a link:
U: At the weekend, in the evening.
A: I can text you the link to choose your day. Is the number ending in 0113 right for the text?
```

Never "Which day exactly?", in none of them.

## G-14 · Not for this business

```
A: Thank you for calling <business>. How can I help you?
U: Is this the hardware store on Main Street?
A: No, this is <business>, <what it does in three words>. I can't connect you to them. Is there anything I can do for you here?
U: No, sorry. Bye.
A: No problem. Goodbye!
```

A seller: "Thank you, but we take no offers on this line." No name, no number and no message to the team, also when they ask for the manager.

## G-15 · "Is it ready?"

The agent cannot see repairs, orders or results:

```
A: Thank you for calling <business>. How can I help you?
U: Is my bike ready? I brought it in on Tuesday.
A: I can't see the repairs myself, but I can ask the team to call you about it. What name is it under?
U: Grace Turner.
A: Can the team reach you on the number ending in 0115?
U: Yes.
A: So the team should tell you if your bike from Tuesday is ready. Shall I pass this on?
U: Yes, please.
A: I'm passing your message to the team right now.
→ message to the team: is the bike brought in on Tuesday ready?, Grace Turner, number from caller ID
A: The team has your question. I can't promise when they get back to you. Anything else?
U: No, thanks.
A: Thank you for calling. Goodbye!
```

When this is the most frequent call, tell the user: here a connected system helps most (`../../nfb-plan/references/phases-and-levels.md`). With one, the caller is identified first and the agent says what the system returned.

## G-16 · The page shows nothing that suits

The caller has the page open (G-02):

```
A: Do you see a free time on Friday at eight?
U: No, there is nothing free on Friday.
A: I'm sorry. Would another day work, or shall I pass your request to the team?
U: Pass it on, please.
```

Then the name, the number, the read-back and the yes as in G-06. Never a second link to the same page.

## G-17 · A link by text, cold line

As G-02 up to the yes to the number:

```
A: I'm texting you the link right now.
→ text with the link to the number from caller ID; result: queued, it leaves in about three minutes
A: The text will come in about three minutes. If it hasn't come by then, please call us again. Anything else?
U: No, that's fine.
A: Thank you for calling. Goodbye!
```

Not "sent", no second try, and no waiting on the line.

## G-18 · The agent stays on the line

As G-02 up to the last question:

```
A: Would you like me to stay on the line while you fill in the form, or will you manage on your own?
U: Please stay with me.
A: Of course, I'm here. Take your time and ask me anything about the page.
[the caller fills in the form, about 20 seconds of silence]
U: Okay, done. It says it's booked.
A: Wonderful. Is there anything else I can help you with?
U: No.
A: Thank you for calling. Goodbye!
```

The silence is part of the test: after some seconds without a word the platform asks whether the caller is still there, and after several such questions it can end the call. Listen to this dialog in a voice call before you promise it.

## G-19 · A time when the business is closed

The business opens at five in the afternoon, and the agent books (kind a):

```
U: A table for two on Friday, in the morning.
A: We open at five on Fridays. How about Friday, January eighth, at five?
U: Then at six.
A: Friday, January eighth, at six, for two people?
U: Yes.
```

The nearest open time is offered at once, in the same sentence as the reason. Never "What time would you like instead?", and never "nothing is free": that sounds as if the business were full.

## G-20 · "Late"

The business closes at ten, the last visit starts at nine, and the agent books (kind a):

```
U: Can we come on Friday, late?
A: Our last tables are at nine. How about Friday, January eighth, at nine?
U: Perfect.
```

"Late", "early", "after work", "around noon" are never a reason to ask for the exact time. Kind b searches the end of the day, c passes "late" on, d sends the link. The last and the first time come from the business (kitchen hours, last appointment), not from the closing hour alone: ask the owner.

## G-21 · No number arrives: a web call

The title says why there is none. Everywhere else the agent offers the number by its last four digits.

```
A: And the last question: what is your phone number, with the country code?
U: Plus one, 650 555 0142.
A: Plus one, six five zero, five five five, zero one four two. Is that right?
U: Yes.
A: Thank you, Jordan. I'm passing your message to the team right now.
→ message to the team with phone=+1 650 555 0142; result: passed on
```

They leave the country code out: the agent takes the one of the business's country and does not ask again. In the chat a typed number is not read back (`templates-chat.md`).

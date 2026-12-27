# Template dialogs: how to use them, and the general ones

A template dialog shows one situation in the shortest call that carries it: the order of the questions, where the yes stands, what is said at the end. Every new agent starts from them, in every industry, and changes as little as the business asks for: what is common to all agents was already learned there.

**How to use one**

1. Take the dialog of the situation. Put in the business's own words, facts and rules. Keep the order of the questions and the place of the yes, unless a requirement asks for another way.
2. Replace every name and number with those of a test user (Test Users tab). The names here are examples.
3. `→` marks an action. In the tab it becomes a tool call and its result, with the real tool of the installed contract, on rows of their own (`writing-dialogs.md`).
4. Write the title and source row: `Synthetic - template G-04, covers R-08`, or the real call when there is one.
5. `<...>` in an agent's line is a fact of this business: fill it in. In a caller's line there is never one.
6. The agent speaks another language: write the lines in it, with the English translation in brackets.

The lines are proposals, not proven texts. The user approves each dialog that stays.

**The industry files:** `templates-restaurant.md`, `templates-clinic.md`, `templates-home-services.md`, `templates-other.md`. Each begins with a list of the situations of that industry, the usual order first. Read the one that fits, and the nearest other one: a hotel has a restaurant's bookings, a clinic has a repair service's urgent calls.

## The general situations

| ID | Situation | Take it when |
|---|---|---|
| G-01 | A message to the team | always |
| G-02 | A link by text, a named weekday | the agent sends links |
| G-03 | Another number instead of a yes | the agent uses a phone number |
| G-04 | No texts here: another number | the agent sends links |
| G-05 | No texts here: the short address by voice | the agent sends links and there is a short address |
| G-06 | No texts, no internet: the team | the agent sends links |
| G-07 | The text has not come | the agent sends texts |
| G-08 | The caller wants a person | always; with or without a transfer |
| G-09 | A question the agent cannot answer | always |
| G-10 | The caller changes their mind | the agent takes several details |
| G-11 | The call drops, the caller calls again | always, after the owner's answer (`situations.md`, part 5) |
| G-12 | A second language right after the greeting | the agent has a second language |
| G-13 | A rough day | the agent takes days or times |
| G-14 | Not for this business: a wrong number, a sales call | the business gets such calls |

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

## G-02 · A link by text, a named weekday

```
A: Thank you for calling <business>. How can I help you?
U: I'd like to come in on Friday at eight, two of us.
A: Friday, January first, at eight, for two people. I can text you the link to book it. Is the number ending in 0102 right for the text?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID
A: The link is on its way. It is booked once you finish on that page. Anything else?
U: No, that's all.
A: Thank you for calling. Goodbye!
```

"Friday" is a complete day: no question about the date.

## G-03 · Another number instead of a yes

As G-02 up to the question about the number:

```
A: Is the number ending in 0103 right for the text?
U: Send it to 650 555 0133.
A: That is 650 555 0133. Is that right?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to 650 555 0133
A: The link is on its way to the number ending in 0133. Anything else?
U: No, thanks.
A: Thank you for calling. Goodbye!
```

## G-04 · No texts here: another number

```
A: I can text you the link. Is the number ending in 0104 right for the text?
U: This is a landline, it can't get texts.
A: No problem. Is there another number at hand that can receive texts?
U: Yes, my wife's: 650 555 0144.
A: That is 650 555 0144. Is that right?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to 650 555 0144
A: The link is on its way to that phone. Anything else?
U: No, thank you.
A: Thank you for calling. Goodbye!
```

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
A: So, two people on Friday, January first, at eight, for Noah Carter. Shall I pass this on?
U: Yes.
A: I'm passing your request to the team right now.
→ message to the team: 2 people, Friday January 1, 8 PM, Noah Carter, number from caller ID
A: The team has your request. It is not a booking yet, and I can't promise when they get back to you. Anything else?
U: No.
A: Thank you for calling. Goodbye!
```

## G-07 · The text has not come

After the text went out:

```
A: The link is on its way. Anything else?
U: Nothing has come yet.
A: I sent it to the number ending in 0107. Shall I send it again, or to another number?
U: Again, please.
A: I'm texting you the link right now.
→ text with the link, again
A: I've sent it once more. Anything else?
U: Now it's here. Thanks, bye.
A: Thank you for calling. Goodbye!
```

## G-08 · The caller wants a person

```
A: Thank you for calling <business>. How can I help you?
U: I want to talk to a person.
A: I'm transferring you to our team now.
→ transfer
```

The second half depends on the transfer. Nobody answers: "Nobody can take the call right now. Shall I take a message for them?", then as in G-01. No transfer in this phase, or outside its hours: "I can't connect you right now, but I can pass a message to the team. What is it about?"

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
A: Friday, January first, at six, for two people. Is the number ending in 0110 right for the text?
U: Oh wait, make it eight o'clock, and we'll be three.
A: Friday at eight, for three people. Is the number ending in 0110 right for the text?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID
```

A change is not a yes to the number: the question comes again.

## G-11 · The call drops, the caller calls again

```
A: Friday, January first, at eight, for two people. Is the number ending in 0111 right for the text?
[call 1 drops; call 2 starts about 20 seconds later from the same number, +1 650 555 0111]
A: Welcome back. You wanted to come on Friday at eight, with two people. Shall I text the link to the number ending in 0111?
U: Yes.
A: I'm texting you the link right now.
→ text with the link to the number from caller ID
```

The owner wants no recognition: the second call starts as a first one.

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
U: I'd like to come at the weekend, in the evening.
A: Saturday, January second, or Sunday, January third?
U: Saturday.
A: At six or at eight?
U: Eight is good.
```

A request for the team may also go as it was said: "at the weekend, in the evening". Never "Which date exactly?"

## G-14 · Not for this business

```
A: Thank you for calling <business>. How can I help you?
U: Is this the hardware store on Main Street?
A: No, this is <business>, <what it does in three words>. I can't connect you to them. Is there anything I can do for you here?
U: No, sorry. Bye.
A: No problem. Goodbye!
```

A seller: "Thank you, but we take no offers on this line." No name, no number and no message to the team, also when they ask for the manager.

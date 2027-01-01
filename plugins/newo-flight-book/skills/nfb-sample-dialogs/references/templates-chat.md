# Template dialogs: the chat on a website, for every industry

Only when the Requirements have a web chat (Executive Summary, "Channels"). Without one there are no `(T)` dialogs, and the chat version of the contract is off (`../../nfb-contract-forge/references/voice-and-chat.md`, part 2).

**Which dialogs need a `(T)` version.** Go through the finished dialogs of the calls. A chat does these things another way, so each of them needs one:

| In a call | In a chat | Template |
|---|---|---|
| a phone number or an e-mail address is read back | what is typed is exact; the next question follows at once | CH-01 |
| the number of the call is used | there is none: ask for a phone number or an e-mail address, one is enough | CH-01, CH-03 |
| the caller proves who they are | the same questions, one in each message, no read-back; the check starts right after the last answer | CH-02 |
| a link or an address goes out as a text | it stands in the reply | CH-04 |
| a person is asked for, a transfer | nobody can be connected: a request to the team | CH-03 |
| a booking, a cancellation | the same, **with the same question and the same yes** | CH-05 |
| a record is found by the number of the call | a typed number proves nothing: name, day and the last four digits, or the identity check | CH-06 |

**What only a chat has:** several quick messages (CH-07), a correction or a new topic in the middle (CH-08), another language (CH-09), somebody who comes back later (CH-10), a question that the knowledge does not answer (CH-11). Take CH-07 and CH-08 always, the others when they can happen.

A dialog that only answers questions from the knowledge needs no second version. A phone menu has no routing in a chat: there it answers and takes a request (CH-03).

**How the lines look.** The person writes as people type: short, small letters, a typing mistake, several messages in a row. The agent writes the usual way (650 555 0142, 7:30 PM, a full link), one short message, one question. No "thank you for calling", no "stay on the line", no spelled digits, never "let me check" before an answer from the knowledge. **The sentence before `→` is what starts the action,** so it names the action and is not "One moment".

The numbers, the yes and the names follow `template-dialogs.md`, "How to use one". In the sheet: `SDU-04 (T) · ...`, source `Synthetic - template CH-01, covers R-08`.

| ID | Situation | Take it when |
|---|---|---|
| CH-01 | A message to the team, the number is typed | always |
| CH-02 | The identity check in a chat | callers are identified |
| CH-03 | A person is asked for | always |
| CH-04 | A link in the reply | the agent sends links or texts |
| CH-05 | An appointment or a table booked in the chat | the agent books |
| CH-06 | A record they have | the agent looks up, moves or cancels |
| CH-07 | Several messages in a row | always |
| CH-08 | A correction, and a new topic in the middle | always |
| CH-09 | Another language | the agent has a second language |
| CH-10 | Back after a while | the agent takes several details |
| CH-11 | A question without an answer | the agent answers questions |

## CH-01 · A message to the team, the number is typed

```
A: Hi, this is <agent> from <business>. How can I help?
U: question about my last invoice
A: Of course. What is the question, in a few words?
U: theres a delivery fee i didnt order. olivia reed
A: Thank you, Olivia. How can the team reach you: by phone or by e-mail?
U: 6505550101
A: I'm passing your message to the team right now.
→ message to the team: the fee, Olivia Reed, 650 555 0101
A: Your message is with the team. Is there anything else?
U: no thx
A: You're welcome. Have a good day!
```

## CH-02 · The identity check in a chat

```
U: whats the balance on my account
A: I can look that up once I know it's you. What is your full name?
U: Dana Reed
A: Thank you, Dana. What is your date of birth?
U: 4/17/1988
A: And the e-mail address on your account?
U: dana.reed@example.com
A: Thank you - I'm verifying your account right now.
→ identity check: Dana Reed, 1988-04-17, dana.reed@example.com
← passed
A: You're verified. I'm pulling up your balance right now.
→ account record
← balance 240.00, due February 1
A: Your balance is $240.00, due on February 1. Is there anything else?
```
Write a second one in which the check fails: one more try, then a request to the team, and not a word about which answer was wrong. A question about their own record before the check is never answered with a general fact.

## CH-03 · A person is asked for

```
U: can i talk to a human
A: I can't connect you from this chat, but the team can contact you. What is it about?
U: my order never came, its urgent. ben cole ben.cole@example.com
A: I'm sorry about that, Ben. I'm asking our team to contact you right now.
→ request to the team: the order has not come, urgent, Ben Cole, ben.cole@example.com
A: The team has your request. Is there anything else I can do for you?
```
Say when the team answers only if the business has promised a time. An emergency: the emergency number comes first, in the same message.

## CH-04 · A link in the reply

```
U: how do i book
A: You can choose a time here: <https address> Your appointment is booked once you finish on that page.
U: can u text it to me
A: I can't send texts from this chat, but the link stays here: <https address> Is there anything else?
```
The business has decided that a chat may send texts: the second answer asks for the number and sends it.

## CH-05 · An appointment or a table booked in the chat

```
U: need an appointment next tue morning
A: Tuesday, January 12, in the morning - one moment, I'm checking the free times now.
→ free times: January 12, morning
← 9:00 AM, 10:30 AM
A: I have 9:00 AM or 10:30 AM. Which one works for you?
U: 1030
A: What name is it for, and what phone number should we put on it?
U: laura stein 650 555 0144
A: Tuesday, January 12, at 10:30 AM, for Laura Stein. Is everything right?
U: yes
A: I'm booking your appointment right now.
→ booking: January 12, 10:30 AM, Laura Stein, 650 555 0144
← booked
A: It's booked: Tuesday, January 12, at 10:30 AM. Is there anything else?
```
The result has to come without a new message from the person. Play one in which the time was just taken, too.

## CH-06 · A record they have

```
U: whats the time of my appointment, 650 555 0144
A: What name is it under, and for which day?
U: laura stein, tuesday
A: I'm looking up your appointment now.
→ search: Laura Stein, January 12, last four digits 0144
← found: January 12, 10:30 AM
A: Your appointment is on Tuesday, January 12, at 10:30 AM. Would you like to change anything?
```
Health data or an account: the identity check of CH-02 comes first. Nothing found, or only a number and no name: say that you cannot find one with these details, never which detail did not fit.

## CH-07 · Several messages in a row

```
U: hi
U: do you have parking
U: and are u open sunday
A: Hi! Yes, there is free parking behind the building. On Sunday we are open from 10:00 AM to 4:00 PM. What else can I tell you?
```

## CH-08 · A correction, and a new topic in the middle

```
A: How can the team reach you: by phone or by e-mail?
U: 650 555 0109
U: sorry 0190 at the end
U: btw what does a first visit cost
A: Thank you, I have 650 555 0190. A first visit is $80. I'm passing your message to the team right now.
→ message to the team, with 650 555 0190
A: Your message is with the team. Is there anything else?
```
The new number is named once, because there were two. The side question is answered, and the message still goes out.

## CH-09 · Another language

```
A: Hi, this is <agent> from <business>. How can I help?
U: hola, quiero una cita (hi, I want an appointment)
A: ¡Claro! ¿Para qué día? (Of course! For which day?)
```
Only for a language of the Requirements. Another one: say in the agent's language which ones it writes.

## CH-10 · Back after a while

```
[the person wrote name and reason, then nothing for 20 minutes]
U: im back, its 650 555 0101
A: Welcome back, Olivia. I'm passing your message to the team right now.
→ message to the team: the fee, Olivia Reed, 650 555 0101
```

## CH-11 · A question without an answer

```
U: do you take payment in bitcoin
A: I don't have that information. Shall I pass the question to the team?
U: no its ok
A: All right. Is there anything else?
```

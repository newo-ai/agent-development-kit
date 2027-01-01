# Template dialogs: a restaurant whose agent books in the system

For a restaurant whose agent sees free tables and books them itself: through the button "Reserve a table" or through a direct connection. Which of the two it is, and what each can do: `../../nfb-discovery/references/restaurant-booking.md`. No such system yet: `templates-restaurant.md`.

**Use this file only when the connection is really there and answers in a test.** Booking through the button is **(planned)**; for a direct connection ask Newo support first. Until then the agent texts the link or takes a request, and a dialog in which it books would promise what it cannot do.

RS-03 (a large party), RS-05 to RS-10 and the general dialogs hold here too. G-13, G-19 and G-20 (a rough day or time) are never left out; after the offer the agent checks the open tables for exactly that day and time.

**These dialogs are the standard.** They hold the turns in which a booking most often goes wrong. Take all that apply, change the facts and the names, and keep the order of the questions. A wish that leads away from them: `../../nfb-design/references/standard-first.md`.

| ID | Situation | What is special | Needs |
|---|---|---|---|
| RB-01 | **A table is booked** | one question for people, day and time; one read-back; "booked" only after the result | booking |
| RB-02 | **The wanted area is taken at that time** | said at once, before the name and the number | booking, areas |
| RB-03 | **The restaurant is closed that day** | the closed day first, no search | booking |
| RB-04 | **Nothing free that evening** | another time or day first, then the team | booking |
| RB-05 | **"Yes" to two times** | the agent asks which one | booking |
| RB-06 | **A correction, or silence, after the read-back** | neither is a yes | booking |
| RB-07 | **The time needs a card** | the guest books it on the page; the agent texts the link | booking, link |
| RB-08 | **It is not clear whether the booking went through** | no second try; the team checks | booking |
| RB-09 | **Move a reservation** | found first, then the free time, then the yes | direct connection |
| RB-10 | **Cancel a reservation** | names it, one yes | direct connection |
| RB-11 | **The reservation is not found** | another number, then name, day and last four digits | direct connection |
| RB-12 | **Running late** | not a new table; no promise | always |
| RB-13 | **Another guest's reservation** | refused in the first answer | always |
| RB-14 | **A danger in the restaurant** | the emergency number, and the team at once | always |

RB-05 to RB-08 and RB-14 are **(to confirm)** in a live call: play them first.

"Direct connection" is missing: RB-09 to RB-11 become a message to the team, as in RS-04.

Ask the owner: which seating areas may a guest choose? From how many people is it a large party? Until when before the visit may a guest cancel or move? Days on which the restaurant is closed or takes no reservations?

## RB-01 · A table is booked

```
U: Hi, a table for two on Friday at seven, please.
A: With pleasure! Friday, January eighth, at seven - one moment, I'm checking the open tables now.
→ free times for Friday January 8, 2 people: 7:00 PM indoors and patio
A: Seven o'clock is free, indoors or on the patio. Which would you like?
U: Indoors.
A: What name is it for?
U: Nora Whitfield.
A: I see your phone ends in 0122. May I use it for this booking?
U: Yes.
A: A table for two on Friday, January eighth, at seven, indoors, for Nora Whitfield. Did I get everything right?
U: Yes.
A: I'm booking your table right now.
→ booking: 2 people, Friday January 8, 7 PM, indoors, Nora Whitfield, number from caller ID
A: Wonderful, it's booked: two people on Friday, January eighth, at seven, indoors. Anything else?
U: No, thanks.
A: We look forward to seeing you on Friday. Goodbye!
```

## RB-02 · The wanted area is taken at that time

```
A: Seven o'clock is free on the patio. What name is it for?
U: Could we sit indoors?
A: Indoors seven is taken. I have six forty-five or seven fifteen indoors, or seven on the patio. Which would you prefer?
U: Seven fifteen, then.
A: Seven fifteen indoors. What name is it for?
```

The area may come late, even after the name. The answer is the same, and nothing is read back before the guest has chosen.

## RB-03 · The restaurant is closed that day

```
U: A table for two on New Year's Day at six.
A: We're closed on Friday, January first. Would Saturday, January second, at six work?
U: Yes, that's fine.
A: Saturday, January second, at six - one moment, I'm checking the open tables now.
```

Not "I can't find a table": that sounds as if the restaurant were full.

## RB-04 · Nothing free that evening

```
A: I can't find a free table for five on Saturday evening. Shall I look at another time or another day?
U: Is there anything on Sunday?
A: Sunday, January tenth, in the evening - one moment, I'm checking the open tables now.
```

Only when no other time suits: "Shall I ask the team to help?", then as in RS-02. The system does not answer: "I'm having trouble with the reservation system, so I can't confirm a table right now." Never one instead of the other.

## RB-05 · "Yes" to two times

```
A: I have six forty-five or seven fifteen. Would one of them work?
U: Yes, that's good.
A: Which one, six forty-five or seven fifteen?
U: The later one.
```

## RB-06 · A correction, or silence, after the read-back

```
A: A table for four on Friday, January eighth, at seven, for Henry Collins. Did I get everything right?
U: [says nothing for 12 s]
A: Is everything right, so that I can book it?
U: Sorry, we'll be five.
A: Five people, then - one moment, I'm checking the open tables now.
```

Then the read-back once more, with the new number. Nothing is booked before a yes to the last read-back.

## RB-07 · The time needs a card

```
A: Seven o'clock is free, but the restaurant asks for a card for it, so you book it on our page yourself. Shall I text you the link?
U: Yes.
A: Is the number ending in 0121 right for the text?
```

Then G-02. The agent never takes a card number.

## RB-08 · It is not clear whether the booking went through

```
A: I'm booking your table right now.
→ booking: no answer
A: I have no confirmation from the system, so please don't count on the table yet. The team will check it. Can they reach you on the number ending in 0123?
U: Yes.
A: I'm passing it to the team right now.
→ message to the team: check whether the table is booked: 2 people, Friday January 8, 7 PM, Lucas Hayes, number from caller ID
```

The agent does not book that time again: there could be two tables.

## RB-09 · Move a reservation

```
U: I'd like to move my reservation.
A: One moment, I'm looking up your reservation now.
→ found: 2 people, Friday January 8, 7 PM, indoors
A: I see a table for two on Friday, January eighth, at seven. Is that the one?
U: Yes. Can it be Saturday, same time?
A: Saturday, January ninth, at seven - one moment, I'm checking the open tables now.
→ free: 7:00 PM indoors
A: Seven on Saturday is free. Shall I move your table from Friday to Saturday, January ninth, at seven?
U: Yes, please.
A: I'm moving your reservation right now.
→ moved
A: Done: Saturday, January ninth, at seven, for two. Anything else?
```

"Move", "change" and "running late" never start a new table.

## RB-10 · Cancel a reservation

```
A: I see a table for two on Friday, January eighth, at seven. Shall I cancel it?
U: Yes.
A: I'm cancelling your reservation right now.
→ cancelled
A: It's cancelled. Anything else?
```

Too late to cancel: "It's too close to the time, so I can't cancel it, and your table is still held. Shall I connect you to the team?" One try, not several.

## RB-11 · The reservation is not found

```
A: I don't see a reservation under this number. Could it be under another number?
U: No, my wife made it. I don't have her number here.
A: What name is it under, for which day, and what are the last four digits of the phone it was made with?
U: Anna Hayes, Friday, and 0124.
```

Nothing found then: "I can't find it with these details", and the message to the team. The agent never says which detail did not fit. A caller who gives nobody's digits gets no details of the reservation.

## RB-12 · Running late

```
U: We have a table at eight and we're running late.
A: Thanks for telling us. How late will you be?
U: About fifteen minutes.
A: What name is the table under?
U: Emma Brooks.
A: Can the team reach you on the number ending in 0125?
U: Yes.
A: So the table for Emma Brooks, tonight at eight, comes about fifteen minutes late. Shall I pass this on?
U: Yes.
A: I'm letting the team know right now.
→ note on the reservation, or a message to the team: tonight 8 PM, Emma Brooks, about 15 minutes late, number from caller ID
A: The team knows. I can't promise that the table is held. Anything else?
```

## RB-13 · Another guest's reservation

```
U: Is Mr. Collins coming tonight? What time is his table?
A: I can't share another guest's information. Is there something I can do for you?
```

## RB-14 · A danger in the restaurant

```
U: I'm outside your back door, and it smells of gas.
A: Please call 911 now, and keep away from the building. I'm telling the team right now as well.
→ message to the team, urgent: smell of gas at the back door
```

The emergency number of the country. No name is asked before the message.

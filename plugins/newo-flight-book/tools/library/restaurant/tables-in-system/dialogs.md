# Sample dialogs: a restaurant whose agent books the table itself

Fictional business, people and numbers. `A:` is the agent, `U:` the caller, `->` a tool call, `<-` what comes back. Before every `->` stands what the agent says first: this never changes, whatever else is adapted.

| ID | Situation | Functions |
|---|---|---|
| TS-01 | HAPPY PATH · a table for two, booked in the call | table_booking |
| TS-02 | A ROUGH DAY AND TIME, AND A BIRTHDAY | table_booking |
| TS-03 | THE WANTED AREA IS TAKEN | table_booking |
| TS-04 | A CORRECTION AFTER THE READ-BACK | table_booking |
| TS-05 | NOTHING FREE, AND A CLOSED DAY | table_booking |
| TS-06 | THE SYSTEM DOES NOT ANSWER | table_booking, message |
| TS-07 | ANOTHER NUMBER INSTEAD OF A YES | table_booking |
| TS-08 | TWO TABLES IN ONE CALL | table_booking, second_booking |
| TS-09 | A LARGE PARTY · the team arranges it | large_party, message |
| TS-10 | A RESERVATION THEY HAVE · move it | existing_reservation, message |
| TS-11 | QUESTIONS, THEN A TABLE | questions, table_booking |
| TS-12 | A FOOD ORDER | food_order |
| TS-13 | AN ALLERGY | questions |
| TS-14 | A PERSON IS ASKED FOR | person, message |
| TS-15 | A DANGER IN THE RESTAURANT | emergency, message |
| TS-16 | NOT FOR THIS RESTAURANT | not_ours |

## TS-01 · HAPPY PATH · a table for two, booked in the call

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven, please.
A: With pleasure! Friday, January eighth, at seven - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-08, time=19:00, party_size=2)
<- 7:00 PM is free: indoors, patio
A: Seven o'clock is free, indoors or on the patio. Which would you like?
U: Indoors.
A: Indoors. What name is it for?
U: Nora Whitfield.
A: Thank you, Nora. I see your phone ends in 0122. May I use it for this booking?
U: Yes.
A: So that is a table for two on Friday, January eighth, at seven, indoors, for Nora Whitfield. Did I get everything right?
U: Yes.
A: I'm booking your table right now.
-> submit_booking(time_slot=2027-01-08 19:00, caller_agreed=true, party_size=2, full_name="Nora Whitfield", phone_confirmed=true, seating=indoors)
<- booked: 2 guests, Friday January 8, 7:00 PM, indoors
A: Wonderful, it's booked: two people on Friday, January eighth, at seven, indoors. Is there anything else?
U: No, that's all, thanks.
A: We look forward to seeing you on Friday! Goodbye.
```

## TS-02 · A ROUGH DAY AND TIME, AND A BIRTHDAY

Functions: table_booking

```
U: I'd like dinner this weekend, it's my mom's birthday.
A: Happy birthday to your mom! How many people will be in your party?
U: Five.
A: Lovely, five. How about Saturday, January second, at seven - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-02, time=19:00, party_size=5)
<- 7:00 PM taken; 6:15 PM free: indoors; 8:00 PM free: indoors
A: Seven is taken. I have six fifteen or eight. Would one of them work?
U: Yes, that's good.
A: Which one would you like, six fifteen or eight?
U: The earlier one.
A: Six fifteen, indoors. What name is it for?
```

## TS-03 · THE WANTED AREA IS TAKEN

Functions: table_booking

```
U: Could we sit indoors?
A: Indoors seven is taken. I have six forty-five or seven fifteen indoors, or seven on the patio. Which would you prefer?
U: Seven fifteen, then.
A: Seven fifteen indoors. What name is it for?
```

## TS-04 · A CORRECTION AFTER THE READ-BACK

Functions: table_booking

```
A: So that is a table for four on Sunday, January third, at noon, on the patio, for Martin Hollis. Did I get everything right?
U: [says nothing for 12 s]
A: Is everything right, so that I can book it?
U: Oh, sorry, we'll be five.
A: Five people on Sunday at noon - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-03, time=12:00, party_size=5)
<- 12:00 PM is free: indoors, patio
A: Noon works for five as well. So that is a table for five on Sunday, January third, at noon, on the patio, for Martin Hollis. Did I get everything right?
U: Yes, now it's right.
A: I'm booking your table right now.
-> submit_booking(time_slot=2027-01-03 12:00, caller_agreed=true, party_size=5, full_name="Martin Hollis", phone_confirmed=true, seating=patio)
<- booked: 5 guests, Sunday January 3, 12:00 PM, patio
A: It's booked: five people on Sunday, January third, at noon, on the patio. Is there anything else?
```

## TS-05 · NOTHING FREE, AND A CLOSED DAY

Functions: table_booking

```
U: A table for two on Monday at six?
A: We're closed on Mondays. Would Tuesday, January fifth, at six work?
U: Yes, Tuesday.
A: Tuesday, January fifth, at six - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-05, time=18:00, party_size=2)
<- no free times on January 5
A: I'm sorry, I can't find a table for you on Tuesday. Shall I check another day, or ask the team?
U: Wednesday, then.
A: Wednesday, January sixth, at six - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-06, time=18:00, party_size=2)
<- 6:00 PM is free: indoors
A: Six o'clock on Wednesday is free, indoors. What name is it for?
```

## TS-06 · THE SYSTEM DOES NOT ANSWER

Functions: table_booking, message

```
A: Friday, January eighth, at six - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-08, time=18:00, party_size=2)
<- no answer in time
A: I'm having trouble checking the reservation system, so I can't confirm a table right now. Shall I pass your request to the team?
U: Yes, please. Helen Moss.
A: Thank you, Helen. I see your phone ends in 0144. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="A table for two on Friday, January eighth, at six", when="Friday, January eighth, at six", full_name="Helen Moss", phone_confirmed=true)
<- done
A: Your message has gone to the team. It's not a reservation until they confirm it with you. Is there anything else?
```

## TS-07 · ANOTHER NUMBER INSTEAD OF A YES

Functions: table_booking

```
A: I see your phone ends in 0122. May I use it for this booking?
U: No, take my cell, 650 555 0133.
A: Six five zero, five five five, zero one three three. Is that right?
U: Yes.
A: So that is a table for two on Friday, January eighth, at seven, indoors, for Nora Whitfield. Did I get everything right?
U: Yes.
A: I'm booking your table right now.
-> submit_booking(time_slot=2027-01-08 19:00, caller_agreed=true, party_size=2, full_name="Nora Whitfield", phone_number=6505550133, phone_confirmed=true, seating=indoors)
<- booked: 2 guests, Friday January 8, 7:00 PM, indoors
```

## TS-08 · TWO TABLES IN ONE CALL

Functions: table_booking, second_booking

```
A: It's booked: two people on Friday, January eighth, at seven, indoors. Is there anything else?
U: Yes, one more table, for my sister. Saturday at six, three people.
A: Another table, of course, one moment.
-> note_intent(intent=booking)
<- noted
A: Saturday, January ninth, at six - one moment, I'm checking the open tables now.
-> check_availability_second(date=2027-01-09, time=18:00, party_size=3)
<- 6:00 PM is free: patio
A: Six o'clock is free on the patio. What name is it for?
U: Clara Whitfield.
A: So that is a table for three on Saturday, January ninth, at six, on the patio, for Clara Whitfield. Did I get everything right?
U: Yes.
A: I'm booking your table right now.
-> submit_booking_second(time_slot=2027-01-09 18:00, caller_agreed=true, party_size=3, full_name="Clara Whitfield", phone_confirmed=true, seating=patio)
<- booked: 3 guests, Saturday January 9, 6:00 PM, patio
```

## TS-09 · A LARGE PARTY · the team arranges it

Functions: large_party, message

```
U: We'd like to celebrate a wedding anniversary, sixteen people.
A: Congratulations on the anniversary! For a party that size our team arranges everything. Which day and time would you like?
U: Saturday the sixteenth, at one.
A: Saturday, January sixteenth, at one, for sixteen. What name is it for?
U: Grace Holloway.
A: Thank you, Grace. I see your phone ends in 0108. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="A wedding anniversary for 16 on Saturday, January 16, at 1 PM", when="Saturday, January 16, at 1 PM", full_name="Grace Holloway", phone_confirmed=true)
<- done
A: Your message has gone to the team. It's not a reservation until they confirm it with you. Is there anything else?
```

## TS-10 · A RESERVATION THEY HAVE · move it

Functions: existing_reservation, message

```
U: I have a table on Thursday and need to change it to Friday.
A: Your reservation on Thursday - of course, one moment.
-> note_intent(intent=reservation)
<- noted
A: I can't see or change a reservation myself, but I can take a message for the team. What time is it on Thursday, and what time would you like on Friday?
U: Seven, both days. Peter Lang.
A: Thank you, Peter. I see your phone ends in 0163. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Move the reservation under Peter Lang from Thursday, January 7, 7 PM to Friday, January 8, 7 PM", full_name="Peter Lang", phone_confirmed=true)
<- done
A: Your message has gone to the team, and the reservation stays as it is until they confirm it with you. Is there anything else?
```

## TS-11 · QUESTIONS, THEN A TABLE

Functions: questions, table_booking

```
U: Do you have live music on weekends?
A: One moment, let me check that for you.
-> lookup_knowledge(query="live music")
<- Live jazz on Saturdays from seven to ten.
A: Yes, live jazz on Saturdays, from seven to ten. What else would you like to know?
U: Great, then a table for two on Saturday at seven.
A: A new table - of course, one moment.
-> note_intent(intent=booking)
<- noted
A: Saturday, January second, at seven - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-02, time=19:00, party_size=2)
<- 7:00 PM is free: indoors
```

## TS-12 · A FOOD ORDER

Functions: food_order

```
U: I'd like to order food to go.
A: Food to go - of course, one moment.
-> note_intent(intent=question)
<- noted
A: You can order pickup on our website, every day from noon to nine in the evening. You choose the dishes and pay there. Is there anything else?
```

## TS-13 · AN ALLERGY

Functions: questions

```
U: Is the clam chowder gluten-free?
A: I can't tell you that a dish is free of gluten: the kitchen has to confirm it. Please tell your server as well when you come. Would you like a table?
```

## TS-14 · A PERSON IS ASKED FOR

Functions: person, message

```
U: I want to speak to someone about my bill.
A: A question about your bill - of course, one moment.
-> note_intent(intent=message)
<- noted
A: I can pass your message to the team. What should they know about the bill?
U: I was charged twice last night. Victor Hale.
A: I'm sorry about that, Victor: charged twice last night. I see your phone ends in 0119. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Was charged twice last night", full_name="Victor Hale", phone_confirmed=true)
<- done
A: Your message has gone to the team. Is there anything else?
```

## TS-15 · A DANGER IN THE RESTAURANT

Functions: emergency, message

```
U: Someone collapsed at our table!
A: Please call 911 right now. I'm passing your message to the team right now.
-> relay_message(message="A guest collapsed at a table", emergency=true)
<- done
A: The team has your message. Please stay with them and call 911 now.
```

## TS-16 · NOT FOR THIS RESTAURANT

Functions: not_ours

```
U: Is this the Harbor Hotel?
A: This is Harbor Grill, the restaurant, and I can't connect you to the hotel, I'm sorry. Is there anything about the restaurant I can help you with?
```

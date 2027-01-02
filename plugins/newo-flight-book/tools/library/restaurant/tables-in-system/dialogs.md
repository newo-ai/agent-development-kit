# Sample dialogs: a restaurant whose agent books, finds, moves and cancels tables itself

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
| TS-10 | A RESERVATION THEY HAVE · move it | existing_reservation |
| TS-11 | QUESTIONS, THEN A TABLE | questions, table_booking |
| TS-12 | A FOOD ORDER | food_order |
| TS-13 | AN ALLERGY | questions |
| TS-14 | A PERSON IS ASKED FOR | person, message |
| TS-15 | A DANGER IN THE RESTAURANT | emergency, message |
| TS-16 | NOT FOR THIS RESTAURANT | not_ours |
| TS-17 | A RESERVATION THEY HAVE · cancel it | existing_reservation |
| TS-18 | A RESERVATION THEY HAVE · is it there? Found under another number | existing_reservation |
| TS-19 | A RESERVATION THEY HAVE · not found at all | existing_reservation, message |
| TS-20 | A RESERVATION THEY HAVE · too close to its time | existing_reservation |
| TS-21 | A GUEST IS RUNNING LATE | message |
| TS-22 (T) | IN THE CHAT · a table for two, booked in the chat | table_booking |
| TS-23 (T) | IN THE CHAT · several messages in a row, a correction, a question in the middle | table_booking, questions |
| TS-24 (T) | IN THE CHAT · a reservation they have · found by name, day and four digits, then cancelled | existing_reservation |
| TS-25 (T) | IN THE CHAT · only a number: nothing is said about a reservation | existing_reservation |
| TS-26 (T) | IN THE CHAT · a person is asked for | person, message |
| TS-27 (T) | IN THE CHAT · a second table | second_booking |
| TS-28 | NO NUMBER ARRIVES · a web call | table_booking |

`(T)` after the number: the dialog of a chat on the website, written as people type. They belong to the agent only when its Requirements have a web chat; without one leave them out.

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

Functions: existing_reservation

```
U: I have a table on Thursday and need to change it to Friday.
A: Your table on Thursday, to Friday - of course, one moment.
-> note_intent(intent=reschedule)
<- noted
A: One moment, I'm looking up your reservation now.
-> find_appointments()
<- found: 2 guests, Thursday January 7, 7:00 PM, indoors, Peter Lang
A: I see a table for two on Thursday, January seventh, at seven, indoors. Is that the one?
U: Yes, same time on Friday.
A: Friday, January eighth, at seven - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-08, time=19:00, party_size=2)
<- 7:00 PM is free: indoors, patio
A: Seven on Friday is free, indoors as well. So your table for two moves from Thursday at seven to Friday, January eighth, at seven. Shall I move it?
U: Yes, please.
A: I'm moving your reservation right now.
-> reschedule_appointment(new_time=2027-01-08 19:00, caller_agreed=true)
<- moved: 2 guests, Friday January 8, 7:00 PM, indoors
A: Done, your table is now on Friday, January eighth, at seven, indoors. Is there anything else?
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

## TS-17 · A RESERVATION THEY HAVE · cancel it

Functions: existing_reservation

```
U: I need to cancel my reservation.
A: Cancel your reservation - of course, one moment.
-> note_intent(intent=cancel)
<- noted
A: One moment, I'm looking up your reservation now.
-> find_appointments()
<- found: 2 guests, Friday January 8, 7:00 PM, indoors, Nora Whitfield
A: I see a table for two on Friday, January eighth, at seven. Shall I cancel it?
U: Yes.
A: I'm cancelling your reservation right now.
-> cancel_appointment(caller_agreed=true)
<- cancelled
A: Your table on Friday at seven is cancelled. I hope we see you another time! Is there anything else?
```

## TS-18 · A RESERVATION THEY HAVE · is it there? Found under another number

Functions: existing_reservation

```
U: I never got a confirmation. Is my table booked?
A: Whether your table is booked - one moment.
-> note_intent(intent=booking_question)
<- noted
A: One moment, I'm looking up your reservation now.
-> find_appointments()
<- no reservation found
A: I don't see one under this number. Could it be under another phone number?
U: Maybe my husband's, 650 555 0171.
A: One moment, I'm looking up your reservation now.
-> find_appointments(other_phone=6505550171)
<- found: 4 guests, Sunday January 10, 12:00 PM, patio, Daniel Reed
A: Yes, it's there: a table for four on Sunday, January tenth, at noon, on the patio. Your table is booked. Is there anything else?
```

## TS-19 · A RESERVATION THEY HAVE · not found at all

Functions: existing_reservation, message

```
A: I don't see one under this number. Could it be under another phone number?
U: No, I only have this one.
A: Then tell me, please, the name it is under, its day, and the last four digits of the phone it was made with.
U: Owen Price, this Saturday, 0190.
A: One moment, I'm looking up your reservation now.
-> find_appointments(name="Owen Price", reservation_date=2027-01-09, last_four_digits=0190)
<- no reservation found
A: I can't find it with these details, I'm sorry. Shall I pass a message to the team, so that they look for it?
```

## TS-20 · A RESERVATION THEY HAVE · too close to its time

Functions: existing_reservation

```
A: I see a table for two today at seven. Shall I cancel it?
U: Yes, please.
A: I'm cancelling your reservation right now.
-> cancel_appointment(caller_agreed=true)
<- not cancelled: too close to the time of the reservation
A: I'm sorry, this close to the time the reservation can't be cancelled any more, and your table is still held. Shall I take a message for the team?
```

## TS-21 · A GUEST IS RUNNING LATE

Functions: message

```
U: We have a table at seven and we'll be about twenty minutes late.
A: Twenty minutes late for your table at seven - of course, one moment.
-> note_intent(intent=reservation)
<- noted
A: I'll let the team know. What name is the table under?
U: Peter Lang.
A: Thank you, Peter. I see your phone ends in 0163. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Table today at 7 PM under Peter Lang: they will be about 20 minutes late", full_name="Peter Lang", phone_confirmed=true)
<- done
A: Your message has gone to the team, so they know when you arrive. I can't promise that the table is held. Is there anything else?
```

## TS-22 (T) · IN THE CHAT · a table for two, booked in the chat

Functions: table_booking

```
A: Hi, this is Tess from Harbor Grill. How can I help?
U: table for 2 friday 7pm pls
A: Friday, January 8, at 7:00 PM - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-08, time=19:00, party_size=2)
<- 7:00 PM is free: indoors, patio
A: 7:00 PM is free, indoors or on the patio. Which would you like?
U: inside
A: Indoors it is. What name is it for?
U: Nora Whitfield
A: Thank you, Nora. What phone number should we put on the reservation?
U: 6505550122
A: A table for two on Friday, January 8, at 7:00 PM, indoors, for Nora Whitfield. Did I get everything right?
U: yes
A: I'm booking your table right now.
-> submit_booking(time_slot=2027-01-08 19:00, caller_agreed=true, party_size=2, full_name="Nora Whitfield", phone_number=6505550122, phone_confirmed=true, seating=indoors)
<- booked: 2 guests, Friday January 8, 7:00 PM, indoors
A: Wonderful, it's booked: two people on Friday, January 8, at 7:00 PM, indoors. Is there anything else?
```

## TS-23 (T) · IN THE CHAT · several messages in a row, a correction, a question in the middle

Functions: table_booking, questions

```
U: hi
U: 4 people sunday noon
U: is there parking?
A: Hi! Yes, there is free parking behind the restaurant. Sunday, January 3, at 12:00 PM - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-03, time=12:00, party_size=4)
<- 12:00 PM is free: indoors, patio
A: 12:00 PM is free, indoors or on the patio. Which would you like?
U: patio. sorry we are 5
A: Five people on Sunday, January 3, at 12:00 PM - one moment, I'm checking the open tables now.
-> check_availability(date=2027-01-03, time=12:00, party_size=5)
<- 12:00 PM is free: indoors, patio
A: 12:00 PM works for five on the patio as well. What name is it for?
```

## TS-24 (T) · IN THE CHAT · a reservation they have · found by name, day and four digits, then cancelled

Functions: existing_reservation

```
U: need to cancel my table
A: Cancel your reservation - of course, one moment.
-> note_intent(intent=cancel)
<- noted
A: What name is it under, for which day, and what are the last four digits of the phone number it was made with?
U: nora whitfield, friday, 0122
A: One moment, I'm looking up your reservation now.
-> find_appointments(name="Nora Whitfield", reservation_date=2027-01-08, last_four_digits=0122)
<- found: 2 guests, Friday January 8, 7:00 PM, indoors, Nora Whitfield
A: I see a table for two on Friday, January 8, at 7:00 PM. Shall I cancel it?
U: yes
A: I'm cancelling your reservation right now.
-> cancel_appointment(caller_agreed=true)
<- cancelled
A: Your table on Friday at 7:00 PM is cancelled. I hope we see you another time! Is there anything else?
```

## TS-25 (T) · IN THE CHAT · only a number: nothing is said about a reservation

Functions: existing_reservation

```
U: what time is the reservation for 650 555 0122?
A: Whether there is a reservation - one moment.
-> note_intent(intent=booking_question)
<- noted
A: To look it up I need three things: the name it is under, its day, and the last four digits of that number. What are the name and the day?
U: dont know, its my friends
A: I'm sorry, then I can't share anything about it. Is there anything else I can help with?
```

## TS-26 (T) · IN THE CHAT · a person is asked for

Functions: person, message

```
U: can i talk to a real person about my bill
A: A question about your bill - of course, one moment.
-> note_intent(intent=message)
<- noted
A: I can't connect you from this chat, but I can pass your message to the team. What should they know about the bill?
U: charged twice last night. victor hale, victor.hale@example.com
A: I'm sorry about that, Victor. I'm passing your message to the team right now.
-> relay_message(message="Was charged twice last night", full_name="Victor Hale", email="victor.hale@example.com")
<- done
A: Your message has gone to the team. Is there anything else?
```

## TS-27 (T) · IN THE CHAT · a second table

Functions: second_booking

```
A: Wonderful, it's booked: two people on Friday, January 8, at 7:00 PM, indoors. Is there anything else?
U: one more for sat 6pm, 3 people
A: Another table, of course, one moment.
-> note_intent(intent=booking)
<- noted
A: Saturday, January 9, at 6:00 PM - one moment, I'm checking the open tables now.
-> check_availability_second(date=2027-01-09, time=18:00, party_size=3)
<- 6:00 PM is free: patio
A: 6:00 PM is free on the patio. What name is it for?
U: Clara Whitfield
A: A table for three on Saturday, January 9, at 6:00 PM, on the patio, for Clara Whitfield. Did I get everything right?
U: yep
A: I'm booking your table right now.
-> submit_booking_second(time_slot=2027-01-09 18:00, caller_agreed=true, party_size=3, full_name="Clara Whitfield", phone_confirmed=true, seating=patio)
<- booked: 3 guests, Saturday January 9, 6:00 PM, patio
```

## TS-28 · NO NUMBER ARRIVES · a web call

Functions: table_booking

```
A: 7:00 PM is free, indoors. What name is it for?
U: Nora Whitfield.
A: Thank you, Nora. What is your phone number, with the country code?
U: Plus one, 650 555 0122.
A: Plus one, six five zero, five five five, zero one two two. Is that right?
U: Yes.
A: So that is a table for two on Friday, January eighth, at seven, indoors, for Nora Whitfield. Did I get everything right?
U: Yes.
A: I'm booking your table right now.
-> submit_booking(time_slot=2027-01-08 19:00, caller_agreed=true, party_size=2, full_name="Nora Whitfield", phone_number=16505550122, phone_confirmed=true, seating=indoors)
<- booked: 2 guests, Friday January 8, 7:00 PM, indoors
A: Wonderful, it's booked: two people on Friday, January eighth, at seven, indoors. Is there anything else I can help you with?
```

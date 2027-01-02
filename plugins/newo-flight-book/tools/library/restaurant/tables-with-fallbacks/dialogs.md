# Sample dialogs: a restaurant whose agent books on the reservation page, and has another way when one fails

Fictional business, people and numbers. `A:` is the agent, `U:` the caller, `->` a tool call, `<-` what comes back. Before every `->` stands what the agent says first: this never changes, whatever else is adapted.

The setting of the booking way decides which of them a guest meets: the reservation page on Google (TF-01 to TF-04, TF-18), a link (TF-05), the team (TF-06), a message (TF-07), or the booking system itself (TF-08 to TF-10, TF-19 to TF-23). The contract is the same for all.

| ID | Situation | Functions |
|---|---|---|
| TF-01 | HAPPY PATH · the agent books on the reservation page and tells the outcome on the line | table_booking |
| TF-02 | THE PAGE IS SLOW · nobody waits on the line, the outcome comes by text | table_booking |
| TF-03 | THE PAGE REFUSES · told at once, and finished together by the link | table_booking, link_help |
| TF-04 | NOBODY KNOWS WHETHER IT IS BOOKED · the team checks it, the time is never booked again | table_booking, person |
| TF-05 | BY LINK · the free times cannot be read, the guest books on the page | table_booking, link_help |
| TF-06 | BY THE TEAM · no page works either, the call goes to the restaurant | table_booking, person |
| TF-07 | BY MESSAGE · the last way, the manager takes the wish | table_booking, message |
| TF-08 | IN THE BOOKING SYSTEM · the table is booked at once | table_booking |
| TF-09 | A CARD IS NEEDED · a secure link by text, the agent stays on the line | table_booking, link_help |
| TF-10 | THE BOOKING SYSTEM GIVES AN ERROR · the manager gets the request | table_booking, message |
| TF-11 | A ROUGH DAY, AND THE TIME IS TAKEN | table_booking |
| TF-12 | CORRECTIONS · another phone number, silence, another time after the read-back | table_booking |
| TF-13 | THE WHOLE CALL IN SPANISH, AND A BIRTHDAY | table_booking |
| TF-14 | THE CALL DROPS · the second call goes on where the first one stopped | table_booking |
| TF-15 | A TABLE FOR FOUR BECOMES FIFTEEN · the manager arranges it, nothing is asked twice | large_party, message |
| TF-16 | A COMPANY DINNER FOR 24, IN THE HOURS OF THE MANAGER | large_party, person |
| TF-17 | CATERING · a rough date, the details go to the manager | large_party, message |
| TF-18 | CANCEL A TABLE BOOKED ON THE PAGE · one text, and the guest does it alone | existing_reservation, link_help |
| TF-19 | ASKS FOR A PERSON, SAYS WHY · the agent cancels it itself in the booking system | existing_reservation, person |
| TF-20 | A CANCELLATION FEE · the guest hears it and keeps the table | existing_reservation |
| TF-21 | TWO RESERVATIONS · only one of them is cancelled | existing_reservation |
| TF-22 | MOVE IT TO ANOTHER TIME · the agent does it in the booking system | existing_reservation |
| TF-23 | ANOTHER DAY AND MORE GUESTS, THE TIME IS TAKEN · another free time | existing_reservation |
| TF-24 | BOOKED FROM ANOTHER NUMBER · nothing is told, the manager is offered | existing_reservation, person |
| TF-25 | NO RESERVATION WITH THIS NUMBER · then the team | existing_reservation, person |
| TF-26 | SOMEBODY ELSE'S RESERVATION · no details | existing_reservation |
| TF-27 | QUESTIONS · the website, the menu, and one without an answer | questions, message |
| TF-28 | AN ALLERGY · no promise that a dish is safe | questions |
| TF-29 | FOOD TO ORDER · the link by text, the first text does not come | food_order |
| TF-30 | FOOD TO ORDER · the guest does not wait for the text | food_order |
| TF-31 | FOOD TO ORDER · a landline, the address is said aloud | food_order, no_text |
| TF-32 | A PERSON IS ASKED FOR, WITHOUT A REASON | person |
| TF-33 | RUNNING LATE · straight to the team | person |
| TF-34 | A LOST UMBRELLA, AND NOBODY PICKS UP · a message | person, message |
| TF-35 | A LOST JACKET, AND THE RESTAURANT IS CLOSED | message |
| TF-36 | DANGER · the emergency number first, then the team | emergency, message |
| TF-37 | NO NUMBER ARRIVES · a web call | table_booking |
| TF-38 | A PERSON IS ASKED FOR, AND THE RESTAURANT IS CLOSED | person, message |
| TF-39 | THE TRANSFER DID NOT COME THROUGH · the guest calls again and is connected again | person |
| TF-40 | THE KEY 0, OR "HOSTESS" · the same as asking for a person | person |

## TF-01 · HAPPY PATH · the agent books on the reservation page and tells the outcome on the line

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Nora Whitfield.
A: I see your phone ends in 0122. May I use it for this booking?
U: Yes.
A: Perfect, Nora! A table for two, Friday, January eighth, at seven thirty, under Nora Whitfield. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Nora Whitfield", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
U: No, it's our first time.
A: How wonderful, we can't wait to meet you! How did you hear about us?
U: A friend told me.
A: That's so kind of your friend!
<- booked: Friday, January 8, 7:30 PM, 2 guests. THE LINK IS TEXTED
A: Wonderful news, Nora: your table is booked! You'll get a text message with a link to change or cancel it. We can't wait to welcome you on Friday, January eighth!
U: Thank you, bye.
A: It was a pleasure, Nora. See you soon!
```

## TF-02 · THE PAGE IS SLOW · nobody waits on the line, the outcome comes by text

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Martin Hollis.
A: I see your phone ends in 0123. May I use it for this booking?
U: Yes.
A: Perfect, Martin! A table for two, Friday, January eighth, at seven thirty, under Martin Hollis. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Martin Hollis", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
U: Yes, twice.
A: Welcome back, it's so good to have you with us again! What did you enjoy most last time?
U: The sea bass.
A: A wonderful choice, it's loved by many of our guests!
[40 seconds have passed since the order]
A: It is taking a little longer than usual, so please don't wait on the line. You'll get a text message that says booked or not booked. If no text comes within five minutes, the table is not booked, so please call us again.
U: All right, thanks. Bye.
A: It was a pleasure, Martin. Please keep an eye on your text messages!
[after the call the text comes: BOOKED, or NOT BOOKED! ACTION NEEDED! with the link]
```

## TF-03 · THE PAGE REFUSES · told at once, and finished together by the link

Functions: table_booking, link_help

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Daniel Reyes.
A: I see your phone ends in 0124. May I use it for this booking?
U: Yes.
A: Perfect, Daniel! A table for two, Friday, January eighth, at seven thirty, under Daniel Reyes. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Daniel Reyes", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
U: Yes, once.
A: Welcome back, it's so good to have you with us again! What did you enjoy most last time?
<- failed: NOT BOOKED, THE LINK IS TEXTED
A: I'm so sorry, Daniel, this table is not booked yet. I've just texted you a link where the day, the time and the guests are already filled in. Shall we finish it together now?
U: Yes, I have it here.
A: Please tap the link. The day, the time and the guests are already filled in, so just continue with your name and number there. Does the page open?
U: Yes. It says confirmed.
A: Wonderful, then the table is yours! Is there anything else I can help you with?
U: No, thank you, bye.
A: It was a pleasure, Daniel. See you soon!
```

## TF-04 · NOBODY KNOWS WHETHER IT IS BOOKED · the team checks it, the time is never booked again

Functions: table_booking, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Hannah Cole.
A: I see your phone ends in 0125. May I use it for this booking?
U: Yes.
A: Perfect, Hannah! A table for two, Friday, January eighth, at seven thirty, under Hannah Cole. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Hannah Cole", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
U: No, never.
A: How wonderful, we can't wait to meet you! How did you hear about us?
<- failed: NOT CONFIRMED. It is not known whether the table is booked
A: I'm sorry, Hannah, I have no confirmation for this table yet, so please don't count on it. Our team can check it. Shall I connect you to them?
U: Yes, please.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="a booking without confirmation: Friday, January 8, 7:30 PM, 2 guests")
[the call is put through]
```

## TF-05 · BY LINK · the free times cannot be read, the guest books on the page

Functions: table_booking, link_help

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- other way: BY LINK
A: You can book it on our reservation page, and I can text you the link. Is the number ending in 0122 right for the text?
U: Yes, it is.
A: I'm texting you the link right now. It can take a minute or two to arrive, so please tell me when you see it.
-> send_link(link_for="table", language="English", phone_confirmed=true)
<- sent: the text is on its way
U: I have it.
A: Please tap the link. The day, the time and the guests are already filled in, so just continue with your name and number there. Does the page open?
U: Yes, it does.
A: Wonderful. The table is yours as soon as the page says that it's confirmed.
U: Great, thank you. Bye.
A: It was a pleasure. Have a wonderful evening!
```

## TF-06 · BY THE TEAM · no page works either, the call goes to the restaurant

Functions: table_booking, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Do you have a table for four tonight at eight?
A: Tonight, Saturday, January second, at eight, for four. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-02, time=20:00, guests=4)
<- other way: BY THE TEAM
A: Our team will take your reservation. I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="a table for four tonight at eight")
[the call is put through]
```

## TF-07 · BY MESSAGE · the last way, the manager takes the wish

Functions: table_booking, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'd like a table for two tomorrow at seven.
A: Tomorrow, Sunday, January third, at seven. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-03, time=19:00, guests=2)
<- other way: BY MESSAGE
A: Shall I pass your wish to the manager, who will call you back to confirm it?
U: Yes, please.
A: What's your first and last name, please?
U: Hannah Cole.
A: Can the team reach you on the number ending in 0125?
U: Yes.
A: I'm passing it to the manager right now.
-> relay_message(message="a table for two on Sunday, January 3, at 7 PM", full_name="Hannah Cole", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. It's not a reservation until the team confirms it. Is there anything else I can help you with?
U: No, thank you.
A: It was a pleasure, Hannah. Have a wonderful evening!
```

## TF-08 · IN THE BOOKING SYSTEM · the table is booked at once

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Nora Whitfield.
A: I see your phone ends in 0122. May I use it for this booking?
U: Yes.
A: Perfect, Nora! A table for two, Friday, January eighth, at seven thirty, under Nora Whitfield. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Nora Whitfield", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- booked: Friday, January 8, 7:30 PM, 2 guests. THE SYSTEM TEXTS the confirmation
A: Wonderful news, Nora: your table is booked! OpenTable will text you the confirmation. We can't wait to welcome you on Friday, January eighth!
U: Thank you, bye.
A: It was a pleasure, Nora. See you soon!
```

## TF-09 · A CARD IS NEEDED · a secure link by text, the agent stays on the line

Functions: table_booking, link_help

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: A table for two on Sunday the tenth at eight in the evening, please.
A: I'd love to help you with that! Sunday, January tenth, at eight. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-10, time=20:00, guests=2)
<- free: 8:00 PM is free. CARD NEEDED: $50 per guest when they cancel less than 24 hours before or do not come
A: Good news, eight is free! It needs a card: fifty dollars per guest, charged only if you cancel less than twenty-four hours before or don't come. OpenTable texts you a secure link for the card. Would you like this table?
U: Yes, that's fine.
A: What's your first and last name, please?
U: Victoria Stone.
A: I see your phone ends in 0126. May I use it for this booking?
U: Yes.
A: Perfect, Victoria! A table for two, Sunday, January tenth, at eight, under Victoria Stone. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Victoria Stone", date=2027-01-10, time=20:00, guests=2, phone_confirmed=true, caller_agreed=true)
<- booked, CARD STILL NEEDED
A: Almost done, Victoria: OpenTable is texting you a secure link for the card. The table is confirmed once you enter it there. Please tell me when you see the text.
U: I see it.
A: Please tap the link and enter the card there. Does it say that the table is confirmed?
U: Yes, it's confirmed.
A: Wonderful. See you on Sunday, January tenth!
U: Thank you, bye.
A: It was a pleasure, Victoria. See you soon!
```

## TF-10 · THE BOOKING SYSTEM GIVES AN ERROR · the manager gets the request

Functions: table_booking, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: William Hart.
A: I see your phone ends in 0127. May I use it for this booking?
U: Yes.
A: Perfect, William! A table for two, Friday, January eighth, at seven thirty, under William Hart. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="William Hart", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- failed: no confirmation from the booking system
A: I'm sorry, I have no confirmation from the booking system, so please don't count on this table yet. Shall I pass your request to the manager?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="booking not confirmed: 2 guests, Friday, January 8, 7:30 PM", full_name="William Hart", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. It's not a reservation until the team confirms it. Is there anything else I can help you with?
U: No, that's it.
A: It was a pleasure, William. Have a wonderful evening!
```

## TF-11 · A ROUGH DAY, AND THE TIME IS TAKEN

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'd like to come at the weekend, in the evening. There are five of us.
A: I'd love to help you with that! How about Saturday, January ninth, at eight?
U: Yes, that sounds good.
A: Saturday, January ninth, at eight. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-09, time=20:00, guests=5)
<- full: 8:00 PM is taken. Free: 6:15 PM, 9:30 PM
A: Eight o'clock is taken. I have six fifteen or nine thirty. Which would you prefer?
U: Yes, that works.
A: Which one would you like, six fifteen or nine thirty?
U: The earlier one.
A: Six fifteen it is! What's your first and last name, please?
U: Carlos Medina.
A: I see your phone ends in 0128. May I use it for this booking?
U: Yes.
A: Perfect, Carlos! A table for five, Saturday, January ninth, at six fifteen, under Carlos Medina. Shall I book it?
U: Yes.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Carlos Medina", date=2027-01-09, time=18:15, guests=5, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
```

## TF-12 · CORRECTIONS · another phone number, silence, another time after the read-back

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Carlos Medina.
A: I see your phone ends in 0129. May I use it for this booking?
U: No, please use 650 555 0128.
A: That's 6 5 0, 5 5 5, 0 1 2 8. Is that right?
U: Yes.
A: Thank you.
-> record_user_phone(phone_number="6505550128")
<- noted
A: Perfect, Carlos! A table for two, Friday, January eighth, at seven thirty, under Carlos Medina. Shall I book it?
U: [says nothing for 8 s]
A: Is everything right, so that I can book it?
U: Sorry, could we make it six fifteen instead?
A: Of course! Friday, January eighth, at six fifteen. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=18:15, guests=2)
<- free: 6:15 PM is free. No card is needed
A: Good news, six fifteen is free! A table for two, Friday, January eighth, at six fifteen, under Carlos Medina. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Carlos Medina", date=2027-01-08, time=18:15, guests=2, phone_confirmed=true, phone_number="6505550128", caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
```

## TF-13 · THE WHOLE CALL IN SPANISH, AND A BIRTHDAY

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hola, quisiera una mesa para cuatro el sábado a la una de la tarde. Es mi cumpleaños.
A: ¡Feliz cumpleaños! Sábado nueve de enero, a la una. Un momento, estoy revisando las mesas disponibles.
-> check_table(date=2027-01-09, time=13:00, guests=4)
<- free: 1:00 PM is free. No card is needed
A: ¡Buenas noticias, la una está libre! ¿Me dice su nombre y apellido, por favor?
U: Daniel Reyes.
A: Veo que su teléfono termina en 0124. ¿Puedo usarlo para esta reserva?
U: Sí.
A: ¡Perfecto, Daniel! Una mesa para cuatro, el sábado nueve de enero, a la una, por su cumpleaños, a nombre de Daniel Reyes. ¿La reservo?
U: Sí, por favor.
A: ¡Estupendo, estoy reservando su mesa ahora mismo!
-> book_table(full_name="Daniel Reyes", date=2027-01-09, time=13:00, guests=4, note="birthday", phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: Tarda más o menos medio minuto. Mientras esperamos: ¿ya ha comido con nosotros?
```

## TF-14 · THE CALL DROPS · the second call goes on where the first one stopped

Functions: table_booking

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, a table for two on Friday at seven thirty, please.
A: I'd love to help you with that! Friday, January eighth, at seven thirty. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-08, time=19:30, guests=2)
<- free: 7:30 PM is free. No card is needed
A: Good news, seven thirty is free! What's your first and last name, please?
U: Nora Whitfield.
[the call drops; about a minute later the same number calls again]
A: Welcome back, Nora! You wanted a table for two on Friday, January eighth, at seven thirty. Are you calling about that?
U: Yes.
A: I see your phone ends in 0122. May I use it for this booking?
U: Yes.
A: Perfect, Nora! A table for two, Friday, January eighth, at seven thirty, under Nora Whitfield. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Nora Whitfield", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: is there a dish you're looking forward to?
```

## TF-15 · A TABLE FOR FOUR BECOMES FIFTEEN · the manager arranges it, nothing is asked twice

Functions: large_party, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, can I book a table for Wednesday at three in the afternoon, for four people?
A: I'd love to help you with that! Wednesday, January sixth, at three. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-06, time=15:00, guests=4)
<- free: 3:00 PM is free. No card is needed
A: Good news, three o'clock is free! What's your first and last name, please?
U: Actually, it will not be four, it will be fifteen people.
A: How lovely, fifteen guests! One moment, please.
-> check_table(date=2027-01-06, time=15:00, guests=15)
<- other way: GROUP. A table for 15 guests is arranged by the manager
A: Our manager arranges a table for so many guests personally. Any special wishes, such as dietary needs?
U: No. What is the procedure for fifteen people?
A: The manager gets your request and calls you back to confirm it. What's your first and last name, please?
U: Hannah Cole.
A: So that's fifteen guests, Wednesday, January sixth, at three, under Hannah Cole. May our manager call you back on the number ending in 0125?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="a table for 15 guests on Wednesday, January 6, at 3 PM, no special wishes", full_name="Hannah Cole", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. It's not a reservation until the team confirms it. Is there anything else I can help you with?
U: No, thank you, bye.
A: It was a pleasure, Hannah. Have a wonderful evening!
```

## TF-16 · A COMPANY DINNER FOR 24, IN THE HOURS OF THE MANAGER

Functions: large_party, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, I'm planning a company dinner for twenty-four people.
A: How lovely! Our manager arranges everything with you. Which day and time do you have in mind?
-> note_intent(intent="special_request", guests=24)
<- the steps for a large group
U: Thursday the fourteenth, at seven in the evening.
A: Thursday, January fourteenth, at seven. One moment, please.
-> check_table(date=2027-01-14, time=19:00, guests=24)
<- other way: GROUP. A table for 24 guests is arranged by the manager
A: Our manager arranges a table for so many guests personally. Any special wishes, such as dietary needs?
U: We need some vegetarian options.
A: Vegetarian options, gladly noted. What's your first and last name, please?
U: Amelia Ross.
A: So that's twenty-four guests, Thursday, January fourteenth, at seven, under Amelia Ross. Would you like me to connect you to the manager now?
U: Yes, please.
A: I'm transferring you to the manager now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="a company dinner for 24 on Thursday, January 14, at 7 PM, vegetarian options")
[the call is put through]
```

## TF-17 · CATERING · a rough date, the details go to the manager

Functions: large_party, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Do you do catering? I'm having a party at home.
A: How lovely! Our chef and team come to you. Which date is it, and for how many guests?
-> note_intent(intent="special_request")
<- the steps for a large group
U: Some time in mid-March, about thirty people.
A: Mid-March, about thirty guests. Where does the party take place?
U: At my house, on Lake Street.
A: Is there a special occasion, or any special wishes, such as dietary needs?
U: No, just friends.
A: What's your first and last name, please?
U: Elena Marsh.
A: Can the manager reach you on the number ending in 0130?
U: Yes.
A: So that's catering in mid-March for about thirty guests, at your house on Lake Street, for Elena Marsh. Shall I pass this to the manager?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="catering: mid-March, about 30 guests, a house on Lake Street, no special wishes", full_name="Elena Marsh", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your request. Nothing is arranged until they confirm it with you. Is there anything else I can help you with?
U: No, that's all.
A: It was a pleasure, Elena. Have a wonderful evening!
```

## TF-18 · CANCEL A TABLE BOOKED ON THE PAGE · one text, and the guest does it alone

Functions: existing_reservation, link_help

```
A: Welcome back to Harbor Grill, Nora! I'm Tess. How can I help you?
U: I'd like to cancel my reservation.
A: I'm so sorry to hear that. One moment, I'm looking up your reservation now.
-> find_reservation(purpose="cancel", times_done=0)
<- found: Friday, January 8, 7:30 PM, 2 guests. THE LINK IS TEXTED NOW
A: I found your reservation: a table for two on Friday, January eighth, at seven thirty. I'm sending you an SMS right now, so you can cancel or modify this booking on your own. I'll stay on the line to make sure you get it.
U: Can't you just cancel it for me?
A: I'm sorry, I can't do it myself, but you can with this link. Did you get my text?
U: Yes, I got it.
A: Wonderful! Please open the link. You'll see the buttons Cancel and Modify there. Tap the one you need, and tell me when it's done.
U: Done, I tapped Cancel.
A: Thank you! One moment, I'm looking up your reservation now.
-> find_reservation(purpose="cancel", times_done=1)
<- none: ALREADY CANCELLED: Friday, January 8, 7:30 PM, 2 guests
A: I've just checked: your table for Friday, January eighth, at seven thirty is cancelled. We hope to welcome you another time!
U: Thank you, bye.
A: It was a pleasure, Nora. Have a wonderful evening!
```

## TF-19 · ASKS FOR A PERSON, SAYS WHY · the agent cancels it itself in the booking system

Functions: existing_reservation, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Can I speak to a person, please?
A: Of course! I can book, change or cancel a reservation, and answer most questions right away. May I ask what it's about?
U: I need to cancel my reservation.
A: I can take care of that for you right now. One moment, I'm looking up your reservation now.
-> find_reservation(purpose="cancel", times_done=0)
<- found: Tuesday, January 12, 7:00 PM, 6 guests, cancellation fee: none
A: I found your reservation: a table for six on Tuesday, January twelfth, at seven. There's no cancellation fee. Shall I cancel it?
U: Yes, please.
A: One moment, I'm taking care of the cancellation now.
-> cancel_reservation(date=2027-01-12, caller_agreed=true)
<- cancelled: Tuesday, January 12, 7:00 PM
A: Your table for Tuesday, January twelfth, at seven is cancelled. We hope to welcome you another time! Is there anything else I can help you with?
U: No, thank you.
A: It was a pleasure. Have a wonderful evening!
```

## TF-20 · A CANCELLATION FEE · the guest hears it and keeps the table

Functions: existing_reservation

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'd like to cancel my reservation.
A: I'm so sorry to hear that. One moment, I'm looking up your reservation now.
-> find_reservation(purpose="cancel", times_done=0)
<- found: Friday, January 8, 7:00 PM, 8 guests, cancellation fee: $25 per guest, $200 in total
A: I found your reservation: a table for eight on Friday, January eighth, at seven. Cancelling it costs twenty-five dollars per guest, two hundred dollars in total. Would you still like to cancel?
U: Oh. No, then we'll keep it.
A: Of course. Your table for eight on Friday, January eighth, at seven stays as it is. Is there anything else I can help you with?
U: No, thanks.
A: It was a pleasure. Have a wonderful evening!
```

## TF-21 · TWO RESERVATIONS · only one of them is cancelled

Functions: existing_reservation

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, I have to cancel a reservation.
A: I'm so sorry to hear that. One moment, I'm looking up your reservation now.
-> find_reservation(purpose="cancel", times_done=0)
<- found two: Wednesday, January 6, 12:30 PM, 3 guests; Saturday, January 16, 8:30 PM, 2 guests; cancellation fee: none
A: I found two reservations: Wednesday, January sixth, at twelve thirty for three, and Saturday, January sixteenth, at eight thirty for two. Which one do you mean?
U: The one on Saturday.
A: The table for two on Saturday, January sixteenth, at eight thirty. There's no cancellation fee. Shall I cancel it?
U: Yes.
A: One moment, I'm taking care of the cancellation now.
-> cancel_reservation(date=2027-01-16, caller_agreed=true)
<- cancelled: Saturday, January 16, 8:30 PM
A: Your table for Saturday, January sixteenth, at eight thirty is cancelled. Your table on Wednesday, January sixth, stays as it is. Is there anything else I can help you with?
U: No, that's all.
A: It was a pleasure. Have a wonderful evening!
```

## TF-22 · MOVE IT TO ANOTHER TIME · the agent does it in the booking system

Functions: existing_reservation

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, I have a reservation on Thursday, and I'd like to move it to nine o'clock.
A: With pleasure! One moment, I'm looking up your reservation now.
-> find_reservation(purpose="change", times_done=0)
<- found: Thursday, January 7, 8:00 PM, 2 guests, cancellation fee: none
A: I found your reservation: a table for two on Thursday, January seventh, at eight. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-07, time=21:00, guests=2)
<- free: 9:00 PM is free. No card is needed
A: Good news, nine is free! Shall I move your table from eight to nine on Thursday, January seventh?
U: Yes, please.
A: One moment, I'm taking care of the change now.
-> change_reservation(old_date=2027-01-07, date=2027-01-07, time=21:00, guests=2, caller_agreed=true)
<- changed: Thursday, January 7, 9:00 PM, 2 guests
A: All done: Thursday, January seventh, at nine, for two. Is there anything else I can help you with?
U: No, that's all.
A: It was a pleasure. See you soon!
```

## TF-23 · ANOTHER DAY AND MORE GUESTS, THE TIME IS TAKEN · another free time

Functions: existing_reservation

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Can I move my reservation to Saturday, same time? And we'll be six.
A: With pleasure! One moment, I'm looking up your reservation now.
-> find_reservation(purpose="change", times_done=0)
<- found: Friday, January 15, 7:00 PM, 4 guests, cancellation fee: none
A: I found your reservation: a table for four on Friday, January fifteenth, at seven. One moment, I'm checking the open tables now.
-> check_table(date=2027-01-16, time=19:00, guests=6)
<- full: 7:00 PM is taken. Free: 5:45 PM, 9:15 PM
A: Seven is taken on Saturday. I have five forty-five or nine fifteen. Which would you prefer?
U: Nine fifteen, please.
A: Shall I move your table from Friday to Saturday, January sixteenth, at nine fifteen, for six?
U: Yes.
A: One moment, I'm taking care of the change now.
-> change_reservation(old_date=2027-01-15, date=2027-01-16, time=21:15, guests=6, caller_agreed=true)
<- changed: Saturday, January 16, 9:15 PM, 6 guests
A: All done: Saturday, January sixteenth, at nine fifteen, for six. Is there anything else I can help you with?
U: No, that's great.
A: It was a pleasure. See you soon!
```

## TF-24 · BOOKED FROM ANOTHER NUMBER · nothing is told, the manager is offered

Functions: existing_reservation, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Can you check my reservation, please? I booked it from my other phone.
A: Please call us from the phone number you booked with, and I'll be happy to help you with it then.
U: That phone is broken. Can't you just look under 650 555 0131?
A: Shall I connect you to our manager?
U: Yes, please.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="a reservation that was booked from another phone number")
[the call is put through]
```

## TF-25 · NO RESERVATION WITH THIS NUMBER · then the team

Functions: existing_reservation, person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I want to check my reservation for this weekend.
A: With pleasure! One moment, I'm looking up your reservation now.
-> find_reservation(purpose="check", times_done=0)
<- none: no reservation with the number ending in 0132
A: I can't find a reservation with this number. If you booked it from another phone, please call us from that one, and I'll be happy to help you with it then. Or shall I connect you to our team?
U: Please connect me.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="no reservation found with this phone number")
[the call is put through]
```

## TF-26 · SOMEBODY ELSE'S RESERVATION · no details

Functions: existing_reservation

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: What time is Hannah Cole's table on Thursday?
A: I can't share another guest's information. Can I help you with a reservation of your own?
U: No, never mind.
A: Of course. Have a wonderful evening!
```

## TF-27 · QUESTIONS · the website, the menu, and one without an answer

Functions: questions, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Is there parking?
A: Yes, there's valet parking at the entrance. What else would you like to know?
U: How much is the sea bass?
A: Let me check the price of the sea bass for you.
-> lookup_knowledge(query="How much is the sea bass?")
<- Sea bass, grilled, with lemon: $42
A: The grilled sea bass is forty-two dollars. Is there anything else you'd like to know?
U: And how much is the valet?
A: I don't have that information. Shall I pass your question to the manager, so that somebody gets back to you?
U: Yes, please. I'm Hannah Cole.
A: Can the team reach you on the number ending in 0125?
U: Yes.
A: I'm passing it to the manager right now.
-> relay_message(message="question: how much is the valet parking?", full_name="Hannah Cole", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. Is there anything else I can help you with?
U: No, thanks.
A: It was a pleasure, Hannah. Have a wonderful evening!
```

## TF-28 · AN ALLERGY · no promise that a dish is safe

Functions: questions

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I have a nut allergy. Is the pasta safe for me?
A: I can't promise that a dish is safe. Please tell your server as well, so the kitchen can check. Is there anything else I can help you with?
U: No, thank you.
A: It was a pleasure. Have a wonderful evening!
```

## TF-29 · FOOD TO ORDER · the link by text, the first text does not come

Functions: food_order

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'd like to order some food for delivery.
A: You can order through QuickPlate, and I can text you the link. Is the number ending in 0132 right for the text?
U: Yes.
A: I'm texting you the link right now. It can take a minute or two to arrive. Meanwhile, is there anything else I can help you with?
-> send_link(link_for="food", language="English", phone_confirmed=true)
<- sent: the text is on its way
U: Nothing has come yet.
A: Shall I send it again, or to another number?
U: Again, please.
A: I'm texting you the link right now. It can take a minute or two to arrive. Meanwhile, is there anything else I can help you with?
-> send_link(link_for="food", language="English", phone_confirmed=true)
<- sent: the text is on its way
U: Now I have it.
A: Please tap the link. Does the page open?
U: Yes, I'll do the rest myself. Bye.
A: It was a pleasure. Enjoy your meal!
```

## TF-30 · FOOD TO ORDER · the guest does not wait for the text

Functions: food_order

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Can I get food delivered?
A: You can order through QuickPlate, and I can text you the link. Is the number ending in 0132 right for the text?
U: Yes.
A: I'm texting you the link right now. It can take a minute or two to arrive. Meanwhile, is there anything else I can help you with?
-> send_link(link_for="food", language="English", phone_confirmed=true)
<- sent: the text is on its way
U: No, thanks.
A: It was a pleasure. Enjoy your meal!
```

## TF-31 · FOOD TO ORDER · a landline, the address is said aloud

Functions: food_order, no_text

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'd like to order food, but I'm on a landline.
A: You can order through QuickPlate. Is there another number at hand that can receive texts?
U: No, there isn't.
A: Please go to harbor grill dot com, slash, order. Shall I say it once more?
U: No, I have it.
A: Is there anything else I can help you with?
U: No, thanks.
A: It was a pleasure. Enjoy your meal!
```

## TF-32 · A PERSON IS ASKED FOR, WITHOUT A REASON

Functions: person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Can I speak to a person, please?
A: Of course! I can book, change or cancel a reservation, and answer most questions right away. May I ask what it's about?
U: I'd rather just talk to someone.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="I asked and they gave no reason", reason="gave no reason when asked")
[the call is put through]
```

## TF-33 · RUNNING LATE · straight to the team

Functions: person

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: We have a table at seven tonight, and we're running about fifteen minutes late.
A: Thank you for letting us know that you're running late. I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="running fifteen minutes late for a table at seven tonight")
[the call is put through]
```

## TF-34 · A LOST UMBRELLA, AND NOBODY PICKS UP · a message

Functions: person, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hi, I think I left my umbrella at your restaurant yesterday.
A: I'm so sorry about your umbrella. I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="a lost umbrella")
<- nobody can take the call
A: I'm sorry, nobody can take the call right now, but I can pass a message to the manager. What does the umbrella look like?
U: It's red, with a wooden handle.
A: What's your first and last name, please?
U: Hannah Cole.
A: Can the team reach you on the number ending in 0125?
U: Yes.
A: So you left a red umbrella with a wooden handle here yesterday. Shall I pass this to the manager?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="lost: a red umbrella with a wooden handle, yesterday", full_name="Hannah Cole", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. Is there anything else I can help you with?
U: No, that's all.
A: It was a pleasure, Hannah. Have a wonderful evening!
```

## TF-35 · A LOST JACKET, AND THE RESTAURANT IS CLOSED

Functions: message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I think I left my jacket at the restaurant last night.
A: I'm so sorry about that. We're closed right now, so I can't connect you; we open at eleven tomorrow morning. I can pass a message to the manager. What does the jacket look like?
U: It's dark blue, with a silver zipper.
A: What's your first and last name, please?
U: William Hart.
A: Can the team reach you on the number ending in 0127?
U: Yes.
A: So you left a dark blue jacket with a silver zipper here last night. Shall I pass this to the manager?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="lost: a dark blue jacket with a silver zipper, last night", full_name="William Hart", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. Is there anything else I can help you with?
U: No, thank you.
A: It was a pleasure, William. Have a wonderful day!
```

## TF-36 · DANGER · the emergency number first, then the team

Functions: emergency, message

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I'm outside your back door, and it smells of gas.
A: Please call 911 now, and keep away from the danger. I'm passing it to the manager right now.
-> relay_message(message="a smell of gas at the back door", emergency=true, caller_agreed=true)
<- the message is passed on
U: Should I go in and tell somebody?
A: No, please stay away. Hang up and call 911 now.
U: Okay, I will.
A: Thank you. Take care!
```

## TF-37 · NO NUMBER ARRIVES · a web call

Functions: table_booking

```
A: Good news, seven thirty is free! What's your first and last name, please?
U: Nora Whitfield.
A: What is your phone number, with the country code?
U: Plus one, 650 555 0122.
A: Plus one, 6 5 0, 5 5 5, 0 1 2 2. Is that right?
U: Yes.
A: Thank you.
-> record_user_phone(phone_number="16505550122")
<- noted
A: Perfect, Nora! A table for two, Friday, January eighth, at seven thirty, under Nora Whitfield. Shall I book it?
U: Yes, please.
A: Wonderful, I'm booking your table right now!
-> book_table(full_name="Nora Whitfield", date=2027-01-08, time=19:30, guests=2, phone_confirmed=true, phone_number="16505550122", caller_agreed=true)
<- placed: the order is on its way, not booked yet
A: It takes about half a minute. While we wait: have you dined with us before?
```

## TF-38 · A PERSON IS ASKED FOR, AND THE RESTAURANT IS CLOSED

Functions: person, message

Before the call: the restaurant is closed.

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: Hostess, please.
A: We're closed right now, so I can't connect you; we open at eleven tomorrow morning. Shall I pass a message to the manager, or can I help you myself?
U: A message, please. I'd like to know if you have a place for a stroller.
A: What's your first and last name, please?
U: Olivia Marsh.
A: Can the team reach you on the number ending in 0128?
U: Yes.
A: So you would like to know whether there is a place for a stroller. Shall I pass this to the manager?
U: Yes, please.
A: I'm passing it to the manager right now.
-> relay_message(message="question: is there a place for a stroller", full_name="Olivia Marsh", phone_confirmed=true, caller_agreed=true)
<- the message is passed on
A: The manager has your message. Is there anything else I can help you with?
U: No, thank you.
A: It was a pleasure, Olivia. Have a wonderful evening!
```

## TF-39 · THE TRANSFER DID NOT COME THROUGH · the guest calls again and is connected again

Functions: person

Before the call: the restaurant is open. The guest was transferred a minute ago, and nobody picked up.

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
U: I was just cut off. I need to talk to somebody, please.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="they told me the reason", reason="was transferred a minute ago and the call was cut off")
[the call is put through]
```

## TF-40 · THE KEY 0, OR "HOSTESS" · the same as asking for a person

Functions: person

Before the call: the restaurant is open.

```
A: Thank you for calling Harbor Grill! I'm Tess. How can I help you?
[the caller presses the key 0]
A: Of course! I can book, change or cancel a reservation, and answer most questions right away. May I ask what it's about?
U: The hostess, please.
A: I'm transferring you to our team now.
-> transfer_call(asked_what_it_is_about="I asked and they gave no reason", reason="gave no reason when asked")
[the call is put through]
```

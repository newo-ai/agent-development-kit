# Sample dialogs: a restaurant that texts the link to its booking page

Fictional business, people and numbers. `A:` is the agent, `U:` the caller, `->` a tool call, `<-` what comes back. Before every `->` stands what the agent says first: this never changes, whatever else is adapted.

| ID | Situation | Functions |
|---|---|---|
| TL-01 | HAPPY PATH · a table for two, the link by text | table_booking, link_help |
| TL-02 | ALL IN ONE SENTENCE, AND A BIRTHDAY | table_booking |
| TL-03 | A CHANGE IS NOT A YES · another time instead of the answer | table_booking |
| TL-04 | ANOTHER NUMBER · the caller is on a landline | table_booking, no_text |
| TL-05 | NO TEXT POSSIBLE · the short address, then the team | table_booking, no_text, message |
| TL-06 | THE PAGE SHOWS NO TABLE | table_booking, link_help, message |
| TL-07 | THE TEXT HAS NOT COME | table_booking, link_help |
| TL-08 | A ROUGH TIME, AND A CLOSED ONE | table_booking |
| TL-09 | A LARGE PARTY · the team arranges it | large_party, message |
| TL-10 | A RESERVATION THEY HAVE · cancel it | existing_reservation, message |
| TL-11 | RUNNING LATE | existing_reservation, message |
| TL-12 | QUESTIONS, AND AN ALLERGY | questions |
| TL-13 | A FOOD ORDER | food_order |
| TL-14 | A PERSON IS ASKED FOR | person, message |
| TL-15 | THE LINE DROPPED · the guest calls again | table_booking |
| TL-16 | A DANGER IN THE RESTAURANT | emergency, message |
| TL-17 | NOT FOR THIS RESTAURANT · a sales call | not_ours |
| TL-18 (T) | IN THE CHAT · a table for two, the link in the reply | table_booking, link_help |
| TL-19 (T) | IN THE CHAT · several messages in a row, and a question in the middle | table_booking, questions |
| TL-20 (T) | IN THE CHAT · a large party, reached by e-mail | large_party, message |
| TL-21 (T) | IN THE CHAT · a person is asked for | person, message |
| TL-22 | NO NUMBER ARRIVES · a web call | table_booking |

`(T)` after the number: the dialog of a chat on the website, written as people type. They belong to the agent only when its Requirements have a web chat; without one leave them out.

## TL-01 · HAPPY PATH · a table for two, the link by text

Functions: table_booking, link_help

```
A: Thank you for calling Saffron Lane! I'm Maya. How can I help you?
U: Hi, I'd like a table for Friday.
A: I'd love to help with that! Friday, January eighth - how many people will be in your party, and what time would you like?
U: Two of us, at seven.
A: Two people on Friday, January eighth, at seven. I can text you the link to reserve it. I see your phone ends in 0142. May I text the link there?
U: Yes, please.
A: I'm texting you the link right now.
-> send_link(phone_confirmed=true)
<- sent
A: The text is sent. Your table is reserved once you finish on that page. Please tell me when you see it.
U: Got it.
A: Wonderful. Please tap the link. Does the page open?
U: Yes, it does.
A: Does it show a table for two on Friday at seven?
U: Yes, seven is there.
A: Would you like me to stay on the line while you fill it in?
U: No, I'll manage. Thank you.
A: You're welcome! Is there anything else I can help you with?
U: No, that's all.
A: Enjoy your evening on Friday! Goodbye.
```

## TL-02 · ALL IN ONE SENTENCE, AND A BIRTHDAY

Functions: table_booking

```
U: A table for four tomorrow at six thirty, it's my wife's birthday.
A: Happy birthday to your wife! Four people tomorrow, Saturday, January second, at six thirty. I can text you the link to reserve it. I see your phone ends in 0117. May I text the link there?
U: Sure.
A: I'm texting you the link right now.
-> send_link(phone_confirmed=true)
<- sent
A: The text is sent. Your table is reserved once you finish on that page. Please tell me when you see it.
```

## TL-03 · A CHANGE IS NOT A YES · another time instead of the answer

Functions: table_booking

```
A: Three people on Sunday, January third, at six. I can text you the link to reserve it. I see your phone ends in 0155. May I text the link there?
U: Actually, make it seven.
A: Seven on Sunday, January third, for three people. May I text the link to the number ending in 0155?
U: Yes.
A: I'm texting you the link right now.
-> send_link(phone_confirmed=true)
<- sent
```

## TL-04 · ANOTHER NUMBER · the caller is on a landline

Functions: table_booking, no_text

```
A: I see your phone ends in 0190. May I text the link there?
U: That's a landline.
A: No problem. Do you have another number at hand that can get a text?
U: Yes, 650 555 0123.
A: Six five zero, five five five, zero one two three. Is that right?
U: Yes.
A: I'm texting you the link right now.
-> send_link(phone_number=6505550123, phone_confirmed=true)
<- sent
```

## TL-05 · NO TEXT POSSIBLE · the short address, then the team

Functions: table_booking, no_text, message

```
A: Do you have another number at hand that can get a text?
U: No, I don't.
A: Do you have a computer or another device with internet at hand?
U: No, just this phone.
A: Then I'll pass your request to the team. What name should I give them?
U: Walter Greene.
A: Thank you, Walter. I see your phone ends in 0190. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="A table for two on Saturday, January ninth, at six", when="Saturday, January ninth, at six", full_name="Walter Greene", phone_confirmed=true)
<- done
A: Your request has gone to the team. It's not a reservation until they confirm it with you, and I can't promise when that will be. Guests without a reservation are seated when there is room. Is there anything else?
```

## TL-06 · THE PAGE SHOWS NO TABLE

Functions: table_booking, link_help, message

```
A: Does it show a table for five on Saturday at seven?
U: No, nothing.
A: I'm sorry about that. Would you like to look at another time on that page, or shall I pass a request to the team?
U: Ask the team, please. It's Dana Cole.
A: Thank you, Dana. I see your phone ends in 0168. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="A table for five on Saturday, January ninth, at seven; the page shows nothing free", when="Saturday, January ninth, at seven", full_name="Dana Cole", phone_confirmed=true)
<- done
A: Your request has gone to the team. It's not a reservation until they confirm it with you. Is there anything else?
```

## TL-07 · THE TEXT HAS NOT COME

Functions: table_booking, link_help

```
U: I don't see any text.
A: I can't see whether it arrived. It went to the number ending in 0142. Shall I send it once more, to that number or to another one?
U: The same one, please.
A: I'm texting you the link right now.
-> send_link(phone_confirmed=true)
<- sent
```

## TL-08 · A ROUGH TIME, AND A CLOSED ONE

Functions: table_booking

```
U: Do you have a table for two sometime this weekend?
A: Gladly! How about Saturday, January second, at six, or Sunday, January third, at seven?
U: Saturday, but at three.
A: We open at five on Saturday. Would five o'clock work?
U: Yes, five is good.
A: Two people on Saturday, January second, at five. I can text you the link to reserve it. I see your phone ends in 0142. May I text the link there?
```

## TL-09 · A LARGE PARTY · the team arranges it

Functions: large_party, message

```
U: We're fourteen people for a graduation on the twentieth.
A: Congratulations on the graduation! For a party that size our team arranges everything. What time on Wednesday, January twentieth, would you like?
U: Around six.
A: Six o'clock for fourteen. What name is it for?
U: Irene Walsh.
A: Thank you, Irene. I see your phone ends in 0136. May the team reach you there?
U: Yes, that's fine.
A: I'm passing your message to the team right now.
-> relay_message(message="A graduation party for 14 on Wednesday, January 20, around six", when="Wednesday, January 20, around six", full_name="Irene Walsh", phone_confirmed=true)
<- done
A: Your request has gone to the team. It's not a reservation until they confirm it with you, and I can't promise when that will be. Is there anything else?
```

## TL-10 · A RESERVATION THEY HAVE · cancel it

Functions: existing_reservation, message

```
U: I need to cancel my table tonight.
A: I can't see or change a reservation myself, but I can take a message for the team. What time is it for?
U: Seven thirty. It's under Paul Whitman.
A: Thank you, Paul. I see your phone ends in 0174. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Please cancel the reservation tonight at 7:30 PM under Paul Whitman", full_name="Paul Whitman", phone_confirmed=true)
<- done
A: Your message has gone to the team, and the reservation stays as it is until they confirm it with you. Is there anything else?
```

## TL-11 · RUNNING LATE

Functions: existing_reservation, message

```
U: We have a table at six and we'll be twenty minutes late.
A: I can't see or change a reservation myself, but I can take a message for the team. What name is it under?
U: Lena Ortiz.
A: Thank you, Lena. I see your phone ends in 0159. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Table today at 6 PM under Lena Ortiz: they arrive at about 6:20 PM", full_name="Lena Ortiz", phone_confirmed=true)
<- done
A: Your message has gone to the team: they know when you arrive, but I can't promise that the table is held. Is there anything else?
```

## TL-12 · QUESTIONS, AND AN ALLERGY

Functions: questions

```
U: Is there parking?
A: Yes, there's a free lot behind the restaurant. What else can I tell you?
U: Do you have a corkage fee?
A: One moment, let me check that for you.
-> lookup_knowledge(query="corkage fee")
<- Corkage is twenty-five dollars a bottle, two bottles at most.
A: Corkage is twenty-five dollars a bottle, two bottles at most. Anything else you'd like to know?
U: Is the lamb curry free of nuts? My son is allergic.
A: I can't tell you that a dish is free of nuts: the kitchen has to confirm it. Would you like me to pass the question to the team?
U: No, we'll ask when we come.
A: Good idea, please tell your server too. Is there anything else?
```

## TL-13 · A FOOD ORDER

Functions: food_order

```
U: Can I order a takeout?
A: You can order pickup and delivery on our website, every day from five to nine in the evening. You choose the dishes and pay there. Is there anything else?
U: Can't I order with you?
A: I'm sorry, I don't take orders, but the website does, until nine tonight. What else can I help you with?
```

## TL-14 · A PERSON IS ASKED FOR

Functions: person, message

```
U: Can I talk to the manager?
A: I can pass your message to the team. What would you like them to know?
U: I left my umbrella there yesterday, a green one.
A: A green umbrella, left yesterday. What is your name?
U: Oscar Lindt.
A: Thank you, Oscar. I see your phone ends in 0181. May the team reach you there?
U: Yes.
A: I'm passing your message to the team right now.
-> relay_message(message="Left a green umbrella at the restaurant yesterday", full_name="Oscar Lindt", phone_confirmed=true)
<- done
A: Your message has gone to the team. Is there anything else?
```

## TL-15 · THE LINE DROPPED · the guest calls again

Functions: table_booking

```
[call 1 drops after the details; call 2 starts two minutes later from the same number]
A: Thank you for calling Saffron Lane! I'm Maya. How can I help you?
U: Hi, we were cut off.
A: Welcome back! It was a table for two on Friday, January eighth, at seven. Is it still that one?
U: Yes.
A: I can text you the link to reserve it. I see your phone ends in 0142. May I text the link there?
```

## TL-16 · A DANGER IN THE RESTAURANT

Functions: emergency, message

```
U: I'm in your dining room and it smells of gas!
A: Please call 911 right now and get everyone outside. I'm passing your message to the team right now.
-> relay_message(message="A guest smells gas in the dining room", emergency=true)
<- done
A: The team has your message. Please go outside now and call 911.
```

## TL-17 · NOT FOR THIS RESTAURANT · a sales call

Functions: not_ours

```
U: I'm calling about your payment terminals. Can I have the manager?
A: Thank you for thinking of us, but the restaurant takes no offers on this line. Is there anything about the restaurant I can help you with?
```

## TL-18 (T) · IN THE CHAT · a table for two, the link in the reply

Functions: table_booking, link_help

```
A: Hi, this is Maya from Saffron Lane. How can I help?
U: table for 2 fri 7pm
A: Gladly! A table for two on Friday, January 8, at 7:00 PM. You can reserve it here: https://saffronlane.example/tables Your table is reserved once you finish on that page.
U: can you make it 8
A: Of course: two people on Friday, January 8, at 8:00 PM. Please choose 8:00 PM on the same page: https://saffronlane.example/tables Is there anything else?
U: no thx
A: Enjoy your evening on Friday!
```

## TL-19 (T) · IN THE CHAT · several messages in a row, and a question in the middle

Functions: table_booking, questions

```
U: hi
U: do u have parking
U: and a table for 4 tmrw
A: Hi! Yes, there is a free lot behind the restaurant. And a table for four tomorrow, Saturday, January 2: what time would you like?
U: 630
A: Four people on Saturday, January 2, at 6:30 PM. You can reserve it here: https://saffronlane.example/tables Your table is reserved once you finish on that page.
```

## TL-20 (T) · IN THE CHAT · a large party, reached by e-mail

Functions: large_party, message

```
U: dinner for 14 people on jan 20, graduation
A: Congratulations on the graduation! For a party that size our team arranges everything. What time on Wednesday, January 20, would you like?
U: around 6
A: What name is it for?
U: Irene Walsh
A: How can the team reach you, Irene: by phone or by e-mail?
U: irene.walsh@example.com
A: I'm passing your message to the team right now.
-> relay_message(message="A graduation dinner for 14 on Wednesday, January 20, around 6 PM", when="Wednesday, January 20, around 6 PM", full_name="Irene Walsh", email="irene.walsh@example.com")
<- done
A: Your request has gone to the team. It's not a reservation until they confirm it with you. Is there anything else?
```

## TL-21 (T) · IN THE CHAT · a person is asked for

Functions: person, message

```
U: can i talk to a real person
A: I can't connect you from this chat, but I can pass your message to the team. What would you like them to know?
U: i was charged twice last night. Oscar Lindt, 650 555 0181
A: I'm sorry about that, Oscar. I'm passing your message to the team right now.
-> relay_message(message="Was charged twice last night", full_name="Oscar Lindt", phone_number=6505550181, phone_confirmed=true)
<- done
A: Your message has gone to the team. Is there anything else?
```

## TL-22 · NO NUMBER ARRIVES · a web call

Functions: table_booking

```
A: Two people on Friday, January eighth, at seven. I can text you the link to reserve it. What is your phone number, with the country code?
U: Plus one, 650 555 0142.
A: Plus one, six five zero, five five five, zero one four two. Is that right?
U: Yes.
A: I'm texting you the link right now.
-> send_link(phone_number=16505550142, phone_confirmed=true)
<- sent
A: The text is sent. Your table is reserved once you finish on that page. Please tell me when you see it.
```

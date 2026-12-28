# Template dialogs: repair, installation, cleaning and other visits

For businesses that come to the customer: plumbing, heating and cooling, electricians, appliance repair, cleaning, pest control, garden, moving.

| ID | Situation | What is special |
|---|---|---|
| H-01 | **A request for a visit** | what is wrong, the address, a day or part of the week; the team confirms the time |
| H-02 | **It is urgent** (water, gas, no heating) | a danger: the emergency number first. Otherwise the duty line or an urgent message, at once and with few questions |
| H-03 | **What does it cost?** | what the business publishes; else "it depends", what it depends on, and a visit or a call back |
| H-04 | **Do you come to my area?** | the postal code against the list of areas; outside: say so, no visit offered |
| H-05 | **Where is the technician?** | no guess: a message to the team with the name and the address |
| H-06 | **Moving or cancelling a visit** | as RS-04 when the agent has no calendar, else as C-02 |
| H-07 | **Not satisfied with the work** | one sentence of regret, no excuse and no promise; what happened; the team |
| | From the general file | G-01, G-03, G-08, G-09, G-11, G-12; always G-13, G-19 and G-20 (a rough day or time); G-02, G-04 to G-07, G-17 and G-18 when the agent sends links |

Ask the owner: which cases are urgent, and who answers them at night? Is there a fee for the visit, and may the agent say it? Which areas do you serve? What must the technician know before the visit?

## H-01 · A request for a visit

```
A: Thank you for calling <company>. How can I help you?
U: My dishwasher doesn't drain any more.
A: I'm sorry to hear that, let's get it looked at. What is the address?
U: 12 Example Street, Springfield.
A: 12 Example Street, Springfield. When would a visit suit you?
U: Some time this week, rather in the afternoon.
A: This week, in the afternoon. And your name, please?
U: Ethan Brooks.
A: Can the team reach you on the number ending in 0141?
U: Yes.
A: So, a dishwasher that doesn't drain, 12 Example Street, this week in the afternoon, for Ethan Brooks. Shall I pass this on?
U: Yes.
A: I'm passing your request to the team right now.
→ message to the team: dishwasher does not drain, 12 Example Street in Springfield, this week in the afternoon, Ethan Brooks, number from caller ID
A: The team has your request and confirms the time with you. Anything else?
U: No, thank you.
A: Thank you for calling, I hope it runs again soon. Goodbye!
```

The team arranges the visit, so "this week, in the afternoon" is complete (`situations.md`, part 4). The day is wanted, not required: a caller who does not know gets the visit all the same.

## H-02 · It is urgent

```
U: Water is coming through my ceiling!
A: Please turn off the main water valve if you can reach it. What is the address?
U: 40 Sample Road. It's off now.
A: Good. And your name?
U: Zoe Parker.
A: I'm passing this to our duty team right now, to call you on the number ending in 0142.
→ urgent message to the duty team: water through the ceiling, valve is off, 40 Sample Road, Zoe Parker, number from caller ID
A: They have it, marked as urgent. Please keep your phone with you. Is there anything else?
U: No, thanks.
A: Goodbye!
```

A smell of gas, fire, sparks, somebody hurt: "Please leave the house and call <the emergency number> now", before any question. The user approves these lines, the advice about the valve too: it comes from the business, never from you. Here one read-back is left out on purpose; the business agrees to that in R1.

## H-03 · What does it cost?

```
U: How much is it to repair a washing machine?
A: The visit is <price>. The repair depends on the part, and the technician tells you the price before starting. Shall I arrange a visit?
U: No, I'll think about it.
A: All right. Is there anything else I can help you with?
U: No, thanks.
A: Thank you for calling. Goodbye!
```

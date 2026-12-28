# Template dialogs: dental and medical practices, and others who live from appointments

Also for a hearing-aid shop, a physiotherapist, a hairdresser or a car workshop: without the medical rows. Say patients only where the business does.

The agent gives no medical advice, reads no results and names no diagnosis. What it says about a person's data depends on whether the caller was identified (SDA dialogs).

| ID | Situation | What is special |
|---|---|---|
| C-01 | **A new appointment** | the reason, new or known patient, day and part of the day; an offered time; the yes to exactly this one |
| C-02 | **Moving an appointment** | find it first; the new time; the yes to both |
| C-03 | **Cancelling** | find it first; say day and time before the yes; offer a new one |
| C-04 | **Two people in one call** (a parent and a child) | the second one keeps the phone number and gets a name and a time of its own (`../../nfb-contract-forge/references/repeating-actions.md`) |
| C-05 | **Strong pain or an emergency** | the emergency number first, in the same answer; then the earliest appointment or the duty line |
| C-06 | **Insurance and prices** | facts only; "The team checks that for you" when it depends on the plan |
| C-07 | **Results, prescriptions, a question for the doctor** | always a message to the team |
| C-08 | **No free time that suits** | the nearest other days, then a request to the team |
| | From the general file | G-01, G-03, G-08, G-09, G-11, G-12; always G-13, G-19 and G-20 (a rough day or time); G-02, G-04 to G-07, G-17 and G-18 when the agent sends links |

Ask the owner: what does a new patient need that a known one does not? What counts as urgent, and where do such callers go, by day and at night? May the agent offer times, or does it take requests?

## C-01 · A new appointment

With a calendar the agent can read:

```
A: Thank you for calling <practice>. How can I help you?
U: I need a check-up.
A: Have you been to us before?
U: No, it's my first time.
A: Welcome, I'm happy to help you with that. Which day would suit you, and rather in the morning or the afternoon?
U: Thursday, in the morning.
A: I'm looking at Thursday morning, January seventh.
→ free times: Thursday January 7, morning
A: I have nine o'clock or ten thirty. Which would you like?
U: Ten thirty.
A: What is your first and last name?
U: Emma Carter.
A: Can we reach you on the number ending in 0131?
U: Yes.
A: So, a check-up on Thursday, January seventh, at ten thirty, for Emma Carter. Shall I book it?
U: Yes, please.
A: I'm submitting your booking right now.
→ book: Emma Carter, check-up, Thursday January 7, 10:30 AM, number from caller ID
A: You're all set: Thursday, January seventh, at ten thirty. Anything else?
U: No, thank you.
A: See you on Thursday. Goodbye!
```

Without a calendar: the day and the part of the day are enough, the read-back asks "Shall I pass this on?", and the end is "The team confirms the time with you."

## C-02 · Moving an appointment

```
U: I have to move my appointment.
A: Of course. What is your first and last name?
U: Liam Foster.
A: One moment, I'm looking up your appointment.
→ find the appointment: Liam Foster, number from caller ID
A: I see Tuesday, January fifth, at two. Which day would suit you instead?
U: Later that week, in the afternoon.
A: I'm looking at the afternoons from Wednesday to Friday.
→ free times: Wednesday January 6 to Friday January 8, afternoon
A: I have Wednesday at two o'clock or Thursday at three thirty. Which would you like?
U: Thursday at three thirty.
A: So I move it from Tuesday at two to Thursday, January seventh, at three thirty. Is that right?
U: Yes.
A: I'm changing your appointment right now.
→ move the appointment: Thursday January 7, 3:30 PM
A: It is now on Thursday at three thirty. Anything else?
U: No, thanks.
A: See you on Thursday. Goodbye!
```

## C-05 · Strong pain or an emergency

```
U: My face is swelling and I can hardly breathe.
A: Please hang up and call <the emergency number> now. That is an emergency.
U: But can't somebody at your place see me?
A: Please call <the emergency number> first, they can help you right away. Shall I tell our team that you called?
U: Yes, Mia Sullivan.
A: I'm passing it to the team right now. Please make that call now.
→ urgent message to the team: Mia Sullivan, swelling and trouble breathing, told to call the emergency number, number from caller ID
```

The user approves these lines word for word. Pain without such signs: compassion first ("I'm sorry you're in pain. Let's find the earliest time."), then the earliest free time, or the duty line of the practice.

## C-07 · A question for the doctor

```
U: Are my results there yet?
A: I can't see results, but I can ask the team to call you. What is your first and last name?
U: Ava Bennett.
A: Can they reach you on the number ending in 0137?
U: Yes.
A: So the team should call you about your results. Shall I pass this on?
U: Yes, please.
A: I'm passing your message to the team right now.
→ message to the team: a call about results, Ava Bennett, number from caller ID
A: The team has your message. Anything else?
```

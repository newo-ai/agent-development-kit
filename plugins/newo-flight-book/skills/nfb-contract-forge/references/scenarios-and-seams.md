# Scenarios, seams and silences

## The fewest scenarios

**Every change of scenario costs time and risks a tear.** Measured on real calls: 2.5 to 3.8 seconds from the routing call until the new instruction is there, and up to 7 seconds in which the old one still rules. In that gap the agent still acts by the old scenario: plan no question, promise or correction there.

1. Put all dialogs side by side and write down only the target actions, not the topics.
2. **Start with one scenario** that holds everything. The farewell is the template's.
3. Split only for one of these reasons, and write it down:
   - the agent must behave by **other rules** (an identified caller, an emergency, another role);
   - the text is too long for one (above about 6,000 characters) and no text can go;
   - tools must **not** be reachable (a payment before the identity check).
4. A topic, a question, a branch or a "phase" is not a reason: it is a step, or a case inside a step. No scenarios for "take the name", "confirm", "send the link".
5. Two scenarios that always follow each other are one. A scenario with no action of its own (the script reports it) is usually a step of its neighbour.
6. A tool that callers need anywhere (a message to the team, knowledge, a transfer) is offered in **all** scenarios. Then nobody needs to change the scenario to use it.
7. **The agent starts in the scenario of its main purpose.** A sales line does not start in customer care: the first answer would come from the wrong text.

We have no measurement that compares few with many scenarios on the same agent. Working agents of this kind have one to three; the reasons above come from single calls.

## When there must be a seam

Play each change in your head, second by second.

| Question | What right looks like |
|---|---|
| What triggers it? | one routing value; the caller's words fit exactly one description, checked over **all** dialogs |
| What does the caller hear meanwhile? | one short line that fits every case: "One moment, please." or the request asked back: "You'd like to move your visit, right?" Never two lines, never a question the next scenario asks again |
| Does the caller answer into the gap? | what they say must be a value the new scenario understands too |
| What is carried over? | every field collected so far; the first step does not ask for any of them |
| What does the first line there say? | it goes on from the last line; no new greeting, no "How can I help?" |
| Who gives the turn after the change? | see below |
| How do we get back, and when does it end? | the exit gate opens for success, refusal, goodbye **and** another topic; an old signal does not pull the caller back |

**Never write "wait for the transition"** or "the system will switch you". The agent says it aloud, or stops.

## Who gives the next turn

The model speaks only for one of three reasons: **the caller finished speaking; its own tool answered; the platform ordered it to speak.** At each line where the agent must speak, name the reason. No reason: there is a silence.

| Where silences come from | What to do |
|---|---|
| The tool starts and nothing was said before it | the need in a few words and "one moment, please", in the same turn (`step-text.md`, "Words before every tool") |
| The agent announces ("I'll check that") and calls nothing | phrase and call in one turn, in one step (commit phrase) |
| The tool's answer comes in without opening a turn, and the caller waits | the answer the caller waits for opens a turn; a recorder's answer does not |
| The result takes longer than about 3 seconds | one holding line at the start, one more if it goes on; not three |
| The result has no line ("not found", "refused", timeout) | a line for each result |
| The gate stays closed because a value was refused, or its form was rejected | the refusal counts as an answer; one more try, then go on |
| The caller says nothing | one "Are you still there?", then the template's ending; not for minutes |
| The step **orders** silence ("say nothing", "stay quiet", "wait for the result") | delete it. A voice model says such an order aloud. Write what to say |
| The last line closes, nobody hangs up | the farewell belongs to the template's last scenario |

An action that cannot be undone (a booking, a payment, a cancellation) starts only by the model's own call with the caller's yes in it, never from a phrase somebody overheard.

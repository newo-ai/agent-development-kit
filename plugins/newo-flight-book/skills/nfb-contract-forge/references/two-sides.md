# Requirements and dialogs: two sides of one coin

A dialog shows what is heard. A requirement also holds what nobody hears: the report, the webhook, the time limit. The contract carries both.

## A change on one side always asks the other

1. **A requirement changed.** Which dialogs show it? None, and it can be heard: write or change one. It cannot be heard: a service row (below).
2. **A dialog changed.** Which requirement says so? None: ask the user whether it is a new requirement or a slip, and write it down.
3. **Then the contract:** run the forge again for what changed (`../SKILL.md`, "When to run it"). Often nothing changes. Say so and stop.
4. **Then the test cases.** They are nearly a copy of the dialogs, so a changed dialog is a changed case. A service row gets a criterion in its case, or a technical case of its own.

All four in one go: a new dialog also needs its place in the contract, and a new rule also needs its other test cases.

## Service rows: what the caller does not hear

Write them into the dialog where they happen, speaker `Platform`, or `Tool call` and `Tool result`, with the text in the column "Platform only". Name the trigger, the payload and what happens when it fails.

| Requirement | Row in the dialog | In the contract |
|---|---|---|
| Outbound call: the order that starts it has a new field (the amount due, the language) | the first row of the dialog: the start event with all its fields | the field exists before the first word; the greeting uses it; a line for "it is empty" |
| A webhook when a stage is reached ("tell the CRM when the address is known") | a `Tool call` row at the line where the gate opens, and its `Tool result` | an action on that gate which the caller does not wait for: no phrase, no pause, once per call. Only when the business needs it at that moment; a record that can wait goes out after the conversation (`two-kinds-of-sends.md`) |
| A report to the team | the last row: when, to whom, which values | each value is a field; the report's own conditions let this case through. After the call: the analysis is on, with this requirement as its reason (`two-kinds-of-sends.md`) |
| "The agent speaks after 3 seconds if the search is slow" | a `Platform` row "3 s, no answer yet" and the holding line | the holding line, and what follows it |
| Ended before the goal: voicemail, dropped call, nobody answered | an ending of its own with its service rows | the result that is reported; whether and when it is tried again |
| Not more than N calls, only at certain hours | a row at the start: checked, allowed or not | a check before the call, not a sentence for the model |

Then walk the dialog again: a service row can open a gate, delay an answer or need a value nobody asked for.

**"Sent" is not "arrived".** A log can say that a message was sent while a condition of the report keeps it from the team. The expected result of a service row is what the receiver got.

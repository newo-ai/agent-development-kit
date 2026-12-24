# The same action twice in one call

"Two cleanings, one for me and one for my son." Two orders, three rooms, two tickets, a second address. The dialog reads well, and that is the trap: the contract keeps **one** place for a name, **one** for a time and **one** for "it is booked".

## Find it

- An action stands twice in one dialog, both times with success: the script reports it.
- Read for plurals: "for both of us", "and another one", "the same for my wife". One such dialog among twenty is enough.
- **Fill in a memory table.** One column for each field and result, one row for each line of the dialog. A cell that gets a second value while the first is still needed is a defect. `walk` prints this table.

| Line | Name | Birth date | Time | Booked? |
|---|---|---|---|---|
| "9:00 for me and 11:00 for him" | | | 9:00 **and 11:00: one cell, two values** | |
| first booking done | parent | parent's | 9:00 | **yes** |
| "Now your son. His name?" | son | parent's **(old)** | 9:00 **(old)** | **yes (old)** |
| second booking sent | son | son's | 11:00 | **yes, from the first one** |

The last row is the worst one. The platform answers the model at once with the result it already has, so the agent says "booked" before the booking system has answered, even when the second booking then fails.

## Decide

| | When | What it takes |
|---|---|---|
| **second** | the back end takes one at a time, and two are enough for one call | a second record, built by the platform (next section) |
| **list** | the back end takes several people or items in one request | one action, one list argument; ask everything first |
| **message** | the agent only takes requests, a third request, or the second record is not proven for this action | do the first one, tell the caller honestly that the team arranges the other, and send the name and the wish with the message |

A caller who hears "I have booked you, and I am passing your son's request to the team" is served. A caller who hears "both are booked" when one is not has been harmed. **When in doubt, choose message** and agree it with the user.

## The second record

You mark the scenario of the action with `repeat_once`. At the install the platform builds a second scenario from it, with its own fields, gates, actions and tools (their names end in `_second`). During the call the platform decides which of the two a tool call belongs to; the model goes on using the same tool names. The first record stays as it is, so nothing has to be forgotten.

`contract_forge.py layer` writes the marker from the plan's `repeats`:

```json
"repeats": [{"action": "book_visit", "handling": "second", "unit": "visit",
  "subject": ["user_name", "birth_date"], "shared": ["user_phone", "user_email"],
  "applies_when": "A visit was just booked in this call and the caller wants another one, for themselves or for someone else.",
  "step": "The first visit is booked and stays as it is. Ask who the second one is for, then the day and the time.",
  "third_say": "Two visits are booked in this call, and that is the most one call takes. Offer to pass the request to the team."}]
```

| In the plan | Meaning |
|---|---|
| `subject` | whose data it is: name, child's name, birth date. It tells two bookings at the same time apart. The script proposes the values that differ in at least one dialog; you decide |
| `shared` | what belongs to the call, not to one record: phone, e-mail, location. The first one's value counts for both, so a value that differs in even one dialog does not belong here. **Every other value the action takes is asked anew**, also one that no tool call in your dialogs shows (a confirmed phone number): `check` lists them. Nothing in common: `[]` |
| `applies_when` | how a second request is recognised |
| `step` | the first step of the second one: what stays, what is asked anew |
| `third_say` | what the agent says to a third request, which goes to the team |

- **Never write a `_second` field, gate or tool by hand**, and never clear the first record's values. What your layer adds to the first one is copied with the rest.
- **The dental template brings its own marker.** Then the script writes nothing: check that `subject` and `shared` fit your dialogs, and test.
- **The agent's version must know it** (the MUL template 2.1.18 or newer). An older one takes the marker without an error and builds nothing; `check` says "holds no second ...".
- **Limits.** Two in one call. Only an action that is really done in the call, not a request to the team. Proven on live phone calls with a Gemini voice model; in chat and with other voice models **(to confirm)**: test there before a caller meets it.
- **A name corrected after the booking** ("it's Reid, not Reed") is taken as a second request **(to confirm)**. Let the agent read the name back before it books.

## Do not build a reset

Versions 3.12 and 3.13 of this harness advised a signal that empties the name, the time and "it is booked" before the next person. **It failed in 6 of 6 live calls** (24.12.2026), although it worked offline: the values came back from the conversation, or the second booking ran on the first one's data. `check` reports such a signal of the layer as RED. An agent that has one: take the signal and its fields out of the layer, decide `second`, build the layer again.

## Look also at

- **The second time, said too early.** "9:00 for me and 11:00 for him": the first record is still open, so 11:00 can land in it. Let the agent finish the first one and then ask for the second time again.
- **The end report.** Does it name both people? **(to confirm)** Read the report of the test call.
- **The same time for both.** Some booking connectors treat the same caller at the same time as a repeat and drop it without a word. Test this case by itself. If it drops: message, and a defect for Newo.
- **One opening for two people:** the list said "9:00 is free" once. Search again before the second booking.
- **Half done:** the first is booked, the second is not. The agent says exactly that.
- **Whose name is on it:** the caller's or the visitor's? A parent's name on a child's booking is a common mistake.
- **Seven versions of a sentence** ("never say both are booked", "ask again for the birth date") do not replace a second record. If you write the third such sentence, stop: the structure is wrong.

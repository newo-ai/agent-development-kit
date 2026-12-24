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
| **list** | the back end takes several people or items in one request | one action, one list argument; ask everything first |
| **loop** | the back end takes one at a time | the reset below |
| **message** | rare, or the loop is not proven yet | do the first one, tell the caller honestly that the team arranges the other, and send the name and the wish with the message |

A caller who hears "I have booked you, and I am passing your son's request to the team" is served. A caller who hears "both are booked" when one is not has been harmed. **When in doubt, choose message** and agree it with the user.

## The loop

**(to confirm)** Proven on the contract engine offline (23.12.2026): without the reset the second booking gets the first one's result; with it the second one is asked, sent and answered on its own. Not yet proven on a live call: test it by voice, with different times and with the same time, before a caller meets it.

1. **The unit** is one visit, order or person. Finish one completely, then start the next.
2. **A signal "the next one starts"**, read from the agent's own line ("Now your son. What is his full name?"). Its `clears` empties what belonged to the one before: the **result first of all**, then name, birth date, time, consent. The script builds it from `repeats`.
   - **It works only when the platform hears it in the conversation.** The same signal set by a tool call of the model clears nothing.
   - So this line must be said, always in the same words. Give it a step of its own.
3. **What stays:** the phone, the day, everything they share.
4. **Who is left:** a field that is not cleared, with the name and the wished time of the one who waits; "none" at the end.
5. **The line after a success** has two cases: someone is left, "Now your son ..."; nobody is left, the usual ending. Copy the whole outcome of that tool from the installed contract and change this line.
6. **The exit gate** waits for "none". Otherwise the first success lets the agent say goodbye.
7. **The key** that tells a repeat from a new request holds the person, not only the time.
8. **The order of questions:** the second time is asked after the first one is done, or it waits in the field of point 4.

## Look also at

- **The same time for both.** Some booking connectors treat the same caller at the same time as a repeat and drop it without a word. Test this case by itself. If it drops: message, and a defect for Newo.
- **One opening for two people:** the list said "9:00 is free" once. Search again before the second booking.
- **Half done:** the first is booked, the second is not. The agent says exactly that.
- **Whose name is on it:** the caller's or the visitor's? A parent's name on a child's booking is a common mistake.
- **Seven versions of a sentence** ("never say both are booked", "ask again for the birth date") do not replace one reset. If you write the third such sentence, stop: the structure is wrong.

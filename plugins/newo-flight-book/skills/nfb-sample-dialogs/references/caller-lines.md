# How the caller's lines are written

**One text for two readers.** The cell `Caller / User Dialog` of a test case, with `Before you call` next to it (`../../nfb-sheet/references/before-you-call.md`), is all that a live tester or the automatic caller gets. Both must make the same call from it. So every pause, interruption, slip and off-topic answer stands **in the caller's line itself**, in ordinary words, and never only in Expected behaviour or in column F: the caller does not see those, so that nobody helps the agent to pass.

The same lines stand in Sample Dialogs, column E. Write them there first: the case is a copy.

**What is said** stands plain. **What is done and not said** stands in square brackets, in English, whatever the agent's language. **A translation** stands in round brackets after the words.

| What happens | How it is written |
|---|---|
| An ordinary line | `U: It was yesterday.` |
| Another language | `U: Fue ayer. (It was yesterday.)` |
| A pause inside a line | `U: 5412 7534 [4 s pause] 8891 0015` |
| Many equal pauses | `U: 5… 4… 1… 2… [each … is 1.5 s]` |
| Silence | `U: [says nothing for 20 s]` |
| A slip and its correction | `U: 4321 0123 9876 [stops, 2 s] Oh, sorry, that was wrong. 4321 0123 5678 1234.` |
| An interruption | `U: [interrupts the agent 2 s after it starts to speak] I need an appointment.` |
| Does not answer the question | `U: [does not answer the question] Do you have parking?` |
| Speaks while the agent works | `U: [while the agent is still checking] Is it done?` |
| Stays on the line | `U: [says goodbye and does not hang up]` |
| A sound in the background | `U: [0.5 s of noise]` |
| The phone's keypad | `U: [types 5412 7534 8891 0015 on the keypad]` (a live tester only: `../../nfb-test/references/test-caller.md`) |
| A second call in the same case | a line of its own, without `U:` or `A:`: `[call 1 ends; call 2 starts 60 s later from the same number, +1 650 555 0102]`. A call that breaks off, also in mid-sentence: `[The line drops. The caller calls back 90 s later.]`. Nobody speaks it |
| An agent line that is cut short | `A: Thank you for calling. (rest as above)`, never a bare `…` at its end: that reads as an interruption |

**Five rules**

1. **A pause has a length**, in seconds. A `…` between the digits of a dictation without a length is a question to you, not a test. A single `…` between words is an ordinary hesitation and needs none.
2. **A direction holds the value itself:** `[types 5412 7534 8891 0015 on the keypad]`, never `[types the card number]`, `[name]`, `[16 digits]` or `<second number of TU-05>`.
3. **A direction starts with what the caller does or with the time:** says nothing, waits, stops, interrupts, does not answer, while the agent …, types, coughs, `4 s pause`. The check reads the first word; anything else in square brackets counts as a value that somebody forgot to write.
4. **All lines are written out.** Never `[Starts like SDU-01]`: the reader has only this cell.
5. **A line about a second call is never left out.** An agent that greets twice without it cannot be played.

**Books and cases from before version 3.18 stay as they are.** There an action may stand in round brackets, `(says nothing for 8 seconds)`; the automatic caller understands it, and the check does not report it. Do not rewrite an old case for the form alone. New cases in an old book take the new form.

**The check.** `tools/book_check.py` reports a missing value as `FIX`. A pause without a length, a missing line about the second call, a reference to another case and a bare `…` at the end of an agent line are printed as `LOOK`: put them right in every case written since 3.18, leave the older ones.

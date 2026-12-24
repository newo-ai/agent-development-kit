# Known pitfalls: ask your draft each of these questions

Collected from the error logs of about a dozen real agents (reception, support, sales, collections, booking, surveys; 23.12.2026). Each row happened, most of them in more than one project. Answer each one for **your** dialogs before the first test: "no", or fixed. "Held" says what ended the problem there.

## Fields

| # | Ask | What happened | Held |
|---|---|---|---|
| F1 | Does a question or a description hold an example value? | The example digits were read to callers and saved as their number | No example values; describe the form |
| F2 | Can a caller wish two things that go into one field? | "Call me and e-mail me": the second erased the first, twelve failed cases | One field for each |
| F3 | Is one value there for several people or things? | A parent and a child booked over each other | `repeating-actions.md` |
| F4 | Is half a value accepted? | A birth date without the year was stored with this year | Say what is complete; one more question |
| F5 | What does an unsure answer give? | "I think so" became yes, or the empty field was asked again and again | A value "unsure", and one more question at most |
| F6 | Can a reason be taken for a refusal? | "I couldn't pay last week" was stored as "cannot pay" | The description says what does not count |
| F7 | Can the agent's own question set the caller's signal? | "Do you want a person?" counted as a request for a person | Read the signal from the caller's words only |
| F8 | Is the same short answer expected twice? | The second "yes" was dropped as already known | A value that counts for the latest turn only |
| F9 | Is "as soon as possible" an answer? | It was lost, and the time asked again | Rough times are complete values |
| F10 | Is an "if" in a requirement clear? | "If carried" was read as "optional": 4 of 14 calls skipped the item | A condition is a gate, not a remark |
| F11 | Must something be counted ("at most three")? | The number was named, nobody counted | Count in the contract, not in the text |
| F12 | Does the template collect something this business does not want? | The agent asked for it | Remove the field **and** its tool |

## Gates

| # | Ask | What happened | Held |
|---|---|---|---|
| G1 | Is every must-ask item a condition of a gate? | It stood in the text only and was skipped | The item in the gate of the action or of the ending |
| G2 | Does the ending open before the last question? | True in 14 of 21 dialogs of one project, already in the sheet | Derive the gate from what must be asked before |
| G3 | Does a gate wait for something the action can do without? | A repair request was held back for an appointment time; the lead was lost | Asked, never required |
| G4 | Does it depend on how something is said or written? | A number read out as one block "was not confirmed" because the rule wanted digit by digit; 9 of 25 calls refused | The meaning opens the gate, not the form |
| G5 | Which yes counts? | A yes to another question sent the order; elsewhere the yes came too late for the check | The yes to the final question, inside the call itself |
| G6 | Can a caller who declines, says goodbye or changes the topic still get out? | A search was refused twelve times in one call | An exit for each of them |
| G7 | Is something allowed once, and is it closed afterwards? | A second identity attempt was accepted after a failed one | A closed state |
| G8 | Does the second search count as the same one? | Another time of day, same day: nothing was searched | All values that change the answer are in the key |
| G9 | What does the model hear when a gate waits for something another tool gives? | The refusal said "an opaque key"; the agent went on asking other questions for 50 s and announced a search three times | The gate's `reason` for that item: what to say, and which tool to call (`check` reports a missing one) |

## Tools

| # | Ask | What happened | Held |
|---|---|---|---|
| T1 | Do two values of a routing tool fit the same words? | "Can I see it?" went to a person instead of to a viewing | One value for each caller phrase, checked over all dialogs |
| T2 | Does the description of a tool contradict the step? | The model followed the description | One of the two is changed |
| T3 | Is the form of an argument left open? | "Tuesday", "12/11", "11.12." reached the back end | Fixed by the platform or the connector, not by a sentence |
| T4 | What does an empty, long or broken answer look like? | Empty entries read aloud; the best option cut off | Short, best first; a line for "nothing" |
| T5 | Is the phrase said without the call? | "I'm sending it now", and nothing was sent | Phrase and call in one step |
| T6 | Must the model look something up in a table in its text? | Wrong row | A tool, or data the platform reads |
| T7 | Does the dialog promise what no tool can do? | "I'll check your order" | Take it out of the dialog, or build it |
| T8 | Is something noted in the closing turn? | The agent said goodbye twice | Nothing to record in the last turn |
| T9 | Does one tool serve several purposes with one phrase? | A complaint was answered with "your order is on its way" | A phrase that fits all, or one for each purpose |

## Scenarios and silences

| # | Ask | What happened | Held |
|---|---|---|---|
| S1 | Is the first scenario the right one for the main purpose? | A sales line answered from the customer care text | `initial_scenario` |
| S2 | Is the tool there in the scenario where the caller asks for it? | "I don't want to guess", with the gate open and the tool missing | Offered everywhere |
| S3 | Does the agent ask **and** change the scenario in one turn? | The question came twice | A question to which the next scenario knows the answer |
| S4 | Can the caller correct something during the change? | The correction was lost for half a minute | One scenario; or the old values are read back after it |
| S5 | Who speaks after each tool result? | 9 to 39 seconds of silence, in 25 of 25 calls | The answer the caller waits for opens a turn |
| S6 | Does a text order silence, or "wait for the transition"? | It was said aloud, or a transfer was announced that did not exist | Write what to say |
| S7 | What if the caller says nothing at all? | "Are you still there?" for six minutes | Once, then the ending |
| S8 | What does the agent say after the safety line in an emergency? | Nothing; the dialog ended there | One line that says what comes next |
| S9 | Did a new emergency or complaint value overlap an old one? | A case that had passed before failed | Compare it with every other description |

## Texts

| # | Ask | What happened | Held |
|---|---|---|---|
| X1 | Do two places say different things? | The model took one by chance | All places say the same, or one is deleted |
| X2 | Is a line for one case read in every case? | It was said in 4 of 4 calls where it was wrong | Deleted, or put under its condition |
| X3 | Has each question a branch for every answer? | "No" led nowhere | yes, no, correction, other topic, silence |
| X4 | Does the template say a line your dialogs do not have? | "Did I get that right?" in 16 of 23 conversations | Changed at its source |
| X5 | Does the model really see the new rule? | The layout had no place for it; it was reworded three times | Look at the real context before you reword |
| X6 | How does it sound? | "800.00", dates, codes read digit by digit | Written as it is spoken |

## What nobody hears

| # | Ask | What happened | Held |
|---|---|---|---|
| N1 | Has every report and webhook a row in a dialog and a value for each field? | Found missing after the launch | `two-sides.md` |
| N2 | Did it arrive? | The log said "sent", a condition kept it back | Check at the receiver |
| N3 | Do dialogs, contract and cases have the same age? | Each had been changed alone | All of them in one go |

## What the projects teach together

- **Structure holds, prose does not.** A condition of a gate, a value moved into data, a deleted text: these ended problems. One more sentence helped where the routing was unclear, seldom elsewhere.
- **More patches, more Fails.** Seventeen text changes installed at once: three problems solved, four not, seven new; the success rate went from 79% to 64%. Another contract grew by a quarter in 26 versions, because every fix added a sentence.
- **The frequent one first.** A rare case got eleven attempts while a common one waited.
- **An open point of the self-check becomes a Fail.** "To be checked" means it will be found by a caller.
- **Chat does not prove voice.** Rates of 94 to 100% in chat said little about the calls.
- **Not every Fail is one.** Up to a third of the grades in one project were wrong: the caller's slip, a misheard word, the judge (`../../nfb-debug/references/what-went-wrong.md`).

To add a row: the class of the problem in general words, never a business, a person, an agent ID or a real phrase of a caller.

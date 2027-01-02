# Known pitfalls: ask your draft each of these questions

The questions fit every kind of agent: reception, support, sales, collections, booking, surveys. Answer each one for **your** dialogs before the first test: "no", or fixed. "What it leads to" is what a caller would notice; "Do" is the way that works.

## Fields

| # | Ask | What it leads to | Do |
|---|---|---|---|
| F1 | Does a question or a description hold an example value? | The model takes the example for the caller's value | No example values; describe the form |
| F2 | Can a caller wish two things that go into one field? | "Call me and e-mail me": the second wish replaces the first | One field for each |
| F3 | Is one value there for several people or things? | A parent and a child share one place, and the second replaces the first | `repeating-actions.md` |
| F4 | Is half a value accepted? | A birth date without the year gets a year nobody said | Say what is complete; one more question |
| F5 | What does an unsure answer give? | "I think so" becomes a yes, or the question repeats | A value "unsure", and one more question at most |
| F6 | Can a reason be taken for a refusal? | "I couldn't pay last week" reads as "cannot pay" | The description says what does not count |
| F7 | Can the agent's own question set the caller's signal? | "Do you want a person?" counts as a request for a person | Read the signal from the caller's words only |
| F8 | Is the same short answer expected twice? | The second "yes" looks already known | A value that counts for the latest turn only |
| F9 | Is "as soon as possible" an answer? | The time is asked again | Rough times are complete values |
| F10 | Is an "if" in a requirement clear? | "If carried" reads as "optional", and the item can be skipped | A condition is a gate, not a remark |
| F11 | Must something be counted ("at most three")? | The number is named, and nothing counts | Count in the contract, not in the text |
| F12 | Does the template collect something this business does not want? | The agent asks for it | Remove the field **and** its tool |
| F13 | Is something the agent already has, such as the caller's number, in the list of what is still to be collected? | It is asked for, in spite of a rule against it | Out of the list; a last question of its own, word for word: the last four digits and what the number is for. Without a number (web, hidden, SIP): the whole number with the country code (`known-steps.md`, "The number the agent already has") |
| F14 | Is an e-mail address asked by voice where a phone number is enough? | A long spelling that is often misheard | The number only; the e-mail address when an action really needs it, or when the caller wishes it |
| F15 | Do people the business already knows get the questions for new ones? | An existing customer is led through a new customer's intake | Ask early whether they are new; the fields for new people wait for that answer |

## Gates

| # | Ask | What it leads to | Do |
|---|---|---|---|
| G1 | Is every must-ask item a condition of a gate? | An item that stands in the text only can be skipped | The item in the gate of the action or of the ending |
| G2 | Does the ending open before the last question? | The call can end with a question still open; the sheet shows it before the first test | Derive the gate from what must be asked before |
| G3 | Does a gate wait for something the action can do without? | A repair request waits for an appointment time it does not need | Asked, never required |
| G4 | Does it depend on how something is said or written? | A number read out as one block does not count when the rule wants digit by digit | The meaning opens the gate, not the form |
| G5 | Which yes counts? | A yes to another question opens the action, or the right yes comes after the check | The yes to the final question, inside the call itself, in all five places (`known-steps.md`, part 3) |
| G6 | Can a caller who declines, says goodbye or changes the topic still get out? | The same request is refused again and again | An exit for each of them |
| G7 | Is something allowed once, and is it closed afterwards? | A further identity attempt is still accepted | A closed state |
| G8 | Does the second search count as the same one? | Another time of day, same day: no new search | All values that change the answer are in the key |
| G9 | Can a yes to a phone number count before the agent has said the number? | The number is recorded and counted as confirmed in one turn; a misheard digit stays | The template's check: the last four digits of the caller ID, or a new number read back in full; only the answer after it counts |
| G10 | Does a gate or a step want an exact date where the caller said a weekday? | The date is asked for again and again | A named day is complete (`known-steps.md`, "A day or a time") |
| G11 | Does the agent offer two choices, and can the answer be just "yes"? | The agent picks one itself | A bare yes to two choices chooses none: ask which one |
| G12 | Does one question hold the phone number and the details of the action? | The yes to the number starts the action | The question about the number stands alone; the read-back comes after it (part 3 of `known-steps.md`) |
| G13 | Does a condition, a script or an adapter look at the wording of what the caller or the agent said (a regular expression, a word list, "ends with", a prepared line)? | It works in the test and not with another wording, a misheard word or a second language; the step hangs, for example the line stays open after the goodbye | The state or the event; the meaning through an argument of a tool (`decide-by-state.md`) |

## Tools

| # | Ask | What it leads to | Do |
|---|---|---|---|
| T1 | Do two values of a routing tool fit the same words? | "Can I see it?" goes to a person instead of to a viewing | One value for each caller phrase, checked over all dialogs |
| T2 | Does the description of a tool, or its `commit.after`, contradict the step? | The model follows the text closest to the call | All texts of one action side by side (`known-steps.md`, part 4) |
| T3 | Is the form of an argument left open? | "Tuesday", "12/11", "11.12." reach the back end | Fixed by the platform or the connector, not by a sentence |
| T4 | What does an empty, long or broken answer look like? | Empty entries read aloud; the best option cut off | Short, best first; a line for "nothing" |
| T5 | Is the phrase said without the call? | "I'm sending it now" with no action behind it | Phrase and call in one step |
| T6 | Must the model look something up in a table in its text? | Wrong row | A tool, or data the platform reads |
| T7 | Does the dialog promise what no tool can do, or what is switched off? | "I'll check your order"; "I'm connecting you" while transfers are off | Take it out of all texts, or build it or switch it on |
| T8 | Is something noted in the closing turn? | The agent says goodbye twice | Nothing to record in the last turn |
| T9 | Does one tool serve several purposes with one phrase? | A complaint gets the phrase of an order | A phrase that fits all, or one for each purpose |
| T10 | Does an action that uses a phone number right away (a text, a message to the team) get that number itself? | The caller gives another number, and the text goes to the one they call from | The number is an argument of the action, next to the yes. The template's tool has no place for it: `../../nfb-debug/references/mine-or-the-template.md` |
| T11 | Can one line of the agent start two sends? | A tool of its own sends the link, the ordinary text tool starts on the agent's phrase, and the caller gets two texts | One way to send for each purpose; the other one is off (`disabled_tools` in the layer) |
| T12 | Does the agent say "sent" while the text still waits, or say goodbye right after a link? | The caller waits for a text that is not there, or never opens the page | Two ways to go on, one per result (`known-steps.md`, "After the link") |
| T13 | Must the model compare lists, count or calculate before it answers? | It confirms what is not free | The code writes the finished sentence into a field the model sees (`known-steps.md`, "Book in a system") |
| T14 | Does the model learn why an action was refused? | It gives up and passes everything to the team | The reason in a field, and a way on for each reason |
| T15 | What happens when an action gives no answer at all? | It is done twice, or called done | Look it up; not known: say so, and the team checks. Never send it again |
| T16 | Is a commit phrase only a pause ("One moment, please")? | The words come without the action, or the action at the wrong moment | The phrase names the action (`step-text.md`) |

## Scenarios and silences

| # | Ask | What it leads to | Do |
|---|---|---|---|
| S1 | Is the first scenario the right one for the main purpose? | A sales line answers from the customer care text | `initial_scenario` |
| S2 | Is the tool there in the scenario where the caller asks for it? | The gate is open, and the tool is not there | Offered everywhere |
| S3 | Does the agent ask **and** change the scenario in one turn? | The question comes twice | A question to which the next scenario knows the answer |
| S4 | Can the caller correct something during the change? | The correction waits until the change is over | One scenario; or the old values are read back after it |
| S5 | Who speaks after each tool result? | A silence after the result | The answer the caller waits for opens a turn |
| S6 | Does a text order silence, or "wait for the transition"? | The model may say it aloud, or announce a step that does not exist | Write what to say |
| S7 | What if the caller says nothing at all? | "Are you still there?" repeats | Once, then the ending |
| S8 | What does the agent say after the safety line in an emergency? | The dialog has no line for it | One line that says what comes next |
| S9 | Did a new emergency or complaint value overlap an old one? | The two take each other's cases | Compare it with every other description |

## Texts

| # | Ask | What it leads to | Do |
|---|---|---|---|
| X1 | Do two places say different things? | The model takes one by chance | All places say the same, or one is deleted |
| X2 | Is a line for one case read in every case? | It is also said where it does not fit | Deleted, or put under its condition |
| X3 | Has each question a branch for every answer? | "No" leads nowhere | yes, no, correction, other topic, silence |
| X4 | Does the template say a line your dialogs do not have? | An extra "Did I get that right?" | Changed at its source |
| X5 | Does the model really see the new rule? | The layout has no place for it, and a new wording changes nothing | Look at the real context before you reword |
| X6 | How does it sound? | "800.00", dates, codes read digit by digit | Written as it is spoken |
| X7 | Does the FAQ or the business text tell the agent to do something ("collect name and phone")? | The model follows it instead of the scenario | Facts only; what is asked stands in the step |
| X8 | What does the agent do with the summary of an earlier call? | A caller who calls again is asked everything anew | A sentence of its own at the start (`known-steps.md`, "The caller calls again") |
| X9 | Does a dialog name a day or a time, and is the calendar empty, or not in the layout of that scenario? | The agent asks for the date, or says a wrong one | Setting, block and rule (`known-steps.md`, "A day or a time") |
| X10 | Does a step say "say so", "tell them" or "explain" for something the caller must hear? | It is left out | The sentence itself, in the step (`step-text.md`) |
| X11 | Does a text carry a placeholder in double square brackets? | On a call the model can get the bracket instead of the value | Search the finished instruction of the first call for `[[` (check AR) |
| X12 | Was a setting taken over because it is the template's? | Something the dialogs need is switched off | `known-steps.md`, part 2a |
| X13 | Is the multilingual switch on, or is there a second language that nobody asked for? | Callers are understood worse; dialogs and tests for calls that never come | One row with a source for each language; the switch off (`../../nfb-design/references/languages.md`) |
| X14 | Does a rule for every caller of this industry stand only in the FAQ of one business? | The next agent does not have it | Into the step, and as a proposal for the template (`../../nfb-debug/references/mine-or-the-template.md`) |
| X15 | Does the agent have a chat, and is a step written for the phone only? | A typed number is read back, "Is that right?" | Each such step names both channels (`voice-and-chat.md`, part 2) |
| X16 | Does the contract name words for some letters only ("B as in boy")? | The model makes up the others, another word each time | One table with all 26 (`voice-and-chat.md`, part 1) |

## What nobody hears

| # | Ask | What it leads to | Do |
|---|---|---|---|
| N1 | Has every report and webhook a row in a dialog and a value for each field? | The receiver misses it | `two-sides.md` |
| N2 | Did it arrive? | The log says "sent", and a condition keeps it back | Check at the receiver |
| N3 | Do dialogs, contract and cases have the same age? | They stop fitting together | All of them in one go |
| N4 | Does a silent record (a lead, a CRM entry) depend on the model in the middle of the call? | It is forgotten, or sent before the caller corrects or refuses it | After the conversation (`two-kinds-of-sends.md`) |
| N5 | Does the same information go to two places? | Two records for one caller, and nobody knows which one counts | One place; a copy only with the business's own "yes" in Requirements |
| N6 | Do "do not call me" and "do not pass on my data" share a field? | One of the two wishes is lost | Two fields; the second one stops the send |
| N7 | Does the requirement say "send the lead as soon as the number is known", or does an example agent do it? | A number that is corrected later, data that the caller did not want stored | The talk in `two-kinds-of-sends.md`, "Send it as soon as you have it"; the end, or a decision written down |

## What holds in every project

- **Structure holds, prose does not.** A condition of a gate, a value moved into data, a deleted text: these solve a class of problems. One more sentence helps where the routing is unclear, seldom elsewhere.
- **Few changes at a time.** With many text changes in one install nobody can tell which one helped. A contract in which every fix adds a sentence only grows.
- **The frequent one first.** A rare case waits until the common ones are solved.
- **An open point of the self-check becomes a Fail.** "To be checked" means it will be found by a caller.
- **Chat does not prove voice.** A good rate in chat says little about the calls.
- **Not every Fail is one.** It can be the caller's slip, a misheard word, the judge (`../../nfb-debug/references/what-went-wrong.md`).

To add a row: the class of the problem in general words, never a business, a person, an agent ID or a real phrase of a caller.

# Decide by state, never by the words that were said

**What a person or the agent said is heard, transcribed, cut off and worded anew in every call and in every language.** A condition that hangs on the wording works in the test and fails with a caller, and nobody sees why. This holds for the caller's words and for the agent's own, in the code of a project, in an adapter, in a computed field and in a gate.

| You need to know | WRONG | RIGHT |
|---|---|---|
| Is the conversation over? | the agent's line ends with the last words of the prepared closing; the line contains "goodbye" | the state: nothing is left to ask, and the closing was given out. Then the agent hangs up after one more answer or a short silence, at the latest after a fixed time |
| Was the closing really spoken? | compare the transcript with the prepared line | the event "the agent has finished speaking" after the closing was given out. Was it cut off? How much was spoken, never which words |
| Does the caller agree, refuse, skip, say goodbye? | a list of words: "yes", "no", "skip", "bye" | the model calls a tool with an argument of fixed values (`status`: `answered`, `skipped`, `stop`); the code reads only the value |
| Has the caller finished? | look for "that's all" | the speech events and the time since then; the meaning comes from the model, through a tool |
| Did the agent say something before the action? | look for "let me check" in its line | the order of two events: it started to speak, then the tool was called |
| Which question is this? | recognise it by its text | the number of the step, which the platform keeps |
| When does this scenario or this tool apply? | `The caller says "I want a person"` | `The caller wants to speak with a person`. A phrase only as an example, and called one |

## Three questions for every condition

1. Does it still hold when the sentence is worded differently?
2. In another language?
3. For another business?

One "no": it is the wrong condition.

## What is allowed

- **Values that the platform or a tool made:** the name of an event, a status, the number of a step, an ID, a key that was pressed.
- **Digits taken out of a line,** read back and confirmed as always. They are a value, not a wording.
- **Is there any text, how long is it, who spoke, and the platform's own marks** in a transcript.
- **A prepared line as something to SAY.** It is never the sign that it was said.
- **The commit phrase of the contract** (`step-text.md`). Here the template itself connects the words with the action, and the model writes both. Use it as it is; do not build a second one like it.
- **Reading transcripts afterwards,** in a test or a health check. Nothing in the call depends on it.

**There is no event or state for what you need?** Say so, and write it down for Newo. Do not fill the gap with words.

## Check it

`python3 tools/speech_words.py <folder or .zip with the code of the account's own projects>`: every hit is a RED. `contract_forge.py check`, `samples.py check` and the health check (H57) name the conditions of the layer that hang on a quoted phrase.

It reads `.nsl` and `.nslg`, not other languages. **It follows only the words themselves:** when a free text that the model wrote into an argument is then compared with words, it is the same mistake in another place, and you find it by reading. The repair is an argument with fixed values.

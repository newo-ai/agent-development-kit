# Step texts the model really follows

A must-ask item belongs in a gate first. The text helps the model do it well; it does not replace the gate.

## One step, one thing

- A line that must be said gets **its own step**. In the middle of a long paragraph, between two other topics, it slips away.
- **What the caller must hear stands there as a sentence.** "Say so" or "explain that you cannot" is skipped. Before: "A cancellation: you cannot do it yourself, say so." After: "Your first answer to a cancellation is: "I can't cancel it myself, but I'll pass it to the team.""
- At most about 1,200 characters in a step, four to six steps in a scenario. The whole text of a booking scenario stays under about 6,000 characters, of a scenario for questions under 3,500: with facts, hours and calendar around it the instruction then fits its limit (`../../nfb-health-check/references/layouts.md`).
- A step that asks a question says what happens for each answer: yes, no, "I don't know", a correction, another topic.
- A read-back ends the turn with its question. Nothing is said after it.
- Questions stand word for word, in the order they are asked. "Ask when they want to move" is skipped; `ask "When would you like to move in?"` is asked.
- Say what to do, not what to avoid. A ready sentence beats a prohibition.

## Make it stand out

From weak to strong. Use the weakest one that works:

1. A step of its own.
2. A list instead of a sentence.
3. **Bold** on the two or three words that matter.
4. CAPITALS for the condition: `ONLY AFTER THE CALLER SAID YES`, `BEFORE relay_message`.
5. `**CRITICAL STEP**` at the start of the step.
6. The commit phrase: the exact words that go together with the call. **It names its action:** "I'm asking our team to help you right now", never "One moment" alone, which the agent also says at any pause. The platform adds this block itself for a step with a tool.

**When everything is critical, nothing is.** One or two such steps in a scenario. If you need a fourth, the scenario does too much.

Before and after:

> Collect the details of the request, for example the company and the number of machines, and also find out who services them now if this fits, then pass it on.

> **CRITICAL STEP** BEFORE relay_message, ask each of these, in this order, ONE question per turn, word for word. Skip only what the caller has already said. A refusal or "I don't know" is an answer: accept it, never ask it again, go on with the next one.
> - "What is your company called?"
> - "How many machines do you have?"
> - "Who services them today?"

The second one is what `contract_forge.py layer` writes. With it the agent asks all three in this order, and a caller who refuses the third still gets the request sent with the first two (checked in the chat).

## Words before every tool

**ON A CALL, THE DEFAULT FOR EVERY TOOL: first the agent says that it heard the request, then it calls the tool, in the same turn.** A lookup, a booking, a routing tool, a message to the team, a transfer: the caller must not wait in silence and wonder whether anybody understood.

**A commit phrase is not an order to say it.** Write the order where the model reads it for this tool: `FIRST say "...", THEN call it, in the same turn` at the start of the tool's description. Do the same for a tool of the template, such as the knowledge lookup. You made a scenario shorter or gave it a layout of its own? A general rule that stood in a removed block is gone for it. `contract_forge.py check` and the health check (H4) are RED for every tool that may start without a word.

**The one exception: a tool that waits through the silence of the caller** (`check_pause` of an interview). It is called when nobody waits for the agent, it has `"behavior": "BLOCKING"`, and `commit.silent` says why in a sentence. Everything else keeps the rule.

In a website chat a lookup runs first and the agent gives one complete reply. Chat actions start with their own commit phrase. See `voice-and-chat.md`, part 2.

> Caller: "Dental department, please."
> Agent: "Got it, Dental. One moment, please." → the call

| The words | Example |
|---|---|
| their need in two or three words, then the wait: where the caller really waits (a lookup, a transfer) | "Got it, Dental. One moment, please." |
| the need alone: the answer comes at once, or the tool asks the next question of several | "Got it, Dental." |
| the commit phrase of the template, which already does it | "Friday at seven - one moment, I'm checking the open tables now." |
| the wait alone, only when the need is not clear yet | "One moment, please." |

- **Where it stands.** An action has its commit phrase: use it, add no second line before it. **A tool without one, most often the routing tool, gets the words in its step** (its slot in the template's scenario): "When they say what they need, say it back in a few words, in other words each time, and call ... in the same turn. Then do what the result says." Write the words in the agent's language, and as a form to fill, not as one fixed sentence: callers name different things.
- **Say only what is true now.** "One moment" and the need, never "I'm transferring you" or "It's booked" before the result.
- **Always what was heard, not always "one moment".** A routing tool may ask three questions in a row, and the same phrase after each answer sounds like a machine. Name each time what they just said, and vary the words.
- **Once per wait.** Two tools in one turn: one line. The result comes: go on with its line, do not say the need again.
- **No other text may forbid it.** "Wait silently", "call it at once without a word", "the only words before it are ..." in the template's step, a standing rule or the tool's description beat your sentence. Fill the slot of that step, and send the contradiction to Newo when it stands in the template (`../../nfb-debug/references/mine-or-the-template.md`).

**A tool that only notes a value is no exception** (`record_...`, `note_...`). By voice the model often waits for its answer before it speaks, and the caller waits with it, two to four seconds for each. In this order:
1. **Do without it.** The action takes the value as an argument: `book_table(name, phone, day, ...)`. Switch the noting tool off (`"native_tools": {"record_user_name": null}`), and look for a gate that waited for the noted value: it must take the argument instead. This is how the samples do it.
2. It is really needed, because a later step depends on it before any action runs: the agent first says back what it heard ("Saturday at seven, lovely."), then calls it, in the same turn. Write this into the tool's description: `FIRST say back what you heard, THEN call it, in the same turn`.

**Silent only when it is said so, with the reason:**
- an emergency, when the template orders the call before any words;
- a case that the owner wants silent. Write `"silent": "<the reason>"` at this action in the plan.

The dialogs show it too: an `Agent` row stands between the caller's words and the `Tool call` row. `contract_forge.py read` and `check` name every call without it, every tool without a commit phrase and a step that orders silence. An agent that takes calls already is not changed for this rule alone.

## Reactions

The dialogs show how the agent reacts to the person: a congratulation, joy about a guest, regret (`../../nfb-sample-dialogs/references/warm-speech.md`). In the contract a reaction is **a moment with its condition, not a sentence to repeat**. It is the one exception to "word for word": a fixed "Happy birthday!" is said to the caller whose mother has the birthday, and a fixed "Wonderful!" to the one who cancels.

| The reaction belongs to | Where it goes |
|---|---|
| one step (a wish to book, the result, the goodbye) | that step, in front of its question: `They want to come: show in a few words that you are glad, then ask "For how many people, and at what time?"` |
| any moment of the call (a happy event, a complaint, pain, a loss) | once for the whole agent, in its speaking style (the setting `project_representative_agent_voice_speaking_style`), as a short list: `They mention a happy event: congratulate in a few words, once, and again in the goodbye.` Never the same line in every scenario |

- The question, the commit phrase and every sentence that must be said stay word for word behind the reaction.
- Joy about a result stands only in the step that comes after the confirmed result.
- **A reaction never delays a tool:** the call goes out in the same turn, with its commit phrase. The list in the speaking style stays short, up to about 600 characters.
- **New agents only.** The speaking style of an agent that already takes calls is not changed for the tone alone; the owner asks for it, and it is tested like every change.
- **Go through the reactions of the dialogs one by one:** each has its place in the contract, or `build-notes.md` says why not. The script does not check this.
- After the install read one scenario text and look for it; then one call with a happy event and one with a complaint. A tool that is called later or no longer, or a question that is left out: shorten the reaction, never the step.

## One rule, one place

- Search the step, the standing rules, the tool descriptions and their arguments, the FAQ, the business text and the agent's role for the same topic. **Two texts that disagree lose to chance.** A rule holds only when all places say the same.
- **The FAQ and the business text hold facts, no orders to the agent.** "Collect date, name and phone" there is followed instead of the step (`known-steps.md`, part 4).
- Do not repeat a rule of the template. Do not write a line for one case where every case reads it: it will be said in the others.
- A new sentence needs a place in the text the model reads. After the install, find it in the scenario texts. Not there: it was written under a key or a block that is not shown.
- Phone numbers, amounts and dates are written the way they are spoken. "800.00" can be heard as another amount.

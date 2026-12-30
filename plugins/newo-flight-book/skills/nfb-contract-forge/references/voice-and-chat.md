# Values by voice and in a chat

Two standards for every agent that takes an e-mail address by voice, or that answers calls **and** chats.

**Being tested.** Both come from work on a bench and are not yet proven in complete conversations. Use them for a new agent, and look for them in its first calls and chats. An agent that already takes calls gets them only as a recommendation. This line goes away when they are proven.

## 1. An e-mail address is read back with one table

**Why.** A contract that names words for some letters leaves the others to the model. It makes them up: another word each time, and now and then one that does not begin with the letter.

**The table: all 26 letters, each with one word, always in the form `B as in boy`.** The tools find it by this form. It stands **once** in the contract, in a text of the account that the model reads in every scenario. A step that reads an address back points to it ("read it back with THE LETTER TABLE") and has no letters of its own.

> THE LETTER TABLE. These letters sound alike: ALWAYS say them with their word. B as in boy, C as in cat, D as in dog, E as in Edward, G as in George, H as in hotel, M as in Mary, N as in Nancy, P as in Peter, S as in Sam, T as in Tom, V as in Victor.
> All other letters: say the letter alone. ONLY when they ask which letter it was: A as in apple, F as in Frank, I as in India, J as in John, K as in king, L as in Larry, O as in Oscar, Q as in queen, R as in Robert, U as in umbrella, W as in William, X as in X-ray, Y as in yellow, Z as in zebra. Never another word.
> Read back like this: "B as in boy, E as in Edward, T as in Tom, H as in hotel, dot, M as in Mary, A, S as in Sam, O, N as in Nancy, at example dot com. Is that right?"
> And like this: "G as in George, U, Y, dot, W, U, four, at example dot com. Is that right?"

- **Two complete samples,** one of them with letters that stand alone (Y, U, W). The samples use the words of the table and no others.
- **The question ends the turn.** Only a clear yes is a yes. An unclear answer, or "again": the whole address once more. A correction is taken without an argument, and then the whole address is read again.
- **Nothing is sent, looked up or checked before the yes.** The yes is a condition of the gate, not a sentence in the step.
- **Every language needs its own table,** with words that its callers use for spelling, and letters of its own (ñ, ä, é). Do not translate the English one.
- The ready block `name_email` says that the address is read back letter by letter. It has no table yet: put the table next to it, and change nothing in the block.
- First ask whether an address is needed by voice at all (pitfall F14), and which voice model hears it well (check Q, `../../nfb-build/references/checks-a-r.md`).

**In the sample dialogs:** at least one address with letters that have no word of their own in the first list (Y, U, W), one correction by the caller, one unclear answer to "Is that right?". The addresses come from the Test Users tab.

## 2. One contract, two channels

**Why.** Steps are written with a phone call in mind. In a chat the same step makes the agent repeat a number that stands there in writing, and ask "Is that right?".

**One contract for both.** Do not build a second one for the chat. **Every step that orders a read-back, a spelling or "the number you're calling from" says in this same step what happens by voice and what happens in a chat.** One general rule at the top is not enough: the steps win.

> BY VOICE: read the number back and ask "Is that right?" IN A CHAT: a number that is typed in full is exact, do not repeat it, go on with the next question. Digits are missing: say so and ask for the whole number once more.

| | By voice | In a chat |
|---|---|---|
| A value the person gives now (number, address, name, code) | read back, wait for the yes | exact as typed; no read-back |
| It cannot be right (a digit is missing, no @) | ask for the whole value once more | the same |
| A value known from elsewhere (the number of the call, an earlier conversation) | asked about before it is used | the same; a chat often has no number at all: ask for it |
| Consent, a booking, a cancellation | the question and a clear yes | **the same: this question stays** |
| A person is asked for | the transfer, with its phrase | **there is no line to transfer:** ask for the number to reach them, send the request to the team, and say only what its answer allows |
| How it is written | as it is spoken | the usual way: 650 555 0142, 7:30 PM, bob@example.com |

**A step with a transfer phrase needs its chat version too.** Without it the agent writes "I'm connecting you now" in the chat, and nothing happens. The ready block `transfer` holds that text; a step of your own must say the same.

**A commit phrase names its action** (`step-text.md`), in a chat above all. (planned) A later core starts the tool in a chat from this phrase alone; with "One moment." as the phrase every pause would start it.

**The gate must open in both.** A gate that waits for "the number was read back and confirmed" stays closed in a chat where nobody reads it back: a typed value counts as confirmed. Walk one chat dialog through each such gate (`contract_forge.py walk`).

**In the sample dialogs:** for an agent with a chat, a chat version of every dialog that takes a phone number, an e-mail address or an identity check, and one in which the person asks for somebody from the team. It is usually shorter than the call, with the same end.

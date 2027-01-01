# Values by voice and in a chat

Two standards for every agent that takes an e-mail address by voice, or that answers calls **and** chats.

**The letter table is being tested.** In recorded test calls it ended the invented letter words. Still open: some letters come without their word, and a rare doubled letter. Use both parts for a new agent, and look for them in its first calls and chats. An agent that already takes calls gets them only as a recommendation.

## 1. An e-mail address is read back with one table

**Why.** A contract that names words for some letters leaves the others to the model. It makes them up: another word each time, and now and then one that does not begin with the letter.

**The table: all 26 letters, each with one word, always in the form `B as in boy`.** The tools find it by this form. It stands **once** in the contract, in a text of the account that the model reads in every scenario. A step that reads an address back points to it ("read it back with THE LETTER TABLE") and has no letters of its own.

> THE LETTER TABLE. These letters sound alike: ALWAYS say them with their word. B as in boy, C as in cat, D as in dog, E as in Edward, G as in George, H as in hotel, M as in Mary, N as in Nancy, P as in Peter, S as in Sam, T as in Tom, V as in Victor.
> All other letters: say the letter alone. ONLY when they ask which letter it was: A as in apple, F as in Frank, I as in India, J as in John, K as in king, L as in Larry, O as in Oscar, Q as in queen, R as in Robert, U as in umbrella, W as in William, X as in X-ray, Y as in yellow, Z as in zebra. Never another word.
> Read back like this: "B as in boy, E as in Edward, T as in Tom, H as in hotel, dot, M as in Mary, A, S as in Sam, O, N as in Nancy, at example dot com. Is that right?"
> And like this: "G as in George, U, Y, dot, W, U, four, at example dot com. Is that right?"

- **Two complete samples,** one of them with letters that stand alone (Y, U, W). The samples use the words of the table and no others.
- **The question ends the turn.** Only a clear yes is a yes. An unclear answer, or "again": the whole address once more. A correction is taken without an argument, and then the whole address is read again.
- **A right read-back does not prove the saved value.** The model writes the value into the tool a second time, and there it may write the usual spelling of a name instead of the confirmed one. So the description of each such argument says: "exactly the letters you read back and they confirmed, never the usual spelling". A back end of your own takes the letters in an argument of their own, separated by spaces, and builds the address or the name from them. Look at the saved value in every test of an address or a spelled name.
- **First and last name are asked or read back as two values** when the back end keeps them apart: a double name is easily split in the wrong place.
- **Nothing is sent, looked up or checked before the yes.** The yes is a condition of the gate, not a sentence in the step.
- **Every language needs its own table,** with words that its callers use for spelling, and letters of its own (ñ, ä, é). Do not translate the English one.
- The ready block `name_email` says that the address is read back letter by letter. It has no table yet: put the table next to it, and change nothing in the block.
- First ask whether an address is needed by voice at all (pitfall F14), and which voice model hears it well (check Q, `../../nfb-build/references/checks-a-r.md`).

**In the sample dialogs:** at least one address with letters that have no word of their own in the first list (Y, U, W), one correction by the caller, one unclear answer to "Is that right?". The addresses come from the Test Users tab.

## 2. One scenario, two versions: a call and a chat

**Does the client need a chat?** Ask it once, in the interview (`../../nfb-design/references/interview.md`, §4.4). It decides everything below.

| | No chat for customers | A chat |
|---|---|---|
| Sample dialogs, test cases | none for a chat | dialogs with `(T)` after the number |
| `project_attributes_setting_scenario_channel_versions_enabled` | `False` | `True`, core 2.1.26 or newer |
| `project_attributes_setting_promised_action_check_enabled` | as it is | `True` |
| `project_attributes_setting_chat_native_tools_enabled` | as it is | empty or `False`; `True` only together with the line above |
| The look | as it is | the colour of the business, the demo page over its website (`../../nfb-build/references/settings.md`, §6.5) |

**Why the two go together:** in a chat the last detail and the action often fall into the same reply. The action then has to wait until the detail is stored, and `promised_action_check_enabled` is what starts it afterwards. Without it the agent can say "I'm passing your message on" and nothing is sent.

**A newly created support or sales agent has the first setting on already, so without a chat you switch it off.** It works at the next contract installation: write it, install, then test. Why this matters without a chat too: the sandbox, where the text run plays, counts as a chat. With the setting on, a dialog of a call is played there against the words of a chat, and its grade says nothing about the call (`../../nfb-test/references/run.md`, "Two versions, two runs"). An older core does not know the setting: write `chat version: not in this core` into the log and put both channels into the words of the step.

**How it is written.** One scenario, both wordings in the same place of the account layer, never a second scenario for the chat:

```json
{"step": {"voice": "Read the number back and ask: Is that right?", "chat": "Take the number as it is typed and go on."}}
{"channels": ["chat"], "step": "Write the booking link in your reply, exactly as it stands: [[project_attributes_general_appointment_url]]"}
```

- `{"voice": ..., "chat": ...}` stands wherever a text or a list of texts stands. A side that is missing is left out in that channel; a plain text holds for both.
- `"channels": ["voice"]` or `["chat"]` stands on a step, a guard, an outcome, a rule, a gate or a tool. Without it: both. `"chat_when"` next to `["voice"]` is a condition under which it holds in a chat too.
- **Fields are the same for both:** the conversation keeps what it knows when the person changes the channel. No `channels` on a field.
- A layer with these pairs needs core 2.1.26. On an older one it is not understood.

**What is different:**

| | By voice | In a chat |
|---|---|---|
| A value the person gives now (number, address, name, code) | read back, wait for the yes | exact as typed; no read-back |
| It cannot be right (a digit is missing, no @) | ask for the whole value once more | the same |
| A value known from elsewhere (the number of the call, an earlier conversation) | asked about before it is used | the same; a chat often has no number at all: ask for it |
| How the team can reach them | the phone number | a phone number **or** an e-mail address, one is enough |
| Consent, a booking, a cancellation | the question and a clear yes | **the same: this question stays** |
| A link, an address, a list | sent by text message | **written into the reply.** A text message from a chat only when the business decides so: `project_attributes_setting_chat_sms_enabled` |
| A one-time code, a personal link | after the identity check | the same: the code goes by text message, the link is written only after the check |
| A question about prices, hours, services | words first, then the search | **one complete answer.** The search has run before the reply; never "let me check" |
| An action (a message to the team, a booking) | the tool, with its words | the commit phrase, written, starts it |
| A person is asked for | the transfer, with its phrase | **there is no line to transfer:** ask how to reach them, send the request to the team, and say only what its answer allows |
| How it is written | as it is spoken | the usual way: 650 555 0142, 7:30 PM, bob@example.com |

**In a chat the agent answers a question in one message and never writes that it will look something up.** A waiting phrase is allowed only as the commit phrase of a contract action. So a commit phrase names its action (`step-text.md`): with "One moment." every pause would start it. **Every such action has a check in the text run: its result arrives without a new message from the person** (being tested for actions that wait for another system).

**Close the transfer in the chat yourself.** The core does not do it: with transfers on, the agent offers one in a chat too. Put `"channels": ["voice"]` on the transfer tool (`tool_transfer_call`), and give the scenario a chat step that takes a phone number or an e-mail address for the team. Then play the `(T)` dialog in which the person asks for somebody: no transfer is announced, and the request reaches the team.

**The gate must open in both.** A gate that waits for "the number was read back and confirmed" stays closed in a chat where nobody reads it back: a typed value counts as confirmed. Walk one `(T)` dialog through each such gate (`contract_forge.py walk`).

**After the install** the report has `channel_versions` with `on: true` and an empty `conflicts`. Then read what the chat really gets: `get_agent_contract` with `part: "contract_chat"` (only what differs from the call) and, for each scenario with a chat wording, `idn` → `scenario_text_chat`. **What `contract_chat` leaves out is the same as in the call,** so look for it in `part: "contract"`. Look for four things: no order to read a typed value back; the transfer closed, which stands in `contract_chat` as `tool_transfer_call` with `enabled: false` (transfers are on in the call and it is not there: the chat offers them too); the links written out; a commit phrase for each action. `not_found`: the chat version is not installed (`../../nfb-harness/references/platform-tools.md`, "Reading the installed contract"). The proof stays the `(T)` cases.

**In the sample dialogs:** `SDU-04 (T) · ...`, for every dialog that takes a phone number, an e-mail address or an identity check, every one that sends a link or a text on a call, and one in which the person asks for somebody from the team. A chat has situations of its own, too: several quick messages in a row, a new topic in the middle, one-word answers, another language, somebody who comes back later. A `(T)` dialog is usually shorter than the call, with the same end.

**Known limits.** Text message threads and messengers do not count as a chat yet. A person who answers at once while the platform is slow may be asked once more for a name already given; the message still goes out once.

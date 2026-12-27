# Known steps: how other agents and industries already do it

**READ THIS BEFORE YOU WRITE A CONTRACT.** Almost every dialog is made of small steps that many agents have: a booking, a text, a phone number, a message to the team, a goodbye. Their contract already holds what was learned with real callers. Find each such step, take its shape, and change only the words and what a requirement asks for. Only a step that you find nowhere is written from nothing.

## 1. Make the comparison first

Go through the sample dialogs, list every small step, and fill this table in `build-notes.md` **before** the first line of the layer:

| Small step (dialogs) | Where it exists already | What I take | What differs, and which requirement asks for it |
|---|---|---|---|
| Message to the team (SDU-02, SDU-05) | the template's `relay_message`; "Message to the team" below | gate, phrase, the caller's yes | the "yes" is added; the message also holds the order number (R-14) |

Where to look, in this order:

1. **The contract that is installed on this agent:** its tools, gates and scenarios before your layer, and the texts made from them.
2. **The table below:** the same steps in the support, appointment and restaurant contracts of the template. This is how you see other industries without opening their agents.
3. **An earlier agent that the user named as theirs:** read only. Never open another business's agent.

An empty last column is the best result.

## 2. The steps

| Step | What must be known before | The caller's yes | While it runs, and after |
|---|---|---|---|
| **Look up a free time** | the day, and the time or a part of the day; what the industry adds (first visit or not, number of guests) | none: nothing is changed | one short sentence that names the day and time and says that you are checking, with the call; then offer only times that came back |
| **Book** | one exact time that was offered; the fields of the industry | to **this** booking, with day and time said aloud. A yes to a phone number or to a time is not a go-ahead | "I'm submitting your booking right now", with the call; "booked" only after the result |
| **Find an existing booking** | that the caller has one; the platform asks for what is missing | none | "One moment, I'm looking up ..."; read back only what came back |
| **Move a booking** | which booking (found first), one exact new time that was offered | to moving exactly this one to exactly that time | the phrase with the call; then the result as it is |
| **Cancel a booking** | which booking (found first) | to cancelling exactly this one, with weekday, date and time said aloud. It cannot be undone | the same |
| **Message to the team** | what they want, the name, the phone number | to passing on **this** message, read back in a few words | never announce it earlier: the only words about passing it on are the phrase, said with the call. Closed now: say so, and say that the team calls back |
| **Text with a link** | that the caller wants it, and the number it goes to | to the number | "I'm texting you the link right now", with the call; "sent" only after the result; it did not go out: say so and offer the message to the team |
| **Phone number** | the caller ID, when there is one | to its last four digits, as a question of its own. No, or no caller ID: ask, read the new number back in full, and wait for the yes | never read out the rest; never a yes from another question. The words of the question: "The number the agent already has" below |
| **Record a value** (name, date, number of people) | that the caller said it | none | silently, in the same turn; only what was really said, never a guess |
| **Transfer to a person** | that the caller asked for a person, or the situation needs one | the request itself; no second question | one sentence that names where the call goes. Nobody answers, closed, or test mode: a line for each |
| **Emergency** | nothing | none | the emergency number first, in the same reply; no advice; then name and number for the team |
| **End of the call** | nothing is still running | the caller says that there is nothing else | thank and ask "anything else?" in one turn, **without** a goodbye; say goodbye only after the no; the platform hangs up after it |
| **The caller calls again** | what the business wants remembered | that the call is about the unfinished request | a step of its own, which the template does not have: "The caller calls again" below |

_Read from the template's contracts on 26.12.2026. The contract installed on your agent wins when it says more. It says less, for example it has no yes: take the fuller shape from here into your layer, and tell Newo (`../../nfb-debug/references/mine-or-the-template.md`)._

### The number the agent already has

A rule such as "do not ask for a number you already have" is not enough: while the number stands in the list of what is still to be collected, the agent asks for it. Do two things:

1. **Take it out of the list.** The step collects only what is really missing: the name, the day, the reason.
2. **Give it a last question of its own, word for word,** after the rest is known and before the action. Say what the number is for, so that the caller knows what they agree to:
   - a message to the team: "Can the team reach you on the number ending in [last four digits]?"
   - a text: "Is the number ending in [last four digits] right for the text?"

No caller ID: only then does the step ask for the number.

### The caller calls again

The model sees a short summary of the earlier conversation. Without a step that uses it, the agent asks everything anew. First settle with the business owner whether callers are recognised, and for how long (`../../nfb-design/references/requirements-and-dialogs.md`, "A mandatory call-back dialog"). Then add one sentence at the start of the scenario:

> The earlier conversation ended with an unfinished request: name it with the details already given, and ask whether the call is about that. On a yes, go on from the first thing still missing.

On a no, start as on a first call. Test it with two calls where the second caller does **not** repeat the details; if they do, the call proves nothing.

## 3. A yes stands in five places, or it does not hold

An action that sends, books, changes or cancels something needs the yes in all of them. One sentence in a step is not enough: the model follows what stands closest to the call.

| Place in the contract | What it says |
|---|---|
| `commit.after` of the model's tool | "... are known **and** the caller has said yes to passing it on" |
| `consent_arg` of that tool, with its parameter in `schema` (true only after the yes) and its field under `fields` | the yes travels inside the call |
| `confirm_what` of that tool | what is said aloud in the question. The platform makes from it the instruction "ask once, and only after the yes ..." |
| `consent_field` and `consent_refusal` of the action under `platform_tools` | without the yes nothing runs, and the agent hears what to ask. The field is a `signal` of its own for this action, with `latest_turn_only`, and stands in `consume_after_fire`: an old yes never starts a second action |
| the step of the scenario, and the tool's `description` | the same order, in the same words |

The shape to copy: a tool of your own contract that already has it. In the template these are booking, moving and cancelling. The keys and how they merge: `layer-rules.md`.

## 4. Do the texts agree?

For **each** action put its texts side by side: `commit.after`, `description` and its parameters, `confirm_what`, the gate, the step of the scenario. Read them as one instruction and ask:

- Does one say "at once" or "when all are known" and another "after the yes"?
- Do they name the same conditions, in the same order?
- Does one promise what another forbids?

Then read **the texts about the business** (the facts, the FAQ, the business story, the agent's role) with one question: does a sentence there tell the agent to do something? "For large groups collect date, name, phone and e-mail" is an order, and the model follows it instead of the scenario. Look for collect, ask, take, get, confirm, send, transfer, offer. A fact says how the business works ("Large groups are arranged by the team"); what the agent asks stands in the step.

Any "yes, they differ" is fixed **before** the install, at the source of the wrong text. Write "texts agree" for each action into `build-notes.md`.

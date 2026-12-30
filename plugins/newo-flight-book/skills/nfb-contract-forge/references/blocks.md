# Ready blocks: the conversation moments that every agent has

Asking for a phone number, reading a name back, passing a message to the team, connecting to a person: every agent does these, and written anew they go wrong in the same places. They are ready blocks now: the text of the rule, the phrases, the settings that must be on, and test conversations of their own. **You fill in business facts, not sentences.** A block adds to the template's steps and never replaces one: what the template already says stands only there.

| Block | It covers | The business facts it needs |
|---|---|---|
| `one_question` | one question at a time, an answer before a question, no question twice | none; always in |
| `phone` | digits that are missing or too many, a corrected digit; the question and the read-back stay as in the template | none |
| `name_email` | a spelled name, an e-mail read back once | what the e-mail is for |
| `message` | a message to the team, on top of the template's step: no digging, no early promise, what to say when it did not work | what the team must know, when they answer (or no promise) |
| `transfer` | a person: when at once, when closed, when nobody answers. **Not for an account with a routing directory** | where the call goes, the hours |
| `text_link` | a text with a link: offer, yes, number, what is in it, what if it does not arrive | the link, whether it is for an appointment or a purchase, its short spoken form |
| `emergency` | a person in crisis; danger to life or health is in the template's own steps | the emergency number, the crisis line of the country; always in |
| `languages` | a caller who speaks another agreed language, a language the agent does not have; only with a second language | primary and other languages |

The exact wording and facts: `../blocks/blocks.json`. `tools/blocks.py list` prints them.

## The order

1. `python3 tools/blocks.py pick phone message transfer ... --channel voice --language Spanish -o contract/blocks.json`. Take the blocks whose moment stands in a dialog.
2. **Fill every `<...>`** from the Requirements tab and the user's answers. A fact is a value ("the front desk", "Monday to Friday, 9 to 5"), not an instruction. A phrase in a language that the block does not know: write it in the agent's language, natural and short. An open fact is a question for the user: collect these and ask them in one package.
3. `python3 tools/build.py layer` makes the layer from the plan and the blocks.
4. `python3 tools/blocks.py settings contract/blocks.json --settings platform/settings.json -o updates.json`: what must be switched on. Write it with `update_attributes`, and name each change with `build.py plan-setting`.
5. `python3 tools/blocks.py tests contract/blocks.json -o contract/cases_blocks.json`: the first smoke cases are ready.
6. After the install `build.py` runs `blocks.py check` by itself: does every text that the model reads hold the blocks?

## Rules

- **The plan does not repeat a block.** A step text of your own about a phone number, next to the block, gives the model two texts that disagree. In the plan stands only what this business does differently, with its requirement.
- **A dialog that differs from a block:** first ask whether the difference is wanted. Wanted, with a requirement: a sentence in the plan's step that names the difference. Not wanted: correct the dialog.
- **Do not edit the text of a block for one agent.** It is wrong for you, so it is wrong for others: report it (`../../nfb-debug/references/mine-or-the-template.md`), and write a sentence of your own until then.
- **The blocks are texts in the account's layer**, so they work with the template as it is. A check on the first reply alone, and pressing keys, are not covered.
- **A transfer starts on the commit phrase of the contract, word for word.** Another sentence sounds the same to the caller, and nothing happens. `blocks.py layer` and `check` compare it.
- `text_link` and `languages` fill settings too: the platform sends the link that stands in the account's setting, not the one in a text, and it answers in a second language only when the setting names it.
- Where voice and chat differ, `--channel both` gives both texts, each with its channel named. **An agent with a chat for customers takes `both`;** the steps of your plan do the same (`voice-and-chat.md`).

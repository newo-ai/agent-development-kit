# Ready blocks: the conversation moments that every agent has

Asking for a phone number, reading a name back, passing a message to the team, connecting to a person: every agent does these, and written anew they go wrong in the same places. They are ready blocks now: the text of the rule, the phrases, the settings that must be on, and test conversations of their own. **You fill in business facts, not sentences.**

| Block | It covers | The business facts it needs |
|---|---|---|
| `one_question` | one question at a time, an answer before a question, no question twice | none; always in |
| `phone` | the number the agent already has, a new number, the read-back, digits that are missing | who calls back, and what for |
| `name_email` | a spelled name, an e-mail read back once | what the e-mail is for |
| `message` | a message to the team: what, name, number, one yes, then it goes out | who gets it, when they answer (or no promise) |
| `transfer` | a person: when at once, when closed, when nobody answers | the lines, their hours, what happens when closed |
| `text_link` | a text with a link: offer, yes, number, what is in it, what if it does not arrive | the links that may be sent |
| `emergency` | the number of the emergency service first, in the caller's language | the number, what counts as an emergency here; always in |
| `languages` | the start language, a caller who changes it, a language the agent does not have | primary and other languages |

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
- Voice and chat differ (a chat reads no number back digit by digit). `--channel both` gives both texts, each with its channel named.

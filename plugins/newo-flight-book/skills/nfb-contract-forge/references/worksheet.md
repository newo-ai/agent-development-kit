# The worksheet: from the dialogs to the plan

`contract_forge.py` does the counting, you do the thinking. Keep its files in `projects/<business name>/contract/`.

## 1. Read

1. Save the whole tab: `get_values` on `Sample Dialogs!A1:J` → `dialogs.json`. Save the installed contract, the attribute `project_attributes_private_dynamic_cv2_contract` → `contract.json`. **Read it with the Newo MCP:** Knowledge Studio shows it as `***` (`../../nfb-harness/references/platform-tools.md`, "Reading the installed contract"; there also what to do without that connector). An answer can be saved as it came; the script unwraps it.
2. `python3 tools/contract_forge.py read dialogs.json --contract contract.json -o plan.json`
3. Settle the findings first. RED ones:

| Finding | What to do |
|---|---|
| `[contract fields] is not a tool` | The dialog was written before the agent existed. Take the real tool of the contract that carries this value |
| `no tool X in the installed contract` | Same tool, other name: write the real name in the dialog, or `"real"` in the plan. Really missing: step 4 below |
| `the closing gate opens before the questions ...` | The agent would be free to say goodbye before it asked them. Move the gate |
| `X runs 2 times with other data` | `repeating-actions.md` |
| `the second time is said before the first ran` | Reorder the dialog, or give the waiting value a field of its own |
| `not a possible number` | Take a number from the safe range +1 650 555 01xx, in the dialog **and** in Test Users |

## 2. Fields

One row for each value in `plan.json`, `fields`. The script guesses the level and the question from the dialogs; you decide.

| Level | Meaning | In the contract |
|---|---|---|
| `template` | the field and its place come from the template | nothing is added |
| `required` | the action is impossible or useless without it | in the action's gate; only a real value opens it |
| `asked` | asked every time, and a refusal is an answer | in the action's gate; "not given" opens it too |
| `optional` | asked only when it fits, or only noted | in no gate, never blocks |

- **Ask of each value: what does the team do with a request that lacks it?** "Still calls back" means `asked` or `optional`. More than three or four required fields lose callers.
- `question`: word for word as in the dialog. Empty when it is never asked.
- `meaning`: what the value is, **what does not count**, and how an unclear answer is written down. "I'm a patient, I guess" is not a yes. "I couldn't pay last month" is not a refusal to pay.
- No example digits, names or addresses in `question` or `meaning`: the model reads them out or stores them. Describe the form in words.
- One field holds one wish. "Call me and send an e-mail" needs two fields, or the second overwrites the first.
- **`only_when`** for a field that only one purpose needs, when the action serves several: `"only_when": {"signal": "<a signal of the contract>", "says": "the caller asks for a quote"}`.
- `questions_without_field`: each one becomes a field, a choice that changes the path, or "not a value". A question that nothing records will be skipped or asked twice.
- `given`: a value that reaches the action without a line of the dialog, with its source: `"user_phone": "caller ID, confirmed by the last four digits"`.

**How a value reaches the contract on a phone line:** as an argument of the action, through a recorder tool, or from the agent's own read-back. The caller's words alone do not count. Choose the way for each field; an argument of the action is the most reliable, because the action happens anyway.

## 3. Actions and gates

For each action answer in the plan or in `build-notes.md`:

1. **Before it:** which values and which consent. Consent counts only when it answers the final question, after all details were said, and it travels in the call itself.
2. **How it starts:** the model says the commit phrase and calls the tool in the same turn. Which step holds both? On a phone line an action that has only a phrase and no tool of the model does not start.
3. **After it:** one line for each result: done, refused, nothing found, too slow, partly done. A result with no line is a silence or an invention.
4. **Twice by mistake:** the same request again must not run twice; a request with other data must run.
5. **The exits:** the caller declines, says goodbye, or wants something else. Each closing gate must open for them too.

**Too strict or too weak?** Say the shortest natural path aloud. Every "I still need ..." that the action works without is too strict. Then drop each required value in turn: if the action still runs, it is too weak.

## 4. A tool the contract does not have

Decide in this order: an existing tool with one more argument (most cases); the template's message to the team; only then a new tool. A new tool needs all of this, or it stays a promise: the action itself with its gate and its results, a tool for the model with a description and arguments, a commit phrase, a line for each result, a place in the scenario, and something behind it that does the work (a connector or a webhook). Copy the shape of a tool that works in the same contract. Its answer must be short, the best option first: the model sees about the first 1,500 characters.

## 5. Layer

`python3 tools/contract_forge.py layer plan.json --contract contract.json --layer live_layer.json -o layer.json`

Give `--layer` whenever the agent already has one: the result is the old layer with the changes. Lines `BY HAND` name what only you can write. For each action fill in `scenario` (its ID in the contract) and `slot` (the template's place for the account's text; the script names the slots there are).

## 6. Check and walk

After the install save the contract again (Newo MCP), the texts (`..._cv2_scenario_texts`) and the report (`..._cv2_install_report`; compare its `ran` time, an install takes some seconds):

`python3 tools/contract_forge.py check plan.json --contract contract.json --dialogs dialogs.json --texts texts.json --report report.json --layer layer.json`

- **RED: no test run.** Fix the contract or the dialog, not the plan, unless the plan was wrong.
- **LOOK:** decide, and write one line why.

`python3 tools/contract_forge.py walk plan.json --contract contract.json --dialogs dialogs.json --dialog SDU-01` prints the dialog with what the agent remembers after each line. Read it as the platform would: a value that changes from one person to another, `GATE CLOSED`, `STALE RESULT`. Walk SDU-01, each dialog with a repeated action, and one with a refusal.

What the script cannot see: whether a question sounds natural, whether two texts contradict each other, what the model does with a caller who changes the topic. That is your part.

# The worksheet: from the dialogs to the plan

`contract_forge.py` does the counting, you do the thinking. Keep its files in `projects/<business name>/contract/`.

## 1. Read

1. Save the whole tab: `get_values` on `Sample Dialogs!A1:J` → `dialogs.json`. Save the installed contract, the attribute `project_attributes_private_dynamic_cv2_contract` → `contract.json`. **Read it with `get_agent_contract` of Knowledge Studio**, `part: "contract"` (`../../nfb-harness/references/platform-tools.md`, "Reading the installed contract"; there also what to do when the tool is missing). An answer can be saved as it came; the script unwraps it.
2. `python3 tools/contract_forge.py read dialogs.json --contract contract.json -o plan.json`. The agent already has a layer of its own: add `--layer live_layer.json`, or its fields look like the template's. Check each `kind` (action or lookup): the script guesses it from the name, and only actions are checked against gates.
3. Settle the findings first. RED ones:

| Finding | What to do |
|---|---|
| `[contract fields] is not a tool` | The dialog was written before the agent existed. Take the real tool of the contract that carries this value |
| `no tool X in the installed contract` | Same tool, other name: write the real name in the dialog, or `"real"` in the plan. Really missing: step 4 below |
| `X is called without a word to the caller` | Add the agent's line before the call: `step-text.md`, "Words before every tool". A lookup in a `(T)` dialog runs before the reply. A tool that only notes a value gets no exception: take it out of the dialog, its value is an argument of the action. Other silent tools need `"silent": "<the reason>"` in the plan |
| `the closing gate opens before the questions ...` | The agent would be free to say goodbye before it asked them. Move the gate |
| `X runs 2 times with other data` | `repeating-actions.md` |
| `the second time is said before the first ran` | Reorder the dialog, or give the waiting value a field of its own |
| `not a possible number` | In Test Users take one from the safe range +1 650 555 0100 to 0199. The caller dictates it: write its digits in the dialog. A member or account number, not a phone: write it in groups of four (`1042 2033 81`), in Test Users too. A phone number that is wrong on purpose: another number of the safe range, or one with digits missing (`650 555 01`). It comes from caller ID and nobody says it: write `phone='caller ID'` |

## 2. Fields

One row for each value in `plan.json`, `fields`. The script guesses the level and the question from the dialogs; you decide.

| Level | Meaning | In the contract |
|---|---|---|
| `template` | the field and its place come from the template | nothing is added |
| `required` | the action is impossible or useless without it | in the action's gate; only a real value opens it |
| `asked` | asked every time, and a refusal is an answer | in the action's gate; "not given" opens it too |
| `optional` | asked only when it fits, or only noted | in no gate, never blocks |

- Where `../../nfb-design/references/contract.md` says "desired", it means `asked` and `optional` together. `asked` waits in the gate only until the question was answered or refused.
- **Ask of each value: what does the team do with a request that lacks it?** "Still calls back" means `asked` or `optional`. More than three or four required fields lose callers.
- `question`: word for word as in the dialog. Empty when it is never asked.
- `meaning`: what the value is, **what does not count**, and how an unclear answer is written down. "I'm a patient, I guess" is not a yes. "I couldn't pay last month" is not a refusal to pay.
- No example digits, names or addresses in `question` or `meaning`: the model reads them out or stores them. Describe the form in words. The dialogs hold the test users' real-looking values: none of them goes into the contract.
- One field holds one wish. "Call me and send an e-mail" needs two fields, or the second overwrites the first.
- **`only_when`** for a field that only one purpose needs, when the action serves several: `"only_when": {"signal": "<a signal of the contract>", "says": "the caller asks for a quote"}`.
- `questions_without_field`: each one becomes a field, a choice that changes the path, or "not a value". A question that nothing records will be skipped or asked twice.
- `given`: a value that reaches the action without a line of the dialog, with its source: `"user_phone": "caller ID, confirmed by the last four digits"`.

**How a value reaches the contract on a phone line:** as an argument of the action, through a recorder tool, or from the agent's own read-back. The caller's words alone do not count. Choose the way for each field; an argument of the action is the most reliable, because the action happens anyway.

**The caller's number:** `no_caller_id` stays empty when calls bring the number along, as on every ordinary phone line. No call ever does: the ID of the requirement that says why. `read` names each line in which the agent asks for a number it already has; the dialog is changed first.
**Values of the business** (`parameters` in the plan): each one gets a name for `nouns`, or `fact` when the agent only tells it: `parameters.md`.

## 3. Actions and gates

For each action answer in the plan or in `build-notes.md`:

1. **Before it:** which values and which consent. Consent counts only when it answers the final question, after all details were said, and it travels in the call itself.
2. **How it starts:** the model says the commit phrase and calls the tool in the same turn; a tool without a commit phrase gets its words from the step (`step-text.md`, "Words before every tool"). Which step holds both? On a phone line an action that has only a phrase and no tool of the model does not start.
3. **After it:** one line for each result: done, refused, nothing found, too slow, partly done. A result with no line is a silence or an invention.
4. **Twice by mistake:** the same request again must not run twice; a request with other data must run.
5. **The exits:** the caller declines, says goodbye, or wants something else. Each closing gate must open for them too.
6. **How long it may take:** a tool that stays open while the caller dictates (a card, an account or another long number) gets `"timeout_s": 60` in its entry under `platform_tools`. A caller who looks for the card or starts again needs more than 30 seconds, and after the limit the agent says that it could not check, although nothing is broken. Other tools keep the template's value. The price: if such a tool really hangs, the caller hears it after 60 seconds. This is for new agents; do not change a running agent for it.

**Too strict or too weak?** Say the shortest natural path aloud. Every "I still need ..." that the action works without is too strict. Then drop each required value in turn: if the action still runs, it is too weak.

## 4. A tool the contract does not have

Decide in this order: an existing tool with one more argument (most cases); the template's message to the team; only then a new tool. A new tool needs all of this, or it stays a promise: the action itself with its gate and its results, a tool for the model with a description and arguments, a commit phrase, a line for each result, a place in the scenario, and something behind it that does the work (a connector or a webhook). Copy the shape of a tool that works in the same contract. Its answer must be short, the best option first: the model sees about the first 1,500 characters.

## 5. Layer

`python3 tools/contract_forge.py layer plan.json --contract contract.json --layer live_layer.json -o layer.json`

Give `--layer` whenever the agent already has one: the result is the old layer with the changes, your own steps included. A field you took out of the plan stays in the layer until you remove it by hand. Lines `BY HAND` name what only you can write. For each action fill in `scenario` (its ID in the contract) and `slot` (the template's place for the account's text; the script names the slots there are).

## 6. Check and walk

After the install save the contract again (`get_agent_contract` of Knowledge Studio), the texts (`..._cv2_scenario_texts`) and the report (`..._cv2_install_report`; compare its `ran` time, an install takes some seconds):

`python3 tools/contract_forge.py check plan.json --contract contract.json --dialogs dialogs.json --texts texts.json --report report.json --layer layer.json --settings settings.json`

`settings.json` is the answer to a read of the setting `project_attributes_setting_calendar_injection_is_enabled` (or `{"<setting>": "<value>"}`). It is needed only when a caller names a day or a time of day in a dialog; `check` then looks for the calendar in three places (`known-steps.md`, "A day or a time").

- **RED: no test run.** Fix the contract or the dialog, not the plan, unless the plan was wrong.
- **LOOK:** decide, and write one line why.
- **The only way past a RED** is proof, not haste:
  - _A RED line is wrong._ Find the place in the installed contract or its texts that disproves it. Log: `RED set aside: <the line>, <the place that disproves it>`.
  - _The script cannot run_ (no Python, a crash). Do "The mental experiment" of `../SKILL.md` on the installed contract by hand, for SDU-01 and once for each action. Log: `contract check: by hand, <reason>`.
  - Then the test run may start. Write the script's fault into `build-notes.md` under "For Newo".

`python3 tools/contract_forge.py walk plan.json --contract contract.json --dialogs dialogs.json --dialog SDU-01` prints the dialog with what the agent remembers after each line. Read it as the platform would: a value that changes from one person to another, `GATE CLOSED`, `STALE RESULT`. Walk SDU-01, each dialog with a repeated action, and one with a refusal.

What the script cannot see: whether a question sounds natural, whether two texts contradict each other, what the model does with a caller who changes the topic. That is your part.

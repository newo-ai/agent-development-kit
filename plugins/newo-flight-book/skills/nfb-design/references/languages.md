# Languages: one answer for the dialogs and the contract

The agent's languages stand in six places: the requirement, the dialogs, two settings of the account, the multilingual switch and both voice connectors. **They are decided once, in one row of the Requirements tab; every other place copies that row.** The sample dialogs (`nfb-sample-dialogs`) and the contract (`nfb-contract-forge`) each have a step "Languages": both open this page and the row, and come to the same answer.

## The row

| Column | What to write |
|---|---|
| Requirement | in exactly this form: `Languages: primary English; secondary Spanish; multilingual no`. No second language: `secondary none`. Several: the most frequent first |
| Area | `card` |
| Source | one source for **each** language: `English: the website. Spanish: the owner, interview, 2026-12-27` |
| Status | `Agreed` only when the owner said yes to this row |

## A second language needs a source

| Where the language comes from | What it is |
|---|---|
| the owner asks for it | a requirement |
| real calls in that language (count them: `Spanish: 9 of 120 calls`) | a requirement, once the owner said yes |
| the texts or settings of an earlier agent, an old instruction, a guess from the area or the name of the business | **a question to the owner.** A row of its own, `OPEN`: "Does the agent need Italian? It stands only in the old instructions." Until the answer: no dialog, no setting, no word in the greeting |

**Example.** An earlier agent's texts name Italian, and its multilingual switch is on. Wrong: take over both and write the requirement as `Agreed`. Right: one `OPEN` row, one question to the owner, and `multilingual no`.

## The multilingual switch stays off

`project_representative_agent_multilingual` = `True` tells the agent that it may speak every language. It then understands its usual callers worse: a name, a number or a noisy line can be taken for another language.

- **`False` is right for almost every agent,** also for one with three or four languages. Each language that the business needs goes into the secondary languages.
- **`True` only when the owner asks for it in so many words** ("it must answer in whatever language people speak"). Name the effect above first. The row then says `multilingual yes`, and Source has `Multilingual: <who, their words, date>`.
- **"I can speak many languages" in the greeting is no reason for it.** It means the languages of the row.
- **An earlier agent has it on: do not copy it.** Tell the user: "Your earlier agent is set to speak every language. That makes it harder for it to understand your usual callers. I recommend naming the languages you need instead: <primary>, and <secondary, when there is a source>." For an agent that already works for the business this is a proposal, never a change on your own.

## Where the answer goes

| Place | Value |
|---|---|
| Sample Dialogs | which languages get a dialog, and the sentence in the greeting: `../../nfb-sample-dialogs/references/situations.md`, part 3. The title names the language: `SDU-13 · SPANISH · the caller speaks Spanish` |
| `project_representative_agent_primary_language` | the name in English: `English` |
| `project_representative_agent_secondary_languages` | a list of names: `["Spanish"]`; none: `[]` |
| `project_representative_agent_multilingual` | `False` |
| both voice connectors | the codes with region, primary first: `../../nfb-build/references/voice-and-languages.md`, §6.9 |

## The check

`python3 tools/languages_check.py requirements.json --dialogs dialogs.json --settings settings.json --connectors connectors.json`

It compares all these places and prints RED for each difference, for a second language without a source and for the switch without a wish. How to save the four files stands at the top of the script; from the connectors save only the four settings it names. Run it with the first two files when the dialogs are written, and with all four after the install and after every change of a language (check AT). **RED: no test run.** No Python: compare the places by hand, in the order of the table above.

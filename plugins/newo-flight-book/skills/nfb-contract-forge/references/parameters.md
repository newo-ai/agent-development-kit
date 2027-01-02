# One parameter, one place

From how many guests a party is large, how many minutes a table is held, how many days ahead somebody can book, a cancellation fee, the hours in which the team takes calls, a link: **values that the business sets and may change**. Each one stands **once**, in `nouns` of the layer. Every other place uses its name.

```json
"nouns": {"large_party_from": "10"},
"fields": {"is_large_group": {"...": "...", "compute": {"from": "party_size", "op": ">=", "default": "{noun:large_party_from}"}}},
"step": "A LARGE PARTY - {noun:large_party_from} or more guests: the team arranges it."
```

The install fills `{noun:<name>}` in everywhere: steps, questions, descriptions of fields and tools, gates, computed fields, slots. No own setting, no change of the core. Written out in two places, one of them keeps the old value after the next change: the agent says "from ten guests" and books a table for eleven.

## Generalise it while you forge

1. **Collect.** `contract_forge.py read` lists in `parameters` of the plan what the agent says in the dialogs: group sizes, minutes, hours, days, money, percent, opening spans, links. Add what stands only in a requirement. Dialogs in another language than English or Spanish: collect by eye.
2. **Decide for each one:**
   - It changes what the agent **does**, or more than one text needs it: a parameter. Give it a name and the bare value.
   - The agent only **tells** it when asked (the price of parking): `"name": "fact"`. It lives in the knowledge or the FAQ and nowhere in the contract.
3. **Name it after the thing and its kind:** `large_party_from`, `late_minutes`, `booking_days_ahead`, `cancel_fee`, `team_hours`, `menu_link`, `allergy_line` (a whole sentence).
4. **The bare value for a number:** `10`, not `10 guests or more`. Only a plain number can be compared; the words around it stand in the step.
5. `contract_forge.py layer` writes `nouns`. Use `{noun:<name>}` in the plan's questions and meanings and in every step you write.

## Rules that are easy to break

| Rule | What happens otherwise |
|---|---|
| No parameter inside another | The install fills in once, in the order of the list: the bracket may stay, and the model reads it |
| A computed field is written in full, without `_merge` | The template's field may name a setting of its own, and a number there wins over yours without a word |
| The name is spelled as in `nouns` | The condition never becomes true, and the agent does what it should leave to the team |
| Code beside the contract (the adapter of a booking system) has no number of its own | The fourth copy, which no check of the contract sees. It gets the value from the layer: in `settings.json` of a connection `{noun:large_party_from}`, or `{noun:large_party_from-1}` for "the largest that is still booked"; `build.py layer` fills it in |
| A text outside the contract (FAQ, a greeting, a text message) is not filled in | After a change it keeps the old value: change it in the same turn, or leave the value out there |

**An agent that runs on an older template** may still read its own setting for such a value: leave the setting there until the agent is rebuilt.

## Check it

`python3 tools/parameters.py layer.json --contract contract.json`; `contract_forge.py check`, `samples.py check` and the health check (H54) run the same test.

- **RED:** a value written out in two places, a name that nobody defined, a bracket left by the install, a parameter inside another, a comparison with words.
- **LOOK:** a value that stands by hand in one step (will the business change it?), two different group sizes, the same value in the FAQ.
- **In Test Cases** a limit is tested on both sides: for `large_party_from` = 10 one case with 9 guests and one with 10. The note of the case names the parameter, so a change of the value finds its cases.

# How a layer reaches the contract

The layer is one JSON value (`project_attributes_setting_cv2_contract_org_layer`), put on top of the template at `reinstall_agent`. A wrong place gives no error, only an agent that does not do it. `contract_forge.py layer` keeps to these rules; know them for what you write by hand.

| Rule | What happens otherwise |
|---|---|
| A key replaces the template's. `"_merge": true` keeps the rest, **two levels deep**. Below that, and for every list, you write the whole value | the other conditions of a gate or the other arguments of a tool disappear |
| Fill a **slot** (`"slots": {"<scenario>.<slot>": [steps]}`). It replaces the template's step, so put that step back as the last one | the template's tool and commit phrase are lost: the agent promises and nothing is sent |
| Writing `phases` replaces **all** steps of the scenario | the same |
| Only known keys are read. In a scenario: `phases`, `outcomes`, `guards`, `exit_gate` and others; not "extra_steps" or "notes" | the text installs without an error and never reaches the model. A newer template names such keys in the install report, `ignored_layer_keys` **(to confirm)**; `check` finds them in any version |
| `voice_tools`, `scenario_layouts` and other objects at the top are written as `[{"enabled_when": {}, "value": {...}}]` | the object is ignored |
| `nouns` is the one place of a value that the business sets; `{noun:<name>}` everywhere else (`parameters.md`) | one of the copies keeps the old value |
| `"initial_scenario": "<id>"` is plain text at the top | the agent starts with the template's purpose |
| **A scenario that the layer adds, or switches on, gets its layout:** one `scenario_layouts` with **all** scenarios of the agent, because it replaces the template's list. Where a day is agreed: a layout with `calendar` and `working_schedule` | the scenario works, but on the whole old instruction: several times as long, no calendar, rules lost (health check H51) |
| A value the caller says is `"kind": "collected"`. `fact` is for what the platform knows, `signal` for what it notices | no question, no reminder, the value is never taken |
| `"requirement": "hard"` opens a gate only with a real value; `"soft"` also with a refusal | a refusal closes the way for good |
| A new value of an action needs three things: the field, the tool's argument and its entry under the tool's `fields` | asked, heard, and missing in the message |
| An action done twice in one call: `"repeat_once"` in its scenario (`repeating-actions.md`). `clears` on a signal is no way to start again | the second booking runs on the first one's data |

**Know the template before you add.** The support pack already takes a message with the name, the number and its check, and can note intents, send a link and answer from the knowledge. Most new wishes are one more field on such an action.

**Read back after every install** (`../../nfb-build/references/apply-rules.md`): the report's time is new, `installed: true`, `conflicts` empty, `slots_filled` names your slot, and one phrase of each change stands in the scenario texts.

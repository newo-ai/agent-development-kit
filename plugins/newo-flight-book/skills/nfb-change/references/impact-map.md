# Impact map: what depends on what

Take every row that fits the change. "Dialogs" = Sample Dialogs tab (R2), "Cases" = Test Cases tab, "Layer" = `project_attributes_setting_cv2_contract_org_layer`.

| What changed | Places to check |
|---|---|
| **First words of the agent, or what it asks first** | all greeting places (below); first step of the first scenario in the Layer; dialogs, first lines; the call-back dialog; Cases |
| **Order or grouping of questions** | greeting; step texts; fields and gates (a gate must not wait for a value that is now asked later); commit phrases and read-backs; every dialog with these questions; Cases |
| **A requirement added or changed** | the dialogs that show it (a line or a service row); the contract through `nfb-contract-forge`; Cases; Contract Design after the install |
| **A dialog added, removed or its steps moved** | Requirements; the fields, gates, tools and number of scenarios through `nfb-contract-forge`, over **all** dialogs; Cases |
| **A report or webhook added or its payload changed** | a service row in the dialog; the field of each value; the report's conditions; a technical case |
| **A field added, removed, or required / desired** | Requirements; `build-notes.md` field table; field, level and gate; tool arguments; report fields; test users and the mock; dialogs; Cases |
| **A value of the business: a limit, minutes, a fee, hours, a link** | its one entry in `nouns` of the Layer (`../../nfb-contract-forge/references/parameters.md`); what the install does not fill in: the settings of a connection, the FAQ, greetings, text messages; dialogs; the Cases on both sides of the limit |
| **Wording of one line** | that step; the greeting if it says the same thing; other scenarios with the same line; dialogs; Cases |
| **When to transfer or end** | gates and routes; transfer settings; routing directory; the "never" list; dialogs; Cases |
| **A language added or changed** | the languages row with its source, first (`../../nfb-design/references/languages.md`); which languages the greeting names, and the dialog in the second language (`../../nfb-sample-dialogs/references/situations.md`, part 3); primary and secondary language settings; languages on **both** voice connectors; greeting, disclaimer, speaking style; Layer texts; translation switch; English translations in dialogs and Cases |
| **Business or agent name** | business name, phonetic name, agent name; all greeting places; persona; Layer; sheet header |
| **Data in the mock or the knowledge base** | Test Users tab; the mock project (new version, published, checked again) or the topic; dialogs and Cases that say this data |

## Greeting places

Checked on a live agent.

| Setting | Who uses it |
|---|---|
| `project_representative_agent_voice_greeting_phrase` | base text for phone and web calls |
| `project_representative_agent_voice_greeting_phrase_recent_returning` | a caller who calls again soon |
| `project_representative_agent_voice_greeting_phrase_later_returning` | a caller who returns later |
| `..._recent_returning_after_transfer`, `..._later_returning_after_transfer` | after a failed transfer, if the account has them |
| `project_representative_agent_chat_greeting_phrase` | chat |
| `project_representative_agent_voice_disclaimer_phrase` | said before the greeting |
| `project_attributes_private_dynamic_voice_greeting_phrase` | **the text the phone really says** |

- Empty returning greetings are not silent: the platform builds a default from an English text. Fill them in the agent's language.
- **The phone copy.** The last setting is a ready text: disclaimer + space + voice greeting, with the phonetic business name if there is one. The platform builds it at the account setup. A changed greeting and `reinstall_agent` do **not** rebuild it. The opening hours have such a copy too.
- **What to do with it:**
  1. After any change of the greeting, the disclaimer, the business name or the hours, run the account setup (`../../nfb-harness/references/platform-tools.md`, "The account setup"), under the same "yes" as the change. Never write the ready text by hand: the platform overwrites it.
  2. `newo_request` gives `***` for the ready text. Read it with `get_agent_contract` of Knowledge Studio, `part: "greeting"`, then confirm it with a new phone call.
  3. Do not publish the project only to rebuild it: a publish can replace other settings.

# Impact map: what depends on what

Take every row that fits the change. "Dialogs" = Sample Dialogs tab (R2), "Cases" = Test Cases tab, "Layer" = `project_attributes_setting_cv2_contract_org_layer`.

| What changed | Places to check |
|---|---|
| **First words of the agent, or what it asks first** | all greeting places (below); first step of the first scenario in the Layer; dialogs, first lines; the call-back dialog; Cases |
| **Order or grouping of questions** | greeting; step texts; fields and gates (a gate must not wait for a value that is now asked later); commit phrases and read-backs; every dialog with these questions; Cases |
| **A field added, removed, or required / desired** | Requirements; `build-notes.md` field table; field, level and gate; tool arguments; report fields; test users and the mock; dialogs; Cases |
| **Wording of one line** | that step; the greeting if it says the same thing; other scenarios with the same line; dialogs; Cases |
| **When to transfer or end** | gates and routes; transfer settings; routing directory; the "never" list; dialogs; Cases |
| **A language added or changed** | primary and secondary language settings; languages on **both** voice connectors; greeting, disclaimer, speaking style; Layer texts; translation switch; English translations in dialogs and Cases |
| **Business or agent name** | business name, phonetic name, agent name; all greeting places; persona; Layer; sheet header |
| **Data in the mock or the knowledge base** | Test Users tab; the mock project (new version, published, checked again) or the topic; dialogs and Cases that say this data |

## Greeting places

Checked on a live agent on 22.12.2026.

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
- **The phone copy.** The last setting is a ready text: disclaimer + space + voice greeting, with the phonetic business name if there is one. The platform builds it at account setup (project import or publish). A changed greeting and `reinstall_agent` do **not** rebuild it.
- **What to do with it:**
  1. **Temporary workaround, only with the user's "yes"**, until Newo names a supported way to rebuild it: after any change of the greeting, the disclaimer or the business name, ask the user, then write the composed text into it with `update_attribute`.
  2. The value reads back as `***`. Confirm it with a new phone call.
  3. Add one line under "For Newo" in `build-notes.md`. The ADK says not to edit this setting by hand, and the platform can overwrite it, so check it again after each publish or template update.
  4. Do not publish the project only to rebuild it: a publish can replace other settings.

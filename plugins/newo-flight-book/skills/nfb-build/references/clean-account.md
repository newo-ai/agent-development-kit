# A clean account: nothing of an earlier agent stays

**Only three things of the old account stay: its ID (IDN), its phone number and its keys.** Everything else is taken anew: the account's name on the platform, the website, the settings, the connectors with their settings, the webhooks, the projects, the knowledge, the callers it remembers.

Settings are a part of the agent, like the contract. An agent that is put on an account with a past brings **all** its settings with it, and everything of the agent before it goes. One forgotten value is enough: the agent links to another website, opens at other hours, or speaks of another business.

**The simple way is a new account** (`create.md`, §6.1). Recommend it. Use an account with a past only when the user names that account for this purpose.

## May this account be emptied?
All five are true, or you do not empty anything:

1. **The user chose exactly this account**, by name and ID, and knows that the agent on it now will be gone (`../../nfb-harness/references/which-agent.md`).
2. **No real caller reaches it**, it is not production, and nothing marks it "do not change".
3. **Nobody else works or tests on it now** (`../../nfb-change/references/test-copy.md`, points 1 to 4).
4. **The way back is saved:** all settings, both voice connectors without their keys, the other connectors and the webhooks without their secrets, the contract layer, the list of projects and versions, the knowledge topics.
5. **It runs the template and the industry pack that the new agent needs** (`create.md`, §6.2). It does not: a new account, no conversion.

Then one question, with the number of values: "I will empty <name>, <organization>, <IDN>, and set it up as <new agent>. 212 old settings go. Only its ID, its phone number and its keys stay. The old values are saved. OK?" This "yes" covers the emptying and the new setup, once. Deleting is not covered: a project, a connector or a topic that can only be deleted goes to Newo support, sent by the user.

An agent that stays and only changes is **not** emptied: `../../nfb-change/SKILL.md`.

## The order
0. **List what is on the account,** all nine kinds of the table below, before you change anything.
1. **Make one list of all settings, four groups.**
   - _Stays:_ the ID, the phone number and its connector, keys.
   - _Not the earlier agent's, so do not empty it:_ **the switches of the contract**. They belong to the template, and their right value is the template's: the names that begin with `project_attributes_setting_cv2_`, and these (as of 27.12.2026): `project_attributes_setting_` + `field_contract_enabled`, `v2v_compact_instruction_enabled`, `v2v_prompt_once_per_session`, `directives_version`, `thoughts_version`, `session_max_duration_s`, `outbound_wait_for_hello_s`, `return_after_transfer_enabled`, `return_same_caller_enabled`. The names that begin with `project_attributes_private_` stay too: the platform writes them itself. The account setup sets the switches only on a new account: emptied, they stay empty, and the contract is off. Compare them with an agent newly created from the same template, when you have one. Two of the `cv2` names are texts of the earlier agent and are not kept: `…_cv2_contract_org_layer` (its contract layer) and `…_cv2_contract_declaration` (a whole contract of its own).
   - _New value:_ everything the notes and the requirements name.
   - _Emptied:_ all the rest, also what you do not know. Never leave a value because it looks harmless; a value you want to keep moves to _New value_, with its reason.
2. **Write the list in one go**, with no call or chat open (`../../nfb-harness/references/platform-tools.md`, "Write settings in one go"). A hidden value shows as `***`: you cannot judge it, so name it to the user.
3. **The connectors are settings too:** both voice connectors, every other connector of the earlier agent (its booking system, its mailbox, its mock), the webhooks, and `client_website_url` of the connector `newo_chat`. The account setup creates the chat connector only when it is missing and does not change the website in it afterwards. The chat's demo link holds a secret: never print it.
4. **Run the account setup**, so that the ready copies (greeting, hours, business context) and the contract are made from the new values. Never write such a copy by hand. The setup does not bring back what the creator once found out (address, country, questions and answers, website), and it fills other empty settings with the template's defaults. So the _New value_ list is written before the setup **and once more after it**.
5. **Reset the callers** who tested the earlier agent: their names, bookings and last requests live with the caller, not in the settings.
6. **Read everything back** and run check AU.

## Check AU: is anything left?
**No test call, no chat and no invitation to the user before this check is OK.** It reads the account, not your list of what you did. A new account passes through it too: the creator filled it from public pages. Run it after the first setup and after every later install on an account with a past.

| # | Kind | Must be true | Where to look |
|---|---|---|---|
| 1 | Account name | the name of this agent's business | the account's name in Knowledge Studio and in the Builder. It is wrong: ask the user to rename the account |
| 2 | Business facts | website, address, hours, questions and answers, menu, phone numbers and e-mails are those of the Requirements tab | the business settings, and the copies: `agent_creator_source`, `agent_creator_business_info_website_url`, `project_business_website_url` |
| 3 | Settings | every value that is not empty has an origin: written by this project, or made by the platform in the setup. No third kind | all settings, by a script and not by eye |
| 4 | Languages | the agreed ones; the stored translations are in the agent's language (for an agent in English old ones are harmless) | check AT; `lang` in `project_attributes_private_dynamic_cv2_core_texts` (hidden in Knowledge Studio: read it through the Newo MCP) |
| 5 | Connectors, webhooks | only those this agent uses, with its values; `client_website_url` of `newo_chat` is its website | the connector list and the webhook lists; read only named settings, never a key |
| 6 | Projects | only `naf` and the projects of this agent | the project list **and** the list of linked projects: an unlinked project is still there |
| 7 | Knowledge | only topics of this business | the topic list |
| 8 | Callers and people | the testers were reset; everybody with access is known to the user | the list of people with access: show it to the user, who decides |
| 9 | Test mode | you know which one is on, and you said it | `project_attributes_setting_test_mode`, read after the last install: an install can put it back. What it means for texts: check AV |

**Then search everything once more** for the earlier agent: its names, web domains, phone numbers, e-mail domains, city. You collected these words in step 0. No hit.

**One hit or one wrong row is a Fail: nobody calls.** Fix it, run the setup again, and run all nine rows again. What only Newo support can remove (a project, a topic, a connector) keeps the check on Fail until it is gone, or until the user accepts it by name.

**Write the result into the Implementation Log**, one line: `Check AU: OK, 9 of 9, <n> settings read, 0 hits for <the words searched>`. With no such line the check was not done, and the test run does not start (`../../nfb-test/references/run.md`).

A tool that empties an account and prints this report is **(planned)**. Until it exists, do it by this page.

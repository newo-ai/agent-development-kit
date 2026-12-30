# A clean account: nothing of an earlier agent stays

**Only three things of the old account stay: its ID (IDN), its phone number and its keys.** Everything else is taken anew: the account's name on the platform, the website, the settings, the connectors with their settings, the webhooks, the projects, the knowledge, what it remembers about the testers.

**One thing is not removed: the records of people who called or wrote before.** They stay on the account, so a person from that time who calls again may be greeted by an old name or an old booking. Tell the user, with the number of records, before they agree. The user does not want that: a new account.

Settings are a part of the agent, like the contract. An agent that is put on an account with a past brings **all** its settings with it, and everything of the agent before it goes. One forgotten value is enough: the agent links to another website, opens at other hours, or speaks of another business.

**The simple way is a new account** (`create.md`, §6.1). Recommend it. Use an account with a past only when the user names that account for this purpose.

## May this account be emptied?
All five are true, or you do not empty anything:

1. **The user chose exactly this account**, by name and ID, and knows that the agent on it now will be gone (`../../nfb-harness/references/which-agent.md`).
2. **No real caller reaches it**, it is not production, and nothing marks it "do not change".
3. **Nobody else works or tests on it now** (`../../nfb-change/references/test-copy.md`, points 1 to 4).
4. **The way back is saved:** all settings, both voice connectors without their keys, the other connectors and the webhooks without their secrets, the contract layer, the list of projects and versions, the knowledge topics. A setting that shows as `***` is not saved: read it through the Newo MCP. It is still `***`: it is not emptied.
5. **It runs the template and the industry pack that the new agent needs** (`create.md`, §6.2). It does not: a new account, no conversion.

Then one question, with the number of values and a link to the full list in the project folder (name, old value, new value or empty): "I will empty <name>, <organization>, <IDN>, and set it up as <new agent>. 212 old settings go, here is the list. <n> hidden settings I cannot read, so I leave them as they are: <names>. Only its ID, its phone number and its keys stay, and the records of <n> earlier callers. The old values are saved. OK?" This "yes" covers the emptying and the new setup, once. Deleting is not covered: a project, a connector or a topic that can only be deleted goes to Newo support, sent by the user.

An agent that stays and only changes is **not** emptied: `../../nfb-change/SKILL.md`.

## The order
0. **List what is on the account,** all nine kinds of the table below, before you change anything.
1. **Make one list of all settings, four groups.**
   - _Stays:_ the ID, the phone number and its connector, keys.
   - _Not the earlier agent's, so do not empty it:_ **the switches of the contract**. They belong to the template, and their right value is the template's: the names that begin with `project_attributes_setting_cv2_`, and these (as of 27.12.2026): `project_attributes_setting_` + `field_contract_enabled`, `v2v_compact_instruction_enabled`, `v2v_prompt_once_per_session`, `directives_version`, `thoughts_version`, `session_max_duration_s`, `outbound_wait_for_hello_s`, `return_after_transfer_enabled`, `return_same_caller_enabled`. The names that begin with `project_attributes_private_` stay too: the platform writes them itself. The account setup sets the switches only on a new account: emptied, they stay empty, and the contract is off. Compare them with an agent newly created from the same template, when you have one. Two of the `cv2` names are texts of the earlier agent and are not kept: `…_cv2_contract_org_layer` (its contract layer) and `…_cv2_contract_declaration` (a whole contract of its own).
   - _New value:_ everything the notes and the requirements name.
   - _Emptied:_ all the rest, also what you do not know, but not a value that you could not read (step 2). Never leave a value because it looks harmless; a value you want to keep moves to _New value_, with its reason.
2. **Write the list in one go**, with no call or chat open (`../../nfb-harness/references/platform-tools.md`, "Write settings in one go"). A value that you could not read (`***`) stays as it is: you cannot judge it and could not put it back, so name it to the user.
3. **The connectors are settings too:** both voice connectors, every other connector of the earlier agent (its booking system, its mailbox, its mock), the webhooks, and `client_website_url` of the connector `newo_chat`. The account setup creates the chat connector only when it is missing and does not change the website in it afterwards. The chat's demo link holds a secret: never print it.
4. **Run the account setup**, so that the ready copies (greeting, hours, business context) and the contract are made from the new values. Never write such a copy by hand. The setup does not bring back what the creator once found out (address, country, questions and answers, website), and it fills other empty settings with the template's defaults. So the _New value_ list is written before the setup **and once more after it**.
5. **Reset the callers** who tested the earlier agent: their names, bookings and last requests live with the caller, not in the settings.
6. **Read everything back** and run check AU.

## Check AU: is anything left?
**No test call, no chat and no invitation to the user before this check is OK.** It reads the account, not your list of what you did. A new account passes through it too: the creator filled it from public pages. Run it after the first setup. After every later install on an account with a past run rows 1 to 7 and 9 again; what the user has already answered is not asked again. **Row 8 is checked once, before the first test:** after it the agent knows the testers from your own tests.

| # | Kind | Must be true | Where to look |
|---|---|---|---|
| 1 | Account name | the name of this agent's business | the account's name in Knowledge Studio and in the Builder. It is wrong: ask the user to rename the account |
| 2 | Business facts | website, address, hours, questions and answers, menu, phone numbers and e-mails are those of the Requirements tab | the business settings, and the copies: `agent_creator_source`, `agent_creator_business_info_website_url`, `project_business_website_url` |
| 3 | Settings | no value of the earlier agent. How to sort them: below | all settings, by a script and not by eye |
| 4 | Languages | the agreed ones; the stored translations are in the agent's language (for an agent in English old ones are harmless) | check AT; `lang` in `project_attributes_private_dynamic_cv2_core_texts` (hidden in Knowledge Studio: read it through the Newo MCP) |
| 5 | Connectors, webhooks | no website, number, address, mailbox or system of the earlier agent in any of them; `client_website_url` and `color` of `newo_chat` are this business's (`settings.md`, §6.5). The template creates many connectors itself: one that this agent does not use, with no foreign value, is not a hit. **A calendar somebody signed in to** does not show whose it is: ask the user whether it is this agent's | the connector list and the webhook lists; read only named settings, never a key |
| 6 | Projects | only `naf` and the projects of this agent | the project list **and** the list of linked projects: an unlinked project is still there. A project of the earlier agent goes to Newo support, sent by the user |
| 7 | Knowledge | only topics of this business, and the topics that the setup makes itself | the topic list, read **after** the setup |
| 8 | Callers and people | before the first test: the testers are unknown to the agent; everybody with access is known to the user | callers: below. The list of people with access: show it to the user, who decides |
| 9 | Test mode | you know which one is on, and you said it | `project_attributes_setting_test_mode`, read after the last install: an install can put it back. What it means for texts: check AV |

**Row 3, how to sort.** Let a script put every setting that is not empty into the first group that fits:
1. written by this project (your list from step 1);
2. made by the platform: the name begins with `project_attributes_private_`;
3. the same value as on an agent newly created from the same template, when you have one to compare with;
4. the rest. Read it value by value. **A fact about a business is a hit:** a name, a place, a price, a phone number, an address, a text for callers, a language. An on/off switch, a number of seconds or a template text without such a fact is no hit: count it as "not traced". A switch that changes what callers hear (test mode, reports, transfers, texts, languages) is compared with the notes in any case.

**Row 7: what the setup makes comes back.** A leftover can also be made by the installation itself: the setup writes the template's own topics and texts every time, and deleting them does not help. So read the account after the last setup, never before it. A topic that carries the template's step names and no fact of a business is the template's: name it in the result. It gets into a call: a defect of the template (`../../nfb-debug/references/mine-or-the-template.md`).

**Row 8, the callers.** `GET /api/v1/bff/conversations/user-personas?page=1&per=50` lists who talked to the agent, most recent first. Find the testers by their numbers. Whoever is on it from the time of the earlier agent may be greeted by an old name or an old booking. The sure way: test from a number that never called this account, and in the chat with a new persona for each case. It must be the same number: say so to the user, and ask Newo support for the reset; emptying a caller's data by hand is **(to confirm)**.

**Then search everything once more** for the earlier agent: its names, web domains, phone numbers, e-mail domains, city. You collected these words in step 0. No hit. Take only words that name the earlier business. A word that the template itself uses (a language, an industry) finds the template's own texts: such a find counts only in a value that this project or the earlier agent wrote.

**One hit or one wrong row is a Fail: nobody calls.** Fix it, run the setup again, and run the rows again. What only Newo support can remove (a project, a topic, a connector) keeps the check on Fail until it is gone, or until the user accepts it by name.

**Write the result into the Implementation Log**, one line: `Check AU: OK, 9 of 9, <n> settings read, <m> not traced, 0 hits for <the words searched>`. With no such line the check was not done, and the test run does not start (`../../nfb-test/references/run.md`).

A tool that empties an account and prints this report is **(planned)**. Until it exists, do it by this page. Three things stay with you even then: whose calendar is signed in, who has access to the account, and the words of the earlier agent on an account that was never emptied before (nothing has recorded them: collect them in step 0).

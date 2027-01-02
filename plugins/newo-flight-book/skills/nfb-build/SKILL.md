---
name: nfb-build
description: Step 5.1 of the NFB Harness. Create one Newo agent through Knowledge Studio, write its settings, routing directory, knowledge, voice standard and languages, apply the contract layer, read everything back and run checks A to AV. Use when a Newo agent is created, configured, re-installed or checked before a call, or needs a local phone number. Only for a project run with a Flight Book.
---

# Step 5.1: build the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break. Read `../nfb-harness/references/platform-tools.md` before the first platform call.

**Needs:** the user's "yes" to `build-notes.md`. **Rows 1 to 3 already run in step 4.2** (row 9 too, when booking is the main target action), between the lines of the dialogs and their tools (`../nfb-sample-dialogs/SKILL.md`); the other rows wait for the finished design.

## Order

| # | Do | Read first |
|---|---|---|
| 1 | **The user chose one of the three ways: that is this "yes"**, go to row 2 (`../nfb-discovery/references/first-question.md`). Otherwise get the explicit creation "yes" (the agent, the Terms of Service and the Privacy Policy **with a working link to each**, the tests). Show the full setup list ("Right after creation" and the knowledge) in plain words and say that this "yes" covers it, the tests and the fixes of the test runs, and nothing later. If the country is outside the five with numbers, say so before creation. | `references/create.md`, `references/phone-number.md` |
| 2 | Call `create_agent` **once**, with a fixed `idempotency_key`. Follow `get_agent_creation`. Never create a second one. | `references/create.md` |
| 3 | **Tell the user the agent's name, ID and phone number in the message in which you say that it exists.** **Name the account** `<business> - <what it does> [STAGE]` (`../nfb-harness/references/roles.md`). Check the template and the install report. Write the IDN in the notes, the sheet header and the Agents tab. Write the Flight Book link into the agent. | `references/create.md` |
| 3a | **Step 5.1a, in the same turn:** links to both accounts into row 5.1a of the plan, and one short message: please add a card to the agent **and** to Knowledge Studio, nothing is charged for the agent now. They do not want to: accept it and go on. Explain more only when asked. Do not wait for it. | `references/payment-methods.md` |
| 3b | **The user gave an account with a past for another agent:** empty it first, before row 4, with the user's "yes" for exactly this account. The agent on it stays and only changes: empty nothing (`references/create.md`, "On an existing account"). | `references/clean-account.md` |
| 3c | **`tools/build.py start ... --book <spreadsheet ID>`**, with the user's "yes" in their own words. From here on it names the next step, and keeps the install and the tests closed until everything before them is ready. | `../nfb-harness/SKILL.md`, "The build" |
| 3d | **An industry with a sample agent:** `tools/samples.py start <sample> --why "<one sentence>"` right now, with the sample that `samples.py pick` named. It writes the base into `contract/`; the dialogs and the contract are changed from there. | `../nfb-harness/references/samples.md` |
| 4 | Business form, persona, functions, **the web chat in the brand colour of the business (§6.5)**, test mode, test addresses. | `references/settings.md` |
| 5 | Voice standard, and **the sound behind the voice that fits the industry** into both voice connectors: `contract/voice.json`, or `python3 tools/sound.py "<industry>"`; only the owner's own wish makes a line silent. Languages from the languages row (`../nfb-design/references/languages.md`): the account's primary and secondary languages, multilingual `False`, and the codes on **both** voice connectors, read back at once; a failed write has its own steps. Dialect rules when they apply. | `references/voice-and-languages.md` |
| 6 | Primary language not English: set `project_attributes_setting_cv2_translate_directives` to `True` (check G). | `references/checks-a-r.md` |
| 7 | Routing directory, when calls go to several departments, lines or people. | `references/routing-directory.md` |
| 8 | Knowledge. 31 pages or more: the small base now, the large one in the background. | `../nfb-data/references/knowledge.md` |
| 8a | **A system with a ready connection** (`tools/samples.py connections`, for example a restaurant's reservation page on Google, or SevenRooms): `samples.py connect <name>`, then its `README.md`, on its simulator; no mock of your own. Otherwise a reason at level 3: install the mock project, check that its `urgent_message` has `cv2_passthrough="tool_result"`, and connect the lookup tool. **No chat yet:** you prove it in row 13. | `../nfb-data/references/mock-project.md` |
| 9 | Booking is the main target action: switch to the appointment pack before you write any layer. It is **not yet tested on a Studio-created agent**: check the install report, and go back to the support pack if it fails. | `../nfb-harness/references/agent-anatomy.md` (last table) |
| 10 | The account setup (it installs the contract too; `reinstall_agent` alone leaves the old hours and phone greeting), then read every value back. | `../nfb-harness/references/platform-tools.md`, "The account setup"; `references/apply-rules.md` |
| 11 | **Take the layer that `nfb-contract-forge` made in step 4.3** (no layer yet: its rows 1 to 10 now), never one from memory. Rows 4 to 10 can change the installed contract: save it again and run its row 10 once more. Say what will change, then `tools/build.py read --before` and install. **Made from a sample:** `tools/build.py layer` wrote `contract/install.json`, the layer together with its settings: first create what stands in `contract/create.json` (one unknown name, and `update_attributes` writes nothing), send `install.json` with `update_attributes`, `contract/voice.json` with `update_connector_settings`, then `reinstall_agent`. The creation "yes" covers it when it explicitly named the first install and test cycle, otherwise ask. | `../nfb-contract-forge/SKILL.md`, `references/apply-rules.md` |
| 11b | **Check what is installed, not what you wrote** (made from a sample: `tools/build.py read` does it all, with `samples.py check`): `tools/contract_forge.py check` with the contract, texts and report read back after the install with `get_agent_contract` of Knowledge Studio. **RED: no test run, not even one chat** (the script is wrong or cannot run: same place, "The only way past a RED"). Then `walk` SDU-01 through the gates. | `../nfb-contract-forge/references/worksheet.md`, "Check and walk" |
| 11a | **Fill the Contract Design tab** from the contract that is installed now, with `tools/contract_tab.py`, and answer its self-check. Also when no layer of your own was applied. After the first real call or chat fill Scenario Blocks. | `../nfb-sheet/references/summary-and-contract-tabs.md`, `../nfb-design/references/scenario-blocks.md` |
| 12 | All checks: A to R and AL, S to AK, AM to AV. Fix, then report in five lines. A check that needs a call is closed in the test run. | `references/checks-a-r.md`, `references/checks-s-ak.md`, `references/checks-from-runs.md` |
| 12a | **The short health check, before the first test:** `tools/health_check.py` on the settings read back now. It finds known mistakes of earlier agents that the checks above do not look for. `tools/build.py read` after the install runs this, the contract check and the blocks check together, and shows every setting that the install put back to its default. RED: repair it or prove it wrong before row 13. Write its line into the Implementation Log. **It also brings the Flight Book up to date** (call links, Contract Design, Scenario Blocks, tasks) and checks that the agent holds the link to it. No test run starts before. | `../nfb-health-check/SKILL.md`, "An agent that this project builds" |
| 13 | Only when row 11b lets you chat. At level 3 first prove the mock: found, not found and error, in the log **and** in what the agent says (`../nfb-data/references/mock-project.md`, step 7). Then the smoke test: `tools/chat_run.py run ... --build "<install report ran>" --smoke 4` and **one call** by the test caller of Knowledge Studio. It cannot run: record `build.py no-test-caller --why "..."` and go on with the text run. A transfer, a text message, the read-back of a number and the second language are heard now, not after thirty cases. **Do not ask the user to test by phone yet**; the user's first call comes after the first text cases (`../nfb-test/references/run.md`, §8.4a). Fill the Test Cases tab (step 5.2) and **start the text run in the same turn, without asking** (`nfb-test`, step 5.3). | `references/create.md`, `../nfb-test/references/cases.md` |
| 13a | **Show the map of the scenarios** (`tools/call_diagrams.py map`): what the agent can do now, what is in work, what comes next. Again when it changes noticeably. | `../nfb-plan/references/terms-and-diagrams.md`, section 4 |
| 14 | Request the local number, if the user wants it. | `references/phone-number.md` |

## Before every write to the agent

- [ ] The user said "yes" to this change, or the creation "yes" covers it (the setup list, a fix of a test run).
- [ ] No voice or web session is open.
- [ ] This is the agent of this project, not a production account.
- [ ] Before a layer change: you read the live layer just now, your change is made on that text (G18), and the old value is in `build-notes.md`, for a roll-back.
- [ ] Before a deploy: a probe event was handled (check Z).

## After every write

Read the value back. Report the value you read, not the value you meant to write. After an install or a publish read back the whole list of settings this project changed (`references/apply-rules.md`, G17).

## Done when

- [ ] Both voice connectors show the languages (check AN), or the reason stands in `build-notes.md`: Gemini 2.5, Grok, or the known write fault.
- [ ] The name of the account and the Agents tab say `STAGE` (health check H48), and both voice connectors have the quiet sound of the industry (H47).
- [ ] Each layout is short and complete (H49 to H51): measured in the first test call. One is above its limit: you shortened it, or the user confirmed it (`../nfb-health-check/references/layouts.md`, "Above the limit").
- [ ] Row 5.1a of the plan holds the links to both accounts, and the user was asked for the payment methods.
- [ ] `tools/build.py` stands at step 8 or later.
- [ ] No failed check is open, or it is recorded as a defect for Newo.
- [ ] Check AU is OK, 9 of 9, on a new account too, and its line stands in the Implementation Log (`references/clean-account.md`).
- [ ] Every phone number and e-mail in the settings and connectors is a tester's or the agent's own.
- [ ] The web chat has the brand colour and this business's website, and Contract Design names the source of the colour; or the user knows why not.
- [ ] Every function in the notes is a scenario or a tool in the installed contract (check R).
- [ ] At level 3: found, not found and error are proven: the log shows each request to the mock project and its answer, and the agent said it; no test records are in the knowledge base.
- [ ] `tools/contract_forge.py check` on the installed contract prints 0 RED, and SDU-01 was walked; or the Implementation Log says why not, as `../nfb-contract-forge/references/worksheet.md` allows.
- [ ] The log has the line `Health check, before the first test: 0 RED`. The Flight Book is up to date: `python3 tools/book_state.py <IDN>` prints "Nothing is open".
- [ ] The Contract Design tab shows the installed contract, with the self-check answered: `tools/book_check.py` says OK.
- [ ] The test caller read all cases (`start_assessor_run` with `check_only`), or the Implementation Log has the line `No test caller: <reason>`.
- [ ] The Test Cases tab is filled and the text run has started. The user was not asked to test by phone.

Next: `nfb-test`, started in the same turn, not on request.

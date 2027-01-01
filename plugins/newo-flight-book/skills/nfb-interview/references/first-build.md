# The first build

Creation, terms, number and payment: `../../nfb-build/references/create.md`. The agent is created as Support like every other one; what follows turns it into an interviewer. The creation message names this list, so that one "yes" covers it.

## The order

1. **Save** all settings and both voice connectors as they are now. Secrets only as "set" or "empty".
2. **The account settings** of `settings.json` ("account"). A setting that does not exist is created.
3. **The project `interview_plan`.** The place of the test plan is this project, not the account.
   1. Write the "project" settings of the kit into its `attributes.yaml`, and empty every address, account ID and secret that stands there.
   2. Create the project when it is missing (`create_project`), and a version of it (`create_project_version`).
   3. Write **every** file of the folder into the version (`write_project_version_files`), read each one back (`read_project_version_files`) and compare it.
   4. Publish (`publish_project_version`), then activate (`activate_project_version`).

   `newo push` of the Newo CLI does steps 2 to 4 when it is installed and signed in. The names in brackets are tools of the Newo MCP: use them only when it is connected already, and never ask the user to connect it. Neither is there: the same steps with `newo_request` of Knowledge Studio **(to confirm: not tried with a project)**.
4. **The pack:** the content of `pack.json`, as one line of JSON, into `project_attributes_setting_cv2_industry_declaration` (with `update_attributes`: it keeps a JSON text as text, `../../nfb-build/references/apply-rules.md`, G19), and its name into `project_attributes_setting_cv2_industry` (the kit writes `interview_industry`) **(to confirm: the name that comes with the pack)**. The program first, the pack second: a pack whose program is missing has a tool that nobody answers.
5. **Both voice connectors** with the "connectors" settings. Only with `update_connector_settings` of the Knowledge Studio connector: it changes the settings you name and keeps the others. Never a raw `POST`: that one replaces the whole list.
6. **Account setup** (`cv2_install`), then the sync of the voice connectors. The compare in step 7 comes after it, because the setup writes settings of its own.
7. **Read back** and compare: `python3 <plugin folder>/tools/interview_kit.py live <kit> live.json connectors.json`. Without the second file it is red: wrong connector settings cut candidates off.

**A new build of the project puts its settings back to the values in its files, the test plan included.** That is why the kit's values stand in `attributes.yaml`. After every activation compare again all the same, before the next call.

## Before the first call

A test call costs units and a person's time; these checks cost seconds. All green, or no call.

| Check | How | Without it |
|---|---|---|
| Short health check, no RED open: `tools/health_check.py` with the settings (the hidden values from `get_agent_contract`, `../../nfb-harness/references/platform-tools.md`) and both voice connectors, `--agent <IDN> --book <link>`, and its line in the Implementation Log (`../../nfb-health-check/SKILL.md`, "An agent that this project builds"). On an interview agent two REDs are known false alarms, prove them in the text each time: H5 for "say nothing else", H29 for the end of the call (the closings are its phrases). The gate below counts them all the same: it refuses the run three times, then lets it start; name them to the user as open. Then the record for Knowledge Studio (the same section, `--contract-sha256`), with `red` lowered by the false alarms you proved | the known mistakes of other agents, found by a candidate |
| `project_attributes_agent_flight_book_url` holds the link of this Flight Book | settings | the next session makes a second book |
| The harness's own gate: `python3 <plugin folder>/tools/book_state.py <IDN>` prints "Nothing is open", but for the two false alarms above | it reads what `sheet_sync.py links`, `health_check.py --agent` and `interview_book.py gate --before calls` have proven | the run is refused (in Claude Code), or starts on an old book |
| The words of a chat are off: `project_attributes_setting_scenario_channel_versions_enabled` is `False` or empty. H43 of the health check is RED: switch `project_attributes_setting_chat_native_tools_enabled` off; never switch `project_attributes_setting_promised_action_check_enabled` on here, because "Got it." does not name its action | settings | an interview is only a call; the chat version of a step has not been tried with the pack |
| Install report `installed: true`, no error in the log of the setup | `create.md`, 6.2 | nothing works, and every call is wasted |
| `next_interview_line` stands in the start set of **both** voice connectors | read the connectors | the tool reaches the model some seconds after the start; a quick "yes" meets a model that makes up a question |
| The start instruction names this school, and no name of the creation is left in it | read the compiled start instruction | the agent uses a wrong name |
| Exactly one notice about the recording | disclaimer setting + greeting; what the phone really speaks: `get_agent_contract`, `part: "greeting"` | it is said twice; an empty disclaimer lets the platform add its own |
| `stop_sensitivity` is `low` on both connectors | read the connectors | pauses are taken for the end of an answer |
| The contract check: `contract_forge.py check` on the installed contract prints 0 RED | `../../nfb-contract-forge/references/worksheet.md`, "Check and walk" | the calls prove only that the contract is wrong |
| Final phrases in the installed contract equal `pack.json` of the **last** build | installed contract | the agent does not hang up, or hangs up in the middle |
| Both connectors run the voice model (`v2v_mode`), without a second transcription, and with the model Newo names for the pack | read the connectors | the agent behaves otherwise than the one the template was tested with |
| Reports by e-mail after a call are off (`project_attributes_setting_session_ended_report_enabled`) | settings | every test call sends a mail to a real person |
| Text messages, e-mail, transfer, knowledge search are off; phone and e-mail are facts that the agent does not see | installed contract | the agent asks for a phone number, or speaks about it |
| Session limit longer than the interview limit | settings | the call is cut |
| The plan source is `test`, test mode is on, no address and no secret of the school is set | settings | a test reaches a real system |
| Each caller of the run gets its own plan | start one call and read which plan it got | all cases run on one plan, and most results are worthless |
| The place of the report: one report after a call, with the candidate's words and the right end reason | one short call | the answers are lost, and nobody hears it in the call |

## Plans for the test calls

`plans.json` gives each caller number its own plan and delay, and a default plan with all questions to everybody else. So the cases can run one after another, or side by side, without changing a setting between them.

- The key is what the platform shows as the caller, digits without `+`. For the call links these are the numbers in `cells.json`.
- **Studio's own test caller** (`start_assessor_run`: `../../nfb-test/references/test-caller.md`) takes a made-up number for each case, `caller_phone`, and the agent sees it as the caller. `run.json` gives each case the number of its plan. No second account is needed. Check the texts first with `check_only`, and play up to five calls at once (the template was tried with three). A case with a long pause is played once more alone before it counts as a defect. Send the cases as `run.json` has them: `transport` and `calls_at_once` belong to the run, not to a case; a real run refuses them inside a case, `check_only` does not say so. The results are deleted after two days and a recording link lasts five minutes: copy the session IDs at once.
- Another automatic caller may come with an identifier of the run instead of a number **(to confirm: read it from the first call)**. Then set `caller_keys` in the school file, for example `["{phone}", "assessor-{case}"]`, and build again.
- It cannot be matched at all: change the test plan before each case, one call at a time, never while a call is running.

## Reports, before a real candidate

They are off for the tests. Switch them on last, with a "yes" of its own that names the receiver: requirement R-36 is approved, and the receiver confirmed one report of a made-up candidate. Then switch on either the e-mail report (`project_attributes_setting_session_ended_report_enabled`) or the connection to the school's system. Both only when the school asks for both: it would get each interview twice.

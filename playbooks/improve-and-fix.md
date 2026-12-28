# Playbook: improve and fix

Goal: turn a problem the owner noticed, or one found in [Review conversations](review-conversations.md), into a
tested change. Most problems are fixed with settings. Code changes are rare and risky.

## 1. Find the cause

| Symptom | Usual cause | Where to fix |
|---|---|---|
| Wrong or invented fact (price, hours, service) | the fact is missing or wrong in the settings | Knowledge settings: products and services, FAQ, terms, knowledge base text |
| "We are closed" when open, or the reverse | working hours or time zone | `project_business_working_hours`, `project_business_time_zone`, then publish `naf` |
| Agent transfers too often or never | transfer criteria or numbers | `project_attributes_setting_transfer_call_criteria`, escalation phones, `project_attributes_setting_transfer_call_enabled` |
| Wrong language or switches language | language settings, or the recognizer listens for the wrong language | read the caller's lines first (next row); then primary, secondary and multilingual agent settings |
| Invents names or dates, mishears all the time | the recognizer writes the caller down in the wrong language | the caller's lines are in a language nobody spoke: [docs/08, section 8](../docs/08-connector-settings.md#8-which-language-the-recognizer-listens-for). A prompt change does not repair this |
| Greeting too long or unclear | greeting setting | `project_representative_agent_voice_greeting_phrase` |
| Talks too much, wrong tone | speaking style | `project_representative_agent_voice_speaking_style` |
| Wrong accent, or the accent drifts | speaking style, voice, temperature | [docs/03, "Accent and voice"](../docs/03-configure-and-customize.md#accent-and-voice) |
| Names prices it should not, or refuses to | price rule | `project_representative_agent_providing_prices_explicit_constraint` |
| Owner got no report | report settings | `project_attributes_setting_session_ended_report_enabled`, criteria, `project_business_manager_email` |
| The report misses what the caller said | the field list of that report type | [`project_attributes_setting_session_ended_report_content`](../reference/attributes/5-reports.md#project_attributes_setting_session_ended_report_content) |
| Booking fails | booking settings or the outside booking system | see [Connect external systems](connect-external-systems.md); read logs with `levels=error` |
| Error in the logs inside a skill | a bug in the agent code or a setting the code reads | read the skill and the setting it uses; prefer fixing the setting |

To confirm a cause, read the logs of the conversation
(`GET /api/v1/analytics/logs` with `user_actor_ids` and a window of 48 hours or less, see
[API reference](../reference/api.md#logs)) and the full description of the setting in the
[attribute reference](../reference/attributes/index.md).

## 2. Change, test, confirm

1. Propose the change to the owner: setting, old value, new value, why. Wait for "yes".
2. Apply it ([API reference](../reference/api.md#change)) and read it back.
3. Publish `naf` only if the setting is compiled at start (hours, time zone, languages, voice).
   First read [Before you publish](#before-you-publish).
4. Reproduce the original problem in a sandbox chat with a new test persona, or ask the owner
   to call. For a voice agent, first [prove the change is live](#prove-a-change-is-live). A fix is
   done only when the same question now gets the right answer, in a conversation that **started
   after the change**.
5. Tell the owner the result, with the old value at hand in case they want it back.

"It is still broken": first ask which call they mean. A call from before the change says nothing
about it.

### Prove a change is live

Reading a setting back shows that it was saved. To see what the voice model received, make one test
call after the change, then search the logs of that call for a few distinctive words of the new text
(`search_logs` of the Newo MCP, or the API):

```
GET /api/v1/analytics/logs?from_datetime=<call start, UTC>&to_datetime=<call end, UTC>&user_actor_ids=<actor of the test call>&message=<words, URL-encoded>&per=20
```

- A hit in a line with `commandIdn=update_session` and `instructions=...`: the model got the new text.
- No hit: check that you searched the right call, and search the same minutes without the actor
  filter (some lines carry no actor). Then check whether native voice tools are on
  ([docs/08, section 9](../docs/08-connector-settings.md#9-the-prompt-on-the-connector-is-not-proof)).
- These lines hold the whole prompt and can hold what the caller said. Use your own test call, keep
  the window to that call, and do not paste the lines anywhere (AGENTS.md rule 5). Parameters and
  paging: [API reference, "Logs"](../reference/api.md#logs).

### Before you publish

On Flow Designer V2, publishing your own copy of `naf` takes the account off Newo's updates, and it
replaces the project's attributes ([Publish](../reference/api.md#publish)). Read
`GET /api/v3/designer/projects` first. `is_auto_update_enabled: true` on `naf` means that the account
follows Newo's releases: tell the owner what they would lose, and wait for a clear "yes".

## 3. Changing skill code (last resort)

Change code only when no setting can fix the problem and the owner agrees after hearing the
risks:

- **Updates overwrite code changes.** The `naf` project is shared by all Newo customers and is
  updated from a registry. When the account follows Newo's updates (`is_auto_update_enabled: true` on
  the `naf` project, in `/api/v3/designer/projects` or, on the old designer,
  `/api/v1/designer/projects`), the next update
  replaces changed skills. In V2, publishing your own copy moves the account off Newo's updates
  until someone moves it back. Tell the owner, and suggest asking Newo support to make the fix
  for everyone.
- **A broken skill can break every call.** Change the smallest possible piece of code.

If the owner still wants it:

1. Find the skill. V2: download the running version and follow `project.yaml` to the skill's
   file ([API reference](../reference/api.md#agents-flows-and-skills)). Old designer: list agents, then the
   flow's skills ([API reference, old designer (V1 archive)](../reference/api-v1.md#agents-flows-and-skills)). Use logs (`skill_idn`,
   `flow_idn` of the failing step) to locate it.
2. Save the complete current code before changing anything (V2: keep the downloaded ZIP).
3. Learn the language: `runner_type` `nsl` or `guidance` (Jinja-like templates). Callable
   functions and their arguments: `GET /api/v1/script/actions`. Copy patterns from other
   skills in the same flow.
4. Show the owner the change as a before and after of the changed lines. Wait for "yes".
5. V2: create an editable copy of the running version, write the changed file, save the project
   attributes, publish the version and compare the attributes ([API reference](../reference/api.md#publish)). If
   the publish fails or calls break, activate the previous version again. Old designer:
   `PUT /api/v1/designer/flows/skills/{skill_id}` with the full skill object, then publish the
   flow; on errors put the old code back and publish again.
6. Wait two minutes and test.

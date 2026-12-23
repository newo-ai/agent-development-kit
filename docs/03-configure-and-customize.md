# Configure and customize an agent

## The ladder: always try the lowest step first

| Step | What | Who can do it | Survives Newo updates |
|---|---|---|---|
| 1 | **Settings (attributes)**: business info, hours, prices, greeting, transfers, FAQ, policies, reports, languages, voice | anyone, through the API, the plugin or the portal | yes |
| 2 | **Knowledge**: knowledge-base articles or Knowledge Studio | anyone | yes |
| 3 | **Conversation tools** (`project_attributes_settings_platform_tools`): look something up or act in another system during a conversation, with no code | technical users | yes |
| 4 | **Scenarios** in the Workflow Builder | technical users, in the portal | yes for cards you edited yourself |
| 5 | **A separate project** with its own agents and skills, installed next to `naf` | developers | yes, `naf` stays untouched |
| 6 | **Changing NAF code** | developers, as a last resort | **no**: see [04-naf-change-policy.md](04-naf-change-policy.md) |

Most requests stop at step 1 or 2.

## First session with a new agent

Follow the playbook
[Finish the configuration](../playbooks/finish-configuration.md):
1. Read all attributes once and save them to a local file.
2. With the owner, verify the essentials **first**:
   - products and services, and what is not offered;
   - opening hours for every day, with breaks and holidays, and the time zone;
   - prices, and whether the agent may say them on the phone.
3. Then go through the greeting, transfers to a person, FAQ, policies, reports (email/SMS after
   each conversation) and languages.
4. Read the [industry page](../industries/README.md) for what matters in that industry.

## Changing an attribute

- **Send the whole attribute**, not only `{"value": ...}`. For a customer attribute a partial
  body resets the other fields to defaults; for a project attribute the update is partial
  (fields you leave out keep their stored values). Recipe:
  [API reference, Attributes](../reference/api.md#attributes).
- **Values are strings.** Booleans are `"True"` / `"False"`. JSON attributes hold JSON serialized
  as a string: validate it before sending.
- `enum` attributes accept only `possible_values`.
- Read the value back after the change.

## When a change takes effect

- **Read at the start of each new conversation:** most text settings (greeting, business story,
  FAQ, products, transfer criteria). Test with a **new** conversation.
- **Compiled settings** include working hours, time zone, languages, voice settings and
  scenarios. After a direct edit, follow the publish step for the setting.
  See [Finish the configuration](../playbooks/finish-configuration.md#3-apply-the-changes).
- **Flow Designer V2:** a publish activates the whole version and replaces the project's own
  attributes with the values stored in it. Save them first
  (`GET /api/v1/designer/projects/{id}/export_attributes`), compare after, and restore with
  `import_attributes` if needed. See
  [API reference, Publish](../reference/api.md#publish).
- The first call within about two minutes after a publish may still run the previous version.

## Accent and voice

On voice calls the accent comes from three things: the speaking style, the voice and the voice
model's temperature. This section rests on one case on Gemini voice-to-voice, not yet verified on
live calls ([learning](../learnings/2026-12-04-accent-drifts-on-gemini-live.md)).

1. **Speaking style.** Put the accent in the **first line** of
   [`project_representative_agent_voice_speaking_style`](../reference/attributes/2-agent.md#project_representative_agent_voice_speaking_style).
   - Keep the whole style under about 700 characters: pace, tone, manner and accent only
     ([health check](07-health-check.md#1-one-field-one-kind-of-content)).
   - No tool, acknowledgement or lookup rules in it. In the case, about half of a
     2,800-character style was such rules, and the accent did not hold.
   - Ask for a standard accent, for example Received Pronunciation for British English or
     General American. Never a regional accent (for example Scottish), and never a second
     accent in the same text.
2. **Voice.** Pick a voice that suits the accent in
   [`project_attributes_setting_voice_integration_service_voice_to_voice_provider_genai_voice`](../reference/attributes/2-agent.md#project_attributes_setting_voice_integration_service_voice_to_voice_provider_genai_voice).
   NAF copies it to `genai_v2v_voice` on the voice connectors
   ([docs/08, section 5](08-connector-settings.md#5-settings-that-naf-writes-back)); don't set it
   on the connector.
3. **Temperature.** Set `genai_v2v_temperature` to about `0.6` on both voice connectors
   (`newo_voice_connector` and `newo_voice_connector_web`). It is a connector setting: write it
   with the full list of settings
   ([docs/08, "Change one setting"](08-connector-settings.md#change-one-setting-without-resetting-the-others)).
   Read its allowed values first (docs/08, section 1). The case lowered it from `0.9`. NAF doesn't
   write it back: it stays after a setup.
4. **Native voice tools on: run a full NAF setup, then check the connector's prompt.** With them on
   ([how to tell](08-connector-settings.md#9-the-prompt-on-the-connector-is-not-proof)), changing the
   speaking style alone does nothing: a full NAF setup prepares the prompt and writes
   `genai_v2v_initial_system_instruction`. With them **off**, the new style is used from the next
   conversation: skip this step and
   [prove it in the logs](../playbooks/improve-and-fix.md#prove-a-change-is-live).
   - **What starts one:** publishing a `naf` version (this also publishes its pending drafts),
     linking the `naf` project to Newo's registry again, or the `project_publish_finish` event for
     `naf`. Whether a public API or CLI way reruns the setup without an activation is
     **(to confirm)**.
   - **Publishing is the usual way.** It is a live change: first say what is in the drafts, save the
     project attributes (an activation replaces them, [Publish](../reference/api.md#publish)), and
     wait for a "yes".
   - **Warning: don't use `newo update-project naf --force-update` for this.** It links `naf` to the
     registry again; without a pinned version it pulls the **latest NAF release**, so it can upgrade
     the agent. It also refuses a local copy of `naf`.
   - **The setup is skipped** when `agent_creator_setting_should_be_initialized` is `False`; after
     an automatic update, also when `project_attributes_setting_init_on_auto_update_enabled` is
     `False`.
   - **Then read** `genai_v2v_initial_system_instruction` on both voice connectors, not only the
     attribute. Your own speaking style is kept: NAF writes its default only at the first setup.
5. **Test with a call that includes a tool call** (a lookup or a booking). In the case the accent
   seemed to drift most after tool results **(to confirm)**. Listen from the greeting to the goodbye
   ([testing/voice-tests.md](testing/voice-tests.md)).

Every step that writes is a live change: ask first and say what will change (AGENTS.md rules 1
and 13). Keep the old values (rule 3).

## Multi-location businesses and partners with many accounts

- One account per location is the usual setup. Keep a table of accounts (`idn`, location, phone
  number, special settings) in the partner's own repository, without secrets.
- Make a change on one test account, test it, then repeat it account by account. Read each
  account's live value first: accounts drift.

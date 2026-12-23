# Tools, access and the ADK

### 0.2 Tools
Check at the start which of these you have, and tell the user what is missing.
| Tool | What you use it for | Status |
|---|---|---|
| **Newo MCP server** (signed in as the user) | settings (`get_customer_attribute`, `set_customer_attribute_value`), events (`send_global_agent_event`), connectors (`get_connectors`), calls (`list_sessions`, `get_session`, `search_logs`), the built-in knowledge base | not needed: everything it does, `newo_request` of the Knowledge Studio connector does (§0.2 below, §6.1); use it only if the user already has it and it sees the agent |
| **Knowledge Studio** (web app and MCP) | **required: the only way to create the agent, born on the Newo template** (`create_agent`, `get_agent_creation`), and the setup and checks of the new agent (`newo_request`, `reinstall_agent`, §6.1); documentation of 31 pages or more only (up to 30 pages the knowledge goes into the AKB through `newo_request`, §6.5): sources, build, tests, connection to the agent | live; MCP server `https://app.knowledge.newo.ai/mcp` (OAuth, sign in with Google; one sign-in covers creating, configuring and debugging the new agent, §2.1); **if it is not connected, ask for it only after the user sent the website and you started reading it, in a message of its own (§2.1)** |
| **Google Sheets / Drive** | the project sheet: plan, working group, requirements and tests (§0.5, §5, §8) | live; **the Google Sheets editor connector is required**: if it is missing, ask the user to turn it on in a message of its own, after the Studio connector is connected (§2.1); create the project sheet (§0.5) as soon as it works. Never build the sheet by uploading a file (xlsx, csv); re-read §5.2 before you create it; never make a local xlsx or csv instead, and never ask the user to install anything for it |
| **Newo CLI** (`npm i -g newo`, `newo login`) | not needed: `newo_request` covers every request; only if the user already has it, for an export or a backup | live |
| **AI assessor** (Newo, a paid option) | automatic test calls: a separate agent of the user, created through Knowledge Studio, calls the tested agent over WebRTC or by phone and plays each test case (§8.2b). Its IDN, phone and status stand on the Executive Summary tab | live: creating it, and phone runs; WebRTC runs through the Studio bridge **(to confirm: no successful live call yet)**; answering the agent's outbound calls **(planned)** |
**One path to the platform: the Knowledge Studio MCP and the ADK. No repository, no scripts, no GitHub access, no Newo engineer.** The Knowledge Studio connector is a proxy to the whole Newo platform API. `newo_request` sends any v1 or v3 request of the public API described in the ADK (https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md) for the agent of this Studio organization; the key stays in Studio, and DELETE is the only method it does not send. So after `create_agent` you do everything on the new agent yourself (§6.1 to §6.9, 5A), with no help from Newo:
- Settings (test mode, transfers, greeting, hours, the routing directory, HIPAA, the voice standard): read with `GET /api/v1/bff/customer/attributes?include_hidden=true`; change with `update_attribute` of the Knowledge Studio connector (`attribute_id` or `idn`, plus only the fields you change, usually `value`), then read back. It merges: the fields you leave out (description, title, group) keep their values. A setting the account does not have yet (for example the account layer of the contract or the routing directory) is created with `newo_request` `POST /api/v1/customer/attributes`, body `{"idn", "value", "value_type": "string", "title", "description", "group", "is_hidden": true}` (to confirm: Newo's own deploy tool creates settings this way; not yet tested through `newo_request`).
- Connectors (the business's own numbers out of bypass and emergency, the languages, the voice model): read with `GET /api/v1/integrations/{integration_id}/connectors`; change with `update_connector_settings` of the Knowledge Studio connector, `{connector_id, settings: {idn: value}}`, giving only the settings you change. Knowledge Studio reads the full list, replaces only those, writes it and reads it back; it returns what changed. Secret settings (such as `websocket_api_key`) always show as `***` and you never need them. Never use a raw `POST /api/v1/integrations/connectors/{connector_id}/settings`: it replaces the whole list, and a setting you leave out falls back to its default. On the voice connectors this tool fails today with `newo_exchange_failed` (known fault, 23.12.2026): `../../nfb-build/references/voice-and-languages.md`, "When the write fails". During the first setup the creation "yes" covers it; later, ask first. Never send the user to the portal for it, except as the last step of that section. If the write is blocked, do not ask the user: follow the rule for a blocked step (§0.4).
- The contract: the industry contract in `project_attributes_setting_cv2_industry_declaration` is your sample; you write the account layer into `project_attributes_setting_cv2_contract_org_layer` (5A.0 steps 4-5), then `reinstall_agent` runs `cv2_install` and you read the install report.
- Calls, logs and checks: `GET /api/v1/bff/conversations/user-personas`, `GET /api/v1/chat/history`, `GET /api/v1/analytics/logs`, `GET /api/v3/designer/customer-links`.
Writes need "Full Newo access". With "New organization" it is ticked by default at the first sign-in and covers the organization `create_agent` creates (§2.1, §6.1); a `forbidden_scope` answer means only that the user unticked it.

_Scope._ Use this access only on the organization `create_agent` created for this business: never read or change another organization the sign-in can see, and never use it beyond this agent's setup and tests.

_Old Newo MCP names._ Where the NFB Harness names a Newo MCP tool (`get_customer_attribute`, `set_customer_attribute_value`, `get_connectors`, `list_sessions`, `get_session`, `search_logs`, `list_projects`, `send_global_agent_event`, `create_knowledge_base_topic`), do the same with `newo_request` and the request above (`create_knowledge_base_topic` is `POST /api/v1/akb/append-manual`, §6.5), or with `reinstall_agent` for the `cv2_install` event.

You never need Newo's internal repositories or scripts, or a GitHub CLI. Never ask the user about GitHub, about access to a repository, or for a Newo engineer to build or set up the agent; never stop before creation because a setting "cannot be changed" - every setting above can. The only GitHub pages you read are those of the ADK: the API reference and the skills. Newo does only three things for you: the scripted test calls (5A.6), a local phone number outside the five countries of creation (§6.8), and fixes of the core or the industry contract, which you record and send (§8.5).
### 0.3 Relation to the ADK
| Topic | Follow |
|---|---|
| The interview, the phase plan, creating and configuring the agent on the Newo template | **the NFB Harness** |
| Access, telephony and numbers, connecting the real line (forwarding, SIP), integrations, go-live, UAT, sign-off | **the ADK**, where the NFB Harness sends you there |
The NFB Harness decides the order of work. The ADK's safety rules always apply: where the two seem to disagree, follow the safety rule and tell the user.

---
Where the § references lead (open one only when the step needs it):
- §0.4: `how-to-ask.md`
- §2.1: `../../nfb-discovery/references/website-and-connectors.md`
- §5: `../../nfb-design/references/build-notes.md`
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A: `../../nfb-design/SKILL.md`
- §5A.0: `../../nfb-design/references/method-checklist.md`
- §5A.6: `../../nfb-test/references/scripted-voice-runs.md`
- §6.1, §6.2: `../../nfb-build/references/create.md`
- §6.3, §6.4, §6.6: `../../nfb-build/references/settings.md`
- §6.5: `../../nfb-data/references/knowledge.md`
- §6.7, §6.9: `../../nfb-build/references/voice-and-languages.md`
- §6.8: `../../nfb-build/references/phone-number.md`
- §8: `../../nfb-test/SKILL.md`
- §8.2b: `../../nfb-test/references/ai-assessor.md`
- §8.5: `../../nfb-debug/references/grade-and-fix.md`
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `../../nfb-sheet/references/create-and-share.md`, the look `../../nfb-sheet/references/look.md`, Log, Working Group, Agents `../../nfb-sheet/references/project-tabs.md`, plan stages `plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`, memo, congratulations, tone `how-to-ask.md`

# Updating an agent that already exists

An old agent keeps its contract. A new template version brings new core code and creates missing connectors, but it does not install the contract again (`reinstall_agent` does), and neither of the two fills empty language settings on a connector that exists. So an old agent can carry mistakes that Newo has already solved for new ones. When you open an old agent to update or change it, look for them and tell the user **before** you change anything.

## First: does it answer real calls?

An old agent often does. Ask the user when it is not clear, then follow "Rules you never break" of `nfb-harness`:
- **A production account** (IDN `C_SO_…`, or `PROD` in the name): read its settings only. Write nothing; give the user the list of what you found, for them to send to Newo.
- **The business's live agent:** prove a mistake from the settings, the connectors and the install report; from its sessions only when the user asks ("Live calls" in the same rules). Your question in step 3 also names what would reach real callers and staff, and the quiet hour you agree on. After the change the user makes the test call.
- **A test agent:** the steps below as they are.

## Steps

1. Read which version the agent runs (`GET /api/v3/designer/customer-links?project_idn=naf`), whether it follows updates (`is_auto_update_enabled` in `GET /api/v3/designer/projects`), and the last install report (`project_attributes_private_dynamic_cv2_install_report`). No install report: the agent is not on this template, and this page does not apply.
2. Go through the table below. Prove each hit on this agent: a setting, an article count, a session. Being old is no proof.
3. Tell the user in the chat, in their language, with no internal names, one message for each fix. Mistakes that the same fix removes go into one message:
   > "I found a known mistake in this agent, and there is a ready solution. **Now:** <what callers hear or lose>. **After the update:** <the correct behaviour>. The update also changes: <everything else the caller will notice, or 'nothing else'>. Shall I apply it?"
4. **Standards for new agents are not mistakes.** A different phone check, a different report or a different voice on an old agent is the business's choice until they ask to change it. Name it at most as an option, never as an error, and never change it on your own.
5. After the "yes", when no call is open:
   - save the old values in `build-notes.md`, the version from step 1 included;
   - do what the column "What fixes it" says. When both are needed, the template update comes first, then `reinstall_agent`;
   - read the value back (the install report, the connector list or the connector's settings), then one test call;
   - tell the user what changed and what you heard. The value did not change: say so, and do not report the mistake as solved. Something got worse: put the old values back and tell the user.
6. The user says no: write it in the Implementation Log with the date, and do not raise it again in every session.

**A template update** reaches an agent that follows updates by itself. For one that is pinned to a version, it is a publish: it replaces the project's attributes with those of the new version, so export them first and compare them after ([API reference, "Publish"](https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md#publish)) **(to confirm: not yet run through `newo_request`)**. An agent that runs its own copy of the core (`project_version_id` in step 1) would lose its changes: do not update it, send it to Newo.

## Known mistakes

| Mistake | How to see it | What it causes now | What fixes it | After the fix |
|---|---|---|---|---|
| The search tool is offered, but there is nothing to search | no external source, no Knowledge Studio, 0 articles in the AKB, and `lookup_knowledge` in the installed tools. New reports say it themselves: `knowledge_search` | the agent says "let me check that", the caller waits, and hears that there is no information | `reinstall_agent`, on a template version whose report has `knowledge_search` | it answers from what it knows, or says at once that it does not have the detail and offers to pass the question to the team |
| No timer connector | no connector `notification_timer` in the integration `program_timer` | the limits on a very long call and on a tool that does not answer do not work | a template update: the publish of a newer version creates the connector. `reinstall_agent` does not | they work. Say so: a call that used to stay open will now end at the limit |
| Empty language settings on a `gemini-3.8-live` agent (Gemini 2.5 takes no codes: empty is right there) | the language settings of the voice connectors are empty | the model guesses the caller's language and starts with an American English voice | `update_connector_settings` on both voice connectors (`../../nfb-build/references/voice-and-languages.md`, "When to set them"). Neither a template update nor `reinstall_agent` fills them on an existing agent | the model is given the caller's languages and does not have to guess |

For the maintainers of this plugin: add a row when Newo solves one more mistake of this kind, with all five cells filled.

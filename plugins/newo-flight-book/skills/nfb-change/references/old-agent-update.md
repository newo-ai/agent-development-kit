# Updating an agent that already exists

An old agent keeps its contract. A new template version brings new core code and creates missing connectors, but the contract is installed only by `reinstall_agent`, and neither of the two fills empty language settings on a connector that exists. So an old agent can carry mistakes that Newo has already solved for new ones. When you open an old agent to update or change it, look for them and tell the user **before** you change anything.

## Steps

1. Read the last install report (`project_attributes_private_dynamic_cv2_install_report`) and the version the agent runs.
2. Go through the table below. Prove each hit on this agent: a setting, an article count, a session. Do not report a mistake only because the agent is old.
3. Tell the user, in the chat, one message per mistake, in their language, with no internal names:
   > "I found a textbook mistake in this agent, and there is a ready solution. **Now:** <what callers hear or lose>. **After the update:** <the correct behaviour>. The update also changes: <everything else the caller will notice, or 'nothing else'>. Shall I apply it?"
4. **Standards for new agents are not mistakes.** A different phone check, a different report or a different voice on an old agent is the business's choice until they ask to change it. Name it at most as an option, never as an error, and never change it on your own.
5. After the "yes", when no call is open: save the old values, do what the column "What fixes it" says, read that value back (the install report, the connector list or the connector's settings), one call, then tell the user what you heard. The value did not change: say so, and do not report the mistake as solved.
6. The user says no: write it in the Implementation Log with the date, and do not raise it again in every session.

## Textbook mistakes

| Mistake | How to see it | What it causes now | What fixes it | After the fix |
|---|---|---|---|---|
| The search tool is offered, but there is nothing to search | no external source, no Knowledge Studio, 0 articles in the AKB, and `lookup_knowledge` in the installed tools. New reports say it themselves: `knowledge_search` | the agent says "let me check that", the caller waits, and hears that there is no information | `reinstall_agent`, on a template version whose report has `knowledge_search` | it answers from what it knows, or says at once that it does not have the detail and offers to pass the question to the team |
| No timer connector | no connector `notification_timer` | the limits on a silent or very long call do not work | a template update: the publish of a newer version creates the connector. `reinstall_agent` does not. An agent detached from registry updates does not get it: send it to Newo | they work. Say so: a call that used to stay open will now end at the limit |
| Empty language settings on a `gemini-3.8-live` agent (Gemini 2.5 takes no codes: empty is right there) | the language settings of the voice connectors are empty | the model guesses the caller's language and starts with an American English voice | `update_connector_settings` on both voice connectors (`../../nfb-build/references/voice-and-languages.md`, "When to set them"). Neither a template update nor `reinstall_agent` fills them on an existing agent | the model is given the caller's languages and does not have to guess |

Add a row when Newo solves one more mistake of this kind, with all five cells filled.

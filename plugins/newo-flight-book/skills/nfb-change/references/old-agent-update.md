# Updating an agent that already exists

An old agent keeps its contract. A new template version brings new core code, but the contract is installed only by `reinstall_agent`. So an old agent can carry mistakes that Newo has already solved for new ones. When you open an old agent to update or change it, look for them and tell the user **before** you change anything.

## Steps

1. Read the last install report (`project_attributes_private_dynamic_cv2_install_report`) and the version the agent runs.
2. Go through the table below. Prove each hit on this agent: a setting, an article count, a session. Do not report a mistake only because the agent is old.
3. Tell the user, in the chat, one message per mistake, in their language, with no internal names:
   > "I found a textbook mistake in this agent, and there is a ready solution. **Now:** <what callers hear or lose>. **After the update:** <the correct behaviour>. The update also changes: <everything else the caller will notice, or 'nothing else'>. Shall I apply it?"
4. **Standards for new agents are not mistakes.** A different phone check, a different report or a different voice on an old agent is the business's choice until they ask to change it. Name it at most as an option, never as an error, and never change it on your own.
5. After the "yes", when no call is open: save the old values, `reinstall_agent`, read the new report, one call, then tell the user what you heard.
6. The user says no: write it in the Implementation Log with the date, and do not raise it again in every session.

## Textbook mistakes

| Mistake | How to see it | What it causes now | After the update |
|---|---|---|---|
| The search tool is offered, but there is nothing to search | no external source, no Knowledge Studio, 0 articles in the AKB, and `lookup_knowledge` in the installed tools. New reports say it themselves: `knowledge_search` | the agent says "let me check that", the caller waits, and hears that there is no information | it answers from what it knows, or says at once that it does not have the detail and offers to pass the question to the team |
| No timer connector | no connector `notification_timer` | the limits on a silent or very long call do not work | they work. Say so: a call that used to stay open will now end at the limit |
| A Gemini 3 agent with empty language lists on its connectors | the language settings of the voice connector are empty | the first words are misheard, digits get lost | the caller's language is recognised from the first word |

Add a row when Newo solves one more mistake of this kind, with all four cells filled.

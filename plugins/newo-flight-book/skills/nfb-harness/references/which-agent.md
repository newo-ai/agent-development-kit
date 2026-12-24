# Which agent? A new one, or one that is already there

**Nothing is written to an existing agent before the user has chosen exactly that agent.** One sign-in to Knowledge Studio reaches every agent it created, also those of other sessions, and the default organization is simply the newest one. That an agent is in reach, has the same business name or is the default says nothing about what the user wants now.

In a real project a user asked for a new agent for an event. The session saw the agent the user had made in another session, and asked "create a new one, or reuse that one?". The user answered with a sentence about the scenario ("use the sales scenario that we already have"), then "I approve everything, just finish it". The session took this as leave to rewrite the older agent. The user stopped it; only a rejected write saved that agent.

## When to ask
At the start, before any design or write, when **both** are true:
- the user asks to create, build, set up or make an agent, a demo, a receptionist; and
- there is already an agent it could be confused with: `whoami` lists an organization with an agent of the same business, partner or project; or the Agents tab, a `session-log.md` or the chat names one.

Other agents in the list belong to other businesses: do not ask and do not mention them. Create a new one.

## The question
One message, two buttons, nothing else in it. Name the agent so that the user recognises it: its name, its phone number, what it does. The ID goes behind the name.

> "You already have an agent for <business>: **<name>**, <phone>, <what it does>. What shall I do?"
> - **Create a new agent** (recommended when the user said "create", "new", "another", "demo" or gave another name or purpose). <name> stays as it is.
> - **Continue with <name>**. I will change this agent.

The user already said it in plain words ("a brand new one, do not touch the other", "change the greeting of <name>"): do not ask. Say in one line which agent you work on.

## What counts as an answer
- **Only a clear choice of the agent**: the button, or words that name the agent or say "new".
- **An answer about something else is not a choice.** "Use the scenario we already have", "the same as last time", "like the other one" speak about the content: take the content over, into a **new** agent. The old one is only read.
- **A general approval is not a choice.** "I approve everything", "just finish it", "do what you think is best" cover the assumptions about the work you showed. They never cover writing to an agent that this session did not create.
- **No answer, or two readings:** ask once more, with the buttons, and not a third time. Still no choice, or the user is away: take the reading that changes nothing that exists, a new agent. A new account needs its own "yes" (`../../nfb-build/references/create.md`), so without it prepare the texts, write nothing on the platform, and say what you wait for.

## Before the first write of the session
1. Compare the IDN and the `organization_id` of the call with the agent the user chose. Pass `organization_id` in **every** Knowledge Studio call: without it the call goes to the newest organization, which may be the user's test caller or another agent.
2. Write the choice into `build-notes.md` (or `session-log.md`): `Target agent: <name>, <IDN>, created in this session | chosen by the user: "<their words>"`.
3. An existing agent: tell the user in one line which agent you are about to change, keep the old values, and check that it does not take real calls (`../SKILL.md`, "The business's live agent is production too").

After a compaction, or when the user comes back later, read the line `Target agent` again before you write.

## You notice that you are on the wrong agent
Stop writing at once. Read back everything you sent. Tell the user first, in plain words: which agent, what changed or that nothing changed, and what you will put back. Put the old values back only after their "yes".

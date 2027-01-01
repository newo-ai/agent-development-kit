# Which agent? A new one, or one that is already there

**Nothing is written to an existing agent before the user has chosen exactly that agent.** One sign-in to Knowledge Studio reaches every agent of the user, also those of other sessions and those that take real calls. That an agent is in reach or has the same business name says nothing about what the user wants now.

You ask "create a new one, or reuse that one?", and the user answers with a sentence about the scenario ("use the sales scenario that we already have") and "I approve everything, just finish it". Neither is a choice of the agent: ask again, with buttons.

## When to ask
**"Create", "build", "make" an agent is an order for a new one.** Nothing is asked: the greeting with the three ways says that the agents that are there stay as they are (`../../nfb-discovery/references/first-question.md`), and the choice there is the "yes" to a new account. An agent of the same business is only read.

Ask, before any design or write, when it is **not** clear from the words:
- the user names an existing agent and asks for something new in one sentence ("make Mia book tables"); or
- "the agent", "our agent", and `whoami`, the Agents tab, a `session-log.md` or the chat know more than one of this business; or
- a general order ("finish it", "go on") in a session that has created no agent.

Other agents in the list belong to other businesses: do not ask and do not mention them.

## The question
One message, two buttons, nothing else in it. Name the agent so that the user recognises it: its name, its phone number, what it does. The ID goes behind the name.

> "You already have an agent for <business>: **<name>**, <phone>, <what it does>. What shall I do?"
> - **Create a new agent** (recommended when they gave another name or purpose). <name> stays as it is.
> - **Continue with <name>**. I will change this agent.

The user already said it in plain words ("a brand new one, do not touch the other", "change the greeting of <name>"): do not ask. Say in one line which agent you work on.

## What counts as an answer
- **Only a clear choice of the agent**: the button, or words that name the agent or say "new".
- **An answer about something else is not a choice.** "Use the scenario we already have", "the same as last time", "like the other one" speak about the content: take the content over, into a **new** agent. The old one is only read.
- **A general approval is not a choice.** "I approve everything", "just finish it", "do what you think is best" cover the assumptions about the work you showed. They never cover writing to an agent that this session did not create.
- **No answer, or two readings:** ask once more, with the buttons, and not a third time. Still no choice, or the user is away: take the reading that changes nothing that exists, a new agent. A new account needs its own "yes" (`../../nfb-build/references/create.md`), so without it prepare the texts, write nothing on the platform, and say what you wait for.

**One exception, the test copy.** The user works on an agent and it has a test copy: a fix is tried on the copy without a question, when every condition in `../../nfb-change/references/test-copy.md` is met. The live agent itself still needs the choice and the "yes".

## Before the first write of the session
1. Compare the IDN and the `organization_id` of the call with the agent the user chose. Pass `organization_id` in **every** Knowledge Studio call: Studio does not choose for you, and a wrong ID means another agent.
   **Every confirmation names the organization and its customer IDN**, for example: "I will change the greeting of Mia (<organization>, C_NE_…). OK?"
2. Write the choice into `build-notes.md` (or `session-log.md`): `Target agent: <name>, <IDN>, created in this session | chosen by the user: "<their words>"`.
3. An existing agent: **offer the health check first, with the Flight Book brought up to date** (`../../nfb-health-check/SKILL.md`, "The offer"), also when the user names one small fix. Then tell the user in one line which agent you are about to change, keep the old values, and check that it does not take real calls (`../SKILL.md`, "The business's live agent is production too").

After a compaction, or when the user comes back later, read the line `Target agent` again before you write.

## You notice that you are on the wrong agent
Stop writing at once. Read back everything you sent. Tell the user first, in plain words: which agent, what changed or that nothing changed, and what you will put back. Put the old values back only after their "yes".

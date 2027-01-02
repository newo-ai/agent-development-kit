---
name: adjust-scenarios
description: Change how the agent runs a conversation (intent types, scenarios, procedures in the Workflow Builder) for the acceptance criteria that settings, knowledge and tools did not cover, one small tested change at a time. Use from build-agent when a criterion needs a scenario change, or when a partner asks "the agent should ask X before booking", "add a reschedule flow", "triage urgent calls first".
---

# Change scenarios

Stage: [02-build](../../delivery/02-build/README.md), step 7; also for fixes after launch. A
scenario change alters every conversation the agent has, and Newo updates no longer reach a card
you edited. It is the last step of the ladder before a separate project, so it is used only for
what nothing lower could do.

**The agent has a Flight Book** (its setting `project_attributes_agent_flight_book_url` holds a link): don't work from this
skill. Load [nfb-harness](../../plugins/newo-flight-book/skills/nfb-harness/SKILL.md), read the sheet's Implementation Log
to the end, and make the change with `nfb-change`: others work on the same agent and must see it.

On request, make a readable copy of each card change (card, old text, new text, where to click)
([AGENTS.md, section 7](../../AGENTS.md#7-outputs)): an artifact in the Claude desktop app or
claude.ai, or one HTML file in `work/<agent-name>/` in other tools.

**Through the CLI:** `newo workflow` (Newo CLI 5.7.0+) changes a card the way the Workflow Builder
does ([docs/05](../../docs/05-scenarios.md#edit-a-scenario-through-the-cli)).
**By hand in the Workflow Builder** ([SOP: edit a scenario](../../docs/sop/edit-a-scenario.md))
stays the fallback: no CLI 5.7.0+, a CLI sign-in that can't finish (in Cowork, first try the
pasted address in [setup check 2](../../docs/setup-check.md#2-signed-in)), or the person prefers
it. There you write the exact text, the partner makes the change, and you check it. Never write
the canvas or its compiled attributes (`…_ami_*`, `…_itm_*`) directly: that doesn't reach the
agent.

Dental practice: ready-to-adapt intent and scenario text in
[industries/dental.md](../../industries/dental.md).

Talk about what the caller will experience: "Before booking, the agent will ask whether it is an
emergency", not "I'll add an intent type". Name a card only when the partner asks or has to find
it in the portal.

## Before you start

1. **Only what is left.** Take the criteria that the plan in `build-notes.md` marks for a scenario
   change. For each, say in one line why a setting, knowledge or a tool cannot do it
   ([level A or B](../../docs/07-health-check.md#0-two-levels-of-customization)). A mixed request
   gets its settings first (where to transfer, what to send), and the card only if the trigger
   also has to change. If nothing is left, stop: no scenario change is needed. After launch, with
   no build notes, the partner's request is the criterion.
2. **The same account everywhere.** Check the account you read (the customer and IDN from the
   MCP's `get_customers`; on the CLI path `newo profile` in the agent's folder) as in
   [setup check, check 3](../../docs/setup-check.md#3-the-right-account), and say its name back. On
   the Workflow Builder path the partner edits and saves in a separate portal session: before
   each edit, ask them to confirm the portal shows that same account.
3. **Read the cards:** `newo workflow list`, then `newo workflow show <idn>` for each card you
   may change; or `newo pull-attributes`, then
   `project_attributes_private_dynamic_workflow_builder_canvas` and `project_attributes_scenario`.
   Quote or check a card from the canvas or `newo workflow show`, never from the compiled prompt
   (`…_ami_template`, `…_ami_compiled`). `list` marks each card library, `copy of <idn>`, or
   own.
4. **Real callers and test data.** The change reaches every conversation: on the CLI path at once,
   in the Workflow Builder about a minute after the card is saved. On an account that already
   takes real calls or chats, agree the time with the partner (rules 8 and 10 in
   [AGENTS.md](../../AGENTS.md)). For a criterion that books or sends something, follow the test-data rule in
   [build-agent](../build-agent/SKILL.md#3-build-one-change-at-a-time).

## 1. Prove it, then write the smallest change

For one criterion at a time:

1. **Proof first.** Check the criterion where it happens: a new sandbox conversation for chat
   behavior ([text tests](../../docs/testing/text-tests.md)); a test call by the partner for
   phone behavior such as transfers or interruptions, which the sandbox cannot show
   ([voice tests](../../docs/testing/voice-tests.md)); and the other system for a booking or a
   message. If the agent already does it, no change. If not, keep the `session_id` and find in
   its logs where the conversation went wrong (`search_logs` with `session_id` or `external_event_id`). Use the same
   check after the change.
2. **Smallest change.** Change the card that already handles this, before you add a new one.
   Never build a second structure next to the existing one, and never put behavior into a field
   meant for facts. One card per change.
3. **Short text.** A few plain sentences: when, and what the agent does. Long instructions make
   the agent unstable. A partner's wording is a symptom, not the text to paste.
4. **Show the partner:** what callers will notice, which card changes, and its old and new text.
   For a library card, also that it will no longer receive Newo library updates. On the CLI path
   say that it changes the live agent at once: "This changes your live agent now: <card>, old
   text → new text. Yes?" Wait for "yes"; on the CLI path, then run the command with `--yes`.

## 2. Make the change

**Through the CLI:** follow
[docs/05, steps 1 to 6](../../docs/05-scenarios.md#edit-a-scenario-through-the-cli): `edit` for
your own card or a copy, `clone` with the new text for a library card. The command waits until
the agent's instructions are rebuilt; no publish is needed. Exit code 1 has two kinds (step 5
there): a timeout, which you check and never rerun, and a `USAGE_ERROR`, which you fix and run
again.

**In the Workflow Builder** (the fallback): tell the partner where to go in the Workflow Builder
and give the new text ready to paste. The partner saves the card. The save rebuilds what the agent
runs on its own (a scenario in seconds, an intent in about 30 seconds); no publish is needed.
Wait about a minute, then test in a new conversation.

If no card can reach the goal, stop and tell the partner. Framework (NAF) code is only for the
exceptional case in [docs/04](../../docs/04-naf-change-policy.md).

## 3. Check it

1. **Read it back:** `newo workflow show <idn>` (or the canvas) shows the new text, and the card
   is your own or a copy.
2. **Test it** with the same check as in the proof, in a new conversation. Judge by what happened.
   For an intent card, judge by the agent's behaviour, never by searching the compiled intent
   lists for the new text: NAF rewrites them with a model.
   Its logs may also show the new text in the instructions the agent ran with
   ([docs/05](../../docs/05-scenarios.md#how-to-change-a-scenario)); logs can arrive a minute late,
   and missing text alone is not a fail.
3. **Check what it can touch:** repeat the smoke test for every critical criterion that goes
   through the same or a neighboring intent, and every transfer if the card routes calls. During
   the build the full rerun of scripted tests comes in [03-test](../../delivery/03-test/README.md);
   after launch, if the agent has scripted tests, rerun them all
   ([run-tests](../run-tests/SKILL.md)) before you call the fix done.
4. **On a fail,** find the cause in the logs and change the text, or put the old text back. On the
   CLI path, the undo is a live change with its own "yes": `newo workflow revert` for a copy,
   `newo workflow edit` back to the old text for your own card. In the Workflow Builder, the
   partner types the old text back and saves the card (step 2). Then check that the old behavior
   is back. A card typed back in the Builder may stay custom; only Newo support can say whether
   it can follow library updates again (`revert` puts the library card back).
   Two failures the same way: stop, show the partner and follow
   [get-unstuck](../get-unstuck/SKILL.md).
5. **Write it down** in `build-notes.md`: the criterion, the card, the new text, the test
   `session_id`s, and "custom card: no library updates".

Then the next criterion, from step 1.

## Next

Back to [build-agent, step 4](../build-agent/SKILL.md#4-health-check): the health check also
catches broken routing (an intent type that points to a scenario that does not exist).

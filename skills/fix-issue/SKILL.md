---
name: fix-issue
description: Fix one problem found in a live agent's conversations - confirm the cause, choose the lowest level (setting, knowledge, scenario, or a request to Newo), change one thing after an explicit "yes", then check new conversations. Use after review-agent, or when a partner says "fix this", "the agent keeps saying X", "the agent gave the wrong price", "apply the fix". A new behavior nobody built yet goes to adjust-scenarios.
---

# Fix one issue

Stage: [05-operate](../../delivery/05-operate/README.md), "Fixing an issue". A change here reaches real
callers. One problem, one change, one "yes" at a time.

**The agent has a Flight Book** (its setting `project_attributes_agent_flight_book_url` holds a link): don't work from this
skill. Load [nfb-harness](../../plugins/newo-flight-book/skills/nfb-harness/SKILL.md), read the sheet's Implementation Log
to the end, and make the change with `nfb-change`: others work on the same agent and must see it.

## Before you start

1. **The account.** Name the customer and its IDN from `get_customers` and get a "yes" once per session
   ([setup check, check 3](../../docs/setup-check.md#3-the-right-account)). With a `build-notes.md`,
   compare its `Account idn`; if they differ, stop.
2. **Test mode.** Read `project_attributes_setting_test_mode`, say in plain words whether it is on, and
   follow [AGENTS.md, rule 10](../../AGENTS.md#3-rules-always).
3. **The problem.** One, with at least one session id that shows it, from
   [review-agent](../review-agent/SKILL.md) or the partner. A conversation from before an earlier fix
   says nothing about that fix: check its date.

## 1. Confirm the cause

Read one conversation that shows the problem (`get_session`), the caller's lines first, then its logs
(`search_logs` with that `session_id`, `levels` `error` and `warning`). Compare with the
[symptom table](../../playbooks/improve-and-fix.md#1-find-the-cause) and
[common issues](../../docs/debugging/common-issues.md). Say the cause in one sentence, with what shows it.

**Not sure of the cause:** don't try a change to see what happens. Say what is missing, and read a
second conversation. Still not sure: [draft-support-request](../draft-support-request/SKILL.md).

## 2. Choose the lowest level

From the ladder in
[docs/03](../../docs/03-configure-and-customize.md#the-ladder-always-try-the-lowest-step-first):

| Level | How |
|---|---|
| **Setting** (hours, prices, FAQ, greeting, transfers) | `search_customer_attributes` to find it, `get_customer_attribute` for the whole value (the search cuts long ones), the [attribute reference](../../reference/attributes/index.md) for its format. Then step 3 |
| **Knowledge** | read `project_attributes_setting_knowledge_source` first. `akb_studio`: the partner changes it in Knowledge Studio. Otherwise see "Knowledge topics" below |
| **Scenario** (how the conversation runs) | [adjust-scenarios](../adjust-scenarios/SKILL.md), which has its own proof, "yes" and checks. Stop here |
| **Framework code, a platform bug, or anything only Newo can do** | [draft-support-request](../draft-support-request/SKILL.md) with the session ids. Stop here |

Leave alone: read-only settings, those marked "(DON'T CHANGE)", the canvas and its compiled settings
(`…_ami_*`, `…_itm_*`), and any setting that holds a key or password.

**Knowledge topics.** `create_knowledge_base_topic` only adds: a topic with the same name does not
replace the old one, and both stay. So use it only for a fact the agent doesn't have yet
(`search_knowledge_base_topics` first; the agent's knowledge base belongs to `GeneralManagerAgent` in the
project `naf`). To correct a topic that exists, give the partner the new text
for the portal. A new topic has no undo here either: removing it is a delete, which the person asks
Newo for ([rule 2](../../AGENTS.md#3-rules-always)). Say so before the "yes".

## 3. Show the change and wait for "yes"

- What callers will notice: "Callers who ask about Sunday will hear that you're closed."
- "This will change your live agent: `<setting>`, <old value> → <new value>. Yes?" For a long value,
  show the changed part and say that the rest stays the same.
- When: at once for new conversations, or at a quiet hour if the partner prefers.
- Where the old value is kept: `work/<agent-name>/changes/YYYY-MM-DD-<setting>.txt`, and a row in
  "Changes made" of `weekly-review.md`.

A "yes" covers this change only. Then save the old value, whole, before you write.

## 4. Apply and read back

`set_customer_attribute_value` overwrites the whole value: send all of it, not only the changed part.
Then `get_customer_attribute`: the stored value must be exactly the new one. If it is not, say so and
offer to put the old value back.

Reading it back shows that it is saved, not that the agent uses it. Hours, time zone, languages and
voice settings are compiled and may need a publish. This skill doesn't publish: follow
[improve and fix, "Before you publish"](../../playbooks/improve-and-fix.md#before-you-publish) with the
partner, because a publish can take the account off Newo's updates.

Tell the partner in three lines: **Changed**, **Not changed**, **Check it by**.

## 5. Check new conversations

Only conversations that **started after the change** count.

1. **Repeat the problem.** What a chat can show: `send_message` to a sandbox connector (from
   `get_connectors`), then the reply with `search_conversations`. The sandbox sends no call, SMS or
   email, but a booking in another system is real without test mode (rule 10). What only a call can
   show: ask the partner to call, and
   [prove the change is live](../../playbooks/improve-and-fix.md#prove-a-change-is-live).
2. **Rerun the scripted tests,** all of them, if the agent has any ([run-tests](../run-tests/SKILL.md)). A
   problem a chat can show becomes a new one.
3. **Watch real callers.** `list_sessions` from the time of the change: the next three to five
   conversations of the same `session_type`. None yet: say so, and offer to look later. Don't call the
   fix confirmed before that.

Still broken: put the old value back after a "yes", and return to step 1 with what you learned. The
same failure twice: stop, and follow [get-unstuck](../get-unstuck/SKILL.md).

Report what changed, what the new conversations show, how to undo it and what to watch. Update "Issues"
and "Changes made" in `weekly-review.md` after a "yes".

## Never

- Call a `delete_*` tool.
- Write, publish or activate project code (`write_project_version_files`, `publish_project_version`,
  `activate_project_version`).
- Make a second change before the first one is checked.

## Next

[review-agent](../review-agent/SKILL.md) for the next reason, or
[agent-session-audit](../agent-session-audit/SKILL.md) next week.

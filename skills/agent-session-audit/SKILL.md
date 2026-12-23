---
name: agent-session-audit
description: Weekly numbers for a partner's live agents from the Newo MCP - conversations by channel, leads, units used, and conversations with a missed step - in one table, one row per agent. Use when a partner asks "how are my agents doing", "weekly numbers", "how many calls, leads or units this week", "which agent should I look at". Read only. Why one agent's conversations failed is review-agent; the configuration is docs/07-health-check.md.
---

# Weekly session audit

Stage: [05-operate](../../delivery/05-operate/README.md), "The review". Read only: nothing changes on
the platform. It produces a table in the chat and, on request, the "Numbers" block of
`work/<agent-name>/weekly-review.md`
([template](../../delivery/05-operate/templates/weekly-review.md)).

Plain counts only: no scores, no "good" or "bad", no targets, no comparison between partners.

## Before you start

- **The tool** is the Newo Customer MCP ([README.md, "Set up"](../../README.md#set-up)). The CLI has
  no session list with results: without the MCP, say so, and offer the
  [review playbook](../../playbooks/review-conversations.md) for one agent instead.
- **Which agents.** `get_customers` lists every account the partner's sign-in opens, one agent per
  account, 20 per page unless you raise `per`. Ask whether to cover all of them or the ones they
  name, and say the names back.
- **Which week.** By default the last 7 full days, in UTC. Say the dates. The partner may ask for
  the business's time zone or another period.
- **Callers' data.** `list_sessions` returns summaries that can hold names, numbers and health data
  ([AGENTS.md, rule 5](../../AGENTS.md#3-rules-always)). Count; never repeat them in the chat or a file.

## 1. Collect the conversations

For each agent, `list_sessions` with `customer_idn`, `from_datetime`, `to_datetime` and `per` 100.
Page on until you have `total` sessions. If a page says `truncated: true`, say that the count is
incomplete.

**Leave out what no caller started:**
- `channel: technical`: the platform's own sessions (agent creation, Vibe). They have an empty
  result and would inflate "No result".
- connectors with `sandbox` or `vibe` in the name;
- `is_test: true`. It is set when the caller said it was a test, or the session ran in test mode.
  A tester who said nothing about it is counted as a real caller: ask the partner whether anyone
  tested in that week.

**Channel,** from `connector`:

| `connector` | Say |
|---|---|
| `newo_voice/newo_voice_connector_web` | website call |
| any other `channel: voice` | phone |
| `newo_chat/...` | website chat |
| `twilio_messenger/...`, `newo_sms/...` | text message |
| anything else | its name |

## 2. Count

| Number | How |
|---|---|
| Conversations | sessions left after step 1, by channel |
| Caller said nothing | `user_messages: 0` (a hang-up, or a voicemail on an outbound call) |
| Leads | `is_lead: true` |
| Missed step | at least one ❌ line in `actual_result` |
| No result | the caller spoke, and `actual_result` is empty. The result is written a minute or more after the end: a conversation that has just ended has none yet |
| Units used | `get_customer_usage` with `start_at` and `end_at` of the same week: `totals`. Units include tests, so they don't divide by the conversations above |

**A missed step is not a failed conversation.** ❌ marks one step of the scenario that didn't happen.
The platform still counts the conversation as a success when the agent took a message, transferred
the call or the caller changed their mind. Its own verdict is **Auto assessment** in the portal:
Conversations page, a filter and a field in each conversation's details. `list_sessions` doesn't
return it (`result_success` is empty or a person's assessment); [review-agent](../review-agent/SKILL.md)
reads it.

**IVR and routing agents.** The partner, or the agent's `sow.md`, says that it only routes calls:
show its conversations and units, leave the result columns empty, and note "Routes calls only".
Never leave the agent out.

## 3. Report

| Agent | Conversations (phone / website call / chat / text) | Caller said nothing | Leads | Missed step | No result | Units used | Note |
|---|---|---|---|---|---|---|---|

Then two or three sentences in plain counts: the agents with the most conversations, the most missed
steps, the most without a result.

Write the numbers into `weekly-review.md` only after a "yes".

## Next

- For the agent with the most missed steps: "Want me to look at why? I'll group its conversations by
  reason" ([review-agent](../review-agent/SKILL.md)).
- Many conversations without a result, or none at all on an agent that should be live: check that
  calls reach it ([go-live](../../docs/telephony/go-live.md)).

---
name: review-agent
description: Review one live agent's conversations that went wrong, from the Newo MCP - group them by reason with the platform's own verdict, read the dialogue and logs behind the biggest reasons, and say what to do next. Use when a partner asks "why are calls failing", "review this agent", "what went wrong this week", "look at the bad calls", "why didn't callers get what they wanted". Read only; fixes go to fix-issue. For an owner who wants a short report on the latest conversations, use playbooks/review-conversations.md.
---

# Review one agent's conversations

Stage: [05-operate](../../delivery/05-operate/README.md), "The review". Read only. It produces a
grouped report in the chat and, on request, the "Missed steps by reason" and "Issues" tables of
`work/<agent-name>/weekly-review.md`
([template](../../delivery/05-operate/templates/weekly-review.md)).

## Before you start

- **The tool** is the Newo Customer MCP. Find the agent with `get_customers` and say its name back.
- **The period.** The same week as [agent-session-audit](../agent-session-audit/SKILL.md) (by default
  the last 7 full days, UTC), or what the partner asks.
- **What was agreed.** `acceptance-criteria.yaml` in `work/<agent-name>/`; without it, the
  [shared requirements](../share-requirements/SKILL.md#read-it), if there are any.
- **Callers' data.** Dialogue, summaries, events and logs hold names, numbers and sometimes health
  data ([health data](../../docs/integrations/README.md#health-data)). Read only the conversations
  this review needs, and describe patterns. No names, numbers or transcripts in the chat or a file.
  Session ids are fine in the partner's files.
- **An agent that only routes calls** has no scenario steps to judge: give the number of
  conversations and stop.

## 1. Find the candidates

`list_sessions` for the period, without tests and technical sessions
([agent-session-audit, step 1](../agent-session-audit/SKILL.md#1-collect-the-conversations)). A
**candidate** has at least one ❌ line in `actual_result`, or one of these notes after a `---` line:

| Note in `actual_result` | Meaning |
|---|---|
| `Probably technical issue: <text>` | the assessment read an error in the logs |
| `Experienced issue: <text>` | the caller complained, for example about a message that didn't arrive |
| `Probably refused by the user.` | the caller declined, or left while the agent was still on it |
| `Probably failed by the user.` | the agent did its part, the caller broke off |

`Must be reported to Technical Owners.` is an internal flag: ignore it. All of this text is written
by a model after the conversation. It points to the calls to read; it is not proof.

## 2. Group them by the platform's verdict

**One group per conversation,** the first that matches:

1. **Spam or sales call:** `session_type` says spam, or the verdict event (below) has
   `metrics.voice.spam_detected: true` (agents on NAF 4.16 or later).
2. **Caller declined or ended:** a "refused" or "failed by the user" note.
3. **Goal not reached:** the verdict is a failure.
4. **Handled another way:** the verdict is a success: the agent took a message, transferred the
   call, or missed only a smaller step.
5. **No verdict:** there is no event, or it has no verdict.

**The verdict.** For the candidates that groups 1 and 2 don't settle, call `search_conversations` with
the `session_id`, `event_names: ["session_ended"]` and `turn_type: "custom"`. Read `aiResultSuccess` and
`agentSuccessCode`: `0` is a failure, `1` a success, `2` a success in another way (saved by a message
or a transfer). It is the same as **Auto assessment** in the portal. The event also holds the whole
transcript: read the 20 newest candidates, say "20 of N read", and go on only if the partner asks.

The partner can see all failures at once in the portal: Conversations page, filter **Auto assessment**.
Use it for a busy agent, and when the partner's list and yours differ: the portal is right.

**Two tags,** counted next to the groups:

- **Technical problem:** a technical or experienced-issue note that names something that broke. Not
  when it only says that the caller hung up or that the cause is unknown.
- **Agent mistake:** you read the conversation, and the agent said or did something wrong. A step the
  conversation never reached is not a mistake. When in doubt, no tag.

## 3. Read the conversations behind the top reasons

Take the two or three largest groups or tags, "Goal not reached" always among them. Read two or three
conversations of each:

1. `get_session` for the dialogue. Lines that start with `System log`, `Debug log` or `THOUGHTS` are
   the agent's internal notes: the caller never heard them.
2. **The caller's lines first.** Phonetic nonsense or a language nobody spoke means that the speech
   recognizer is set wrong: stop judging the agent on that call
   ([review playbook, step 2](../../playbooks/review-conversations.md#2-read-the-callers-lines-first)).
3. `search_logs` with that `session_id` and `levels` `error` and `warning`. Errors are not always tagged
   with the session: if there are none, search the minutes of the call without `session_id`.

Write each pattern in your own words: what callers wanted, where it went wrong, what the logs show,
and which [acceptance criterion](../../delivery/05-operate/README.md#the-review) it breaks, if the
agent has any.

## 4. Report

| Group | Conversations |
|---|---|
| Goal not reached | |
| Caller declined or ended | |
| Handled another way | |
| Spam or sales call | |
| No verdict | |
| **Tags:** Technical problem / Agent mistake | / |

Say how many conversations the week had, how many were candidates and how many you read. Then, for
each top reason: the pattern, two or three session ids, and what comes next:

| Reason | Next |
|---|---|
| Agent mistake, or a missing or wrong fact | [fix-issue](../fix-issue/SKILL.md) |
| Technical problem | [fix-issue](../fix-issue/SKILL.md): it finds the cause, and drafts a support request if only Newo can fix it |
| Caller declined or ended | usually nothing. If the dialogue shows that the agent drove callers away, it is an agent mistake |
| Handled another way | nothing, unless the business wanted it finished on the call |
| Spam or sales call | nothing to fix |
| No verdict | the partner looks at these conversations in the portal |

Write the tables into `weekly-review.md` only after a "yes".

## Next

[fix-issue](../fix-issue/SKILL.md), one reason at a time.

# Text tests

## Sandbox chat through the API

The recipe is in the
[API reference, Sandbox](../../reference/api.md#sandbox):
1. Find the `sandbox` integration and a `running` sandbox connector.
2. Create a test persona and an actor.
3. Send a message.
4. Poll the chat history until the agent's reply appears.

To continue the conversation, keep the same actor.

## Sandbox chat through the MCP

1. Use `get_connectors(customer_idn)` to find a running sandbox connector.
2. Send a message with `send_message(customer_idn, connector_idn, text)` and note the
   returned actor and event IDs and the send time.
3. Poll `search_conversations(customer_idn, connector="sandbox/<connector_idn>",
   from_datetime=<send time>)`, match the actor or event ID, and read the reply with
   `get_session(customer_idn, session_id)`. Continue with the returned actor as
   `actor_external_id`.
4. For one conversation's logs, use `search_logs` with its `session_id` or `external_event_id`.

Follow the test mode and real-action checks in [run-tests](../../skills/run-tests/SKILL.md).

## Repeatable chat cases

Keep custom cases in `work/<agent>/testing/custom-cases/*.yaml`, using the
[case format](../../test-library/schema/case-format.md). Add them to the test plan and run it
with `scripts/testing/run_tests.py` (`start`, `next`, `record`, `result`, `finish`); use
`scripts/testing/render_report.py` for the report. See [run-tests](../../skills/run-tests/SKILL.md)
for the complete sequence, including matching replies and repeating critical checks. Rerun all
scripted tests after every fix.

Test conversations stay in the conversation list. For integrations that create real records,
follow the test mode and real-action checks before testing.

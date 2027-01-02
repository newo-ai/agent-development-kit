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

1. Use `get_connectors(customer_idn)` to find a running sandbox connector **(to confirm)**.
2. Send a message with `send_message(customer_idn, connector_idn, text)` and note the
   returned actor and event IDs and the send time.
3. Poll `search_conversations(customer_idn, connector="sandbox/<connector_idn>",
   from_datetime=<send time>)`, match the actor or event ID, and read the reply with
   `get_session(customer_idn, session_id)`. Continue with the returned actor as
   `actor_external_id` **(to confirm: arguments, fields and `get_session`)**.
4. For one conversation's logs, use `search_logs` with its `session_id` or `external_event_id`.

Follow the test mode and real-action checks in [run-tests](../../skills/run-tests/SKILL.md).

## Sandbox chat with the CLI

```bash
newo sandbox "Hi, are you open on Sunday?" --json      # reply, session_id, every part of the answer
newo sandbox --list-connectors                         # which sandbox connectors exist
```

Keep the `session_id` from the JSON: it finds the logs of that conversation
(`newo logs --session-id <id>`).

## Scripted tests: `newo test`

A YAML file with turns and expectations. The CLI runs them in one conversation, stops at the first
failure, and with `--json` gives a machine-readable report with log correlation IDs.

```yaml
name: opening hours and booking
timeout: 90
turns:
  - message: "Hi, are you open on Sunday?"
    expect:
      contains: "Sunday"
  - message: "Can I book a table for two tomorrow at 7 pm?"
    timeout: 120
    expect:
      not_contains: "error"
      regex: "(7|seven)"
```

```bash
newo test ./tests/opening-hours.yaml
newo test ./tests/opening-hours.yaml --json
```

Read the JSON, not only the exit code: exit 1 covers a failed turn, a timeout, skipped turns
and a setup error alike. Do not save the JSON in `work/` or a repository: it holds the
conversation text. In CI, run the same command on the saved test files and keep only the
pass or fail summary.

Tips:
- Expectations on exact wording break when the model rephrases. Prefer:
  - key facts (`contains: ["Sunday", "10"]`);
  - `not_contains` for what must never be said.
- Each run creates a test persona that is not deleted. Test conversations show up in the
  conversation list. Their names (`newo-cli-...`, `setup-test-...`) tell them apart.
- Integrations that create real records (bookings, CRM leads) need a test account in that system,
  or test mode on the agent.

## Repeatable chat cases

Keep custom cases in `work/<agent>/testing/custom-cases/*.yaml`, using the
[case format](../../test-library/schema/case-format.md). Add them to the test plan and run it
with `scripts/testing/run_tests.py` (`start`, `next`, `record`, `result`, `finish`); use
`scripts/testing/render_report.py` for a readable copy only when requested. See
[run-tests](../../skills/run-tests/SKILL.md) for the complete sequence, including matching replies
and repeating critical checks. Rerun all
scripted tests after every fix.

Test conversations stay in the conversation list. For integrations that create real records,
follow the test mode and real-action checks before testing.

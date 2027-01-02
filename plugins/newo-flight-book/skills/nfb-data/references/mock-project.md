# The mock integration: a separate Newo project

**First look whether the system is ready to connect:** `python3 tools/samples.py connections`. A ready connection has a simulator of its own, and you build no mock.

The mock is a small project of its own, installed in the agent's account next to `naf`. It plays the business's API: it gets a request, waits 1-2 seconds and returns an answer. Working mocks of this shape exist on Newo accounts. The parts marked **(to confirm)** are not yet proven.

**Not a mock:** test records in the knowledge base (the AKB or Knowledge Studio). There the model sees all records and decides itself what matches: no request, no delay, no "not found", no error. Never use it as a replacement. If the project cannot be installed, stop, tell the user in one line, and offer: hand the call over in phase 1, or wait for Newo.

## Step 3.4: prepare it (no account needed)

Write to the project folder, in `mock/`:
1. **The contract**, in `mock/contract.md`: request fields, answer fields, result codes. Copy the names from the real API's description when there is one, so that step 6.1 changes only the address and the keys. No description yet: propose the fields and mark them "to match with the real API".
2. **The records**, only from the Test Users tab. Every value is exactly the one in the tab, which the dialogs and the test cases say too. The mock compares what the real API will get: for a card that is usually the last 4 digits of the test user's number, so its record holds these. The API identifies by the full number: the record holds the full made-up number.
3. **The answers.** At least one record or trigger for each:

| Case | The mock returns |
|---|---|
| Found | `{"status": "found", ...the record's data}` |
| Not found: no record matches **all** the fields | `{"status": "not_found"}`, never a near match and never which field was wrong |
| Error | `{"status": "error"}` |
| No answer | nothing, so that the agent's timeout is tested |

4. **The project files**, below.

Tell the user in one line: "The test API is ready: it answers found, not found, error and no answer."

## The project

Project `BackendMock`, one agent `mock_agent`, one flow `MockFlow`, one skill `_handle_request` (runner `nsl`). The flow subscribes to the event `backend_mock_request` (integration `system`, connector `system`). In the ZIP: `project.yaml` → `agents/mock_agent/agent.yaml` → `flows/MockFlow/flow.yaml` → `skills/_handle_request.nsl`, each `include`-ing the next.

What the skill does, in this order:
1. **Reads the fields from the conversation.** The event has no ready fields: it carries `memory` (the conversation text), and `tool_arguments` is `"{}"`. So a structured generation takes them out.
2. Compares them with the records, and waits 2 seconds.
3. **Returns the answer to the agent with the system event `urgent_message`.** This is the one way back, for every result: found, not found and error. The agent does not listen to any other event of yours, such as `backend_mock_result`.

```
{% set args = GetTriggeredAct().arguments %}
{% set schema = {
  "type": "object",
  "properties": {
    "card_last4": {"type": "string", "description": "Only the last 4 digits of the card. Empty if not given."},
    "date": {"type": "string", "description": "Date of the transaction, YYYY-MM-DD. Empty if not given."},
    "amount": {"type": "string", "description": "Amount with two decimals, for example 150.00. Empty if not given."}
  },
  "required": ["card_last4", "date", "amount"]
} %}
{% system %}
Today is {{GetDateTime(format="datetime", timezone=GetCustomerAttribute(field="project_business_time_zone"))}}. Take the fields from the conversation. Use the latest value the user confirmed. Never guess.
<Conversation>
{{args.get("memory") or ""}}
</Conversation>
{% end %}
{% set req = json.loads(Gen(jsonSchema=schema, validateSchema=True, temperature=0.2, topP=0, skipFilter=True)) %}

{% set records = [
  {"card_last4": "1234", "date": "2026-01-15", "amount": "150.00", "merchant": "Example Store"}
] %}
{% set result = namespace(answer={"status": "not_found"}) %}
{% for r in records %}
  {% if r.card_last4 == req.card_last4 and r.date == req.date and r.amount == req.amount %}
    {% set result.answer = {"status": "found", "record": r} %}
  {% endif %}
{% endfor %}
{{Sleep(duration="2", interruptible="False")}}

{{SendSystemEvent(
    eventIdn="urgent_message",
    connectorIdn="system",
    cv2_passthrough="tool_result",
    baseInstruction="Transaction lookup response received. Use this response as the only source of truth. Do not invent missing values. If the response is an error or cannot answer the caller's request, apologize briefly and offer staff help. Never read out card digits. Response: " ~ json.dumps(result.answer, ensure_ascii=False, indent=2),
    uninterruptible="True"
)}}
```

- **Always pass `cv2_passthrough="tool_result"`.** New agents run with `project_attributes_setting_cv2_tools_owner` = `contract`. In this mode the platform silences every `urgent_message` without this mark: it only writes `legacy_notice | silenced` to the log, and the agent says that it has no result yet. The platform's own calculator, time zone and transfer tools pass the same mark. Do not change `cv2_tools_owner` to get around it.
- Do not pass `actorIds`: the event then goes to the conversation that sent the request. An empty actor ID makes the call fail.
- Adapt the first sentence of `baseInstruction` to the call reason, and write what the agent does on `not_found` as the sample dialogs say (ask again, or transfer).
- Add the error and no-answer triggers from the contract. No answer: do not send the event at all.
- Never write the request to a log of your own.

**In Python** (runner `python_wasm`) the same call is:

```python
import json
import newo

newo.events.send_system(
    event_idn="urgent_message",
    connector_idn="system",
    uninterruptible=True,
    cv2_passthrough="tool_result",
    baseInstruction="Transaction lookup response received. ... Response: " + json.dumps(answer, ensure_ascii=False, indent=2),
)
```

Write the mock in NSL unless the project already uses Python. **It decides by the values it gets and by the state, never by the wording of a line** (`../../nfb-contract-forge/references/decide-by-state.md`); `tools/speech_words.py mock/` shows 0 RED before the import.

**What is checked.** In contract mode, in the sandbox chat: the agent says the result by itself for found, not found and error, 10 to 15 seconds after the caller's message. The mark is needed for it. **(to confirm)**: a phone call, the no-answer case on the platform, a second lookup after a corrected value, and the Python form.

## Step 5.1: install and connect it

For a new agent it is on the setup list of the creation "yes": name it there in plain words ("a test API that answers like your real one"). For an agent that already exists, ask for a "yes" of its own. On a new agent steps 1 to 6 are row 8a of `nfb-build`: after the first install report is good (row 3) and before the account setup (row 10). Step 7 is part of row 13.
1. Check that this is the project's test agent, never a production account or the business's live agent, and that no session is open.
2. Create the empty project: `POST /api/v3/designer/projects` with `{"idn": "BackendMock", "title": "BackendMock", "description": "..."}`.
3. Import the ZIP: `import-url`, upload, `import-url/complete` with `"project_idn": "BackendMock"` and `"publish_after_import": false` (`reference/api.md`). Never import into `naf`. Never print the signed upload address.
4. Publish the version. For a new project this does **not** activate it (for a running project the API reference says that a publish also activates). Activate it with `POST /api/v3/designer/customer-links` and `{"project_idn": "BackendMock", "link": {"type": "local", "data": {"project_version_id": "<version id>"}}}`.
5. Read `customer-links`: `BackendMock` is linked, and `naf` has the same version as before.
6. Connect the lookup tool in `project_attributes_settings_platform_tools`: a tool with the key `backend_mock_request` and the action `send_event`. **The tool key is the event name.** Two conditions: all fields are given, and the agent's latest message says that it is checking now. `useConversationHistory` is `true`. Save the old value in `build-notes.md` first, and keep the tools that are already there. Write the value as one JSON **string**, never as an object: an object is refused (G19 in `../../nfb-build/references/apply-rules.md`). Read it back.
7. **Prove it after the contract check and before the text run.** Wait until the contract layer is installed and row 11b of `nfb-build` lets you chat: a RED there means not even one chat. Then in the sandbox chat run found, not found and error. For each, the log must show the request, the right fields and the `urgent_message`, and the agent must say this answer. A right sentence without a request in the log is a Fail.

**The agent does not say the result?** Find the last step that worked, in the log of that conversation:

| In the log | Cause | Fix |
|---|---|---|
| no run of `_handle_request` | the tool did not fire, or the project is not linked | the tool's conditions and key; `customer-links` |
| wrong or empty fields | the extraction | the schema's descriptions |
| no `SendSystemEvent` with `urgent_message` | an error in the skill, often an empty actor ID | read the error; no `actorIds` |
| `legacy_notice`, `silenced`, or `_cv2_pass` with an empty value | the mark is missing | `cv2_passthrough="tool_result"` |
| `push_agent_turn` after `UrgentMessage`, and still no result | the conversation logic holds the agent back | the contract layer (`nfb-debug`) |

## Later

- A change in the Test Users tab is a change of the mock, the same day: new version, publish, run the three cases again.
- **Step 6.1:** connect the tool to the real API, run the SDA dialogs again, and check that no tool points to the mock. The mock never answers a real caller. Its project stays in the account, linked to no tool: nothing is deleted.

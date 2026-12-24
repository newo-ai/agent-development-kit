# docs/ — platform documentation hub

Topical platform docs. One-task procedures live in ../playbooks/, exact formats in ../reference/.

## STRUCTURE

- `00-how-the-ecosystem-works.md` — why this repository exists, the shared framework (NAF)
- `01-platform-concepts.md` — accounts, attributes, connectors, conversations, V1/V2 designers
- `02-access-and-tools.md` — which path, CLI sign-in, plugin, Knowledge Studio, Customer MCP, secrets
- `03-configure-and-customize.md` — customization ladder, when a change takes effect
- `04-naf-change-policy.md` — exceptional framework changes: alternatives, consent, notice
- `05-scenarios.md` — Workflow Builder scenarios; edit them in the Builder or with `newo workflow`
- `06-knowledge.md` — AKB, Knowledge Studio, search services, personal-data rules
- `07-health-check.md` — level A/B review procedure and reporting
- `08-connector-settings.md` — read, write and verify connector settings
- `setup-check.md` — four checks: CLI, sign-in, account, sandbox round trip
- `quick-start-desktop.md` — setup for a non-technical person in the Claude desktop app (ZIP)
- `assistant-guide.md` — long-form guide for working with an owner (the most linked page)
- `debugging/` — conversation logs, search answers, Studio troubleshooting, common issues
- `telephony/` — forwarding, go-live, phone numbers, transfers, WebSocket voice API
- `integrations/` — HTTP/REST and MCP procedures, PMS appointment example; `vendors/` holds
  the 34 one-format vendor pages plus their index
- `testing/` — scripted text tests, voice tests
- `humans/` — how to talk to the owner
- `support/` — bug reports and operations requests
- `sop/` — SOPs (standard operating procedures): steps the person does by hand (connect the MCP,
  sign in to the CLI, edit a scenario). `../playbooks/` holds steps for the assistant
- `images/` — ChatGPT setup screenshots used by assistant-guide.md

## WHERE TO LOOK

| Task | Go to |
|---|---|
| Which tool for a task, CLI sign-in, MCP setup, secrets | [02-access-and-tools.md](02-access-and-tools.md) |
| Steps the person does by hand | [sop/](sop/README.md) |
| Change a setting; when it takes effect | [03-configure-and-customize.md](03-configure-and-customize.md) |
| Knowledge base, search quality | [06-knowledge.md](06-knowledge.md), [debugging/search-debug.md](debugging/search-debug.md) |
| Check an agent's health | [07-health-check.md](07-health-check.md) |
| Connector or speech-recognizer settings | [08-connector-settings.md](08-connector-settings.md) |
| Phone numbers, forwarding, go-live | [telephony/](telephony/README.md) |
| Connect a CRM / booking / PMS | [integrations/](integrations/README.md) |
| A named vendor system (Housecall Pro, Dentrix, Square, ...) | [integrations/vendors/](integrations/vendors/README.md) |
| Why a call went wrong | [debugging/](debugging/README.md) |
| Prove it works | [testing/](testing/README.md) |

## CONVENTIONS

- `00`–`08` is a topic list, not a reading order; the delivery lifecycle is numbered separately
  under ../delivery/.
- Hub pages link to detail pages instead of repeating them; keep it that way.
- Anchors are lowercase hyphenated slugs and other pages link to them
  (`#d-newo-customer-mcp-server`, `#scripted-tests-newo-test`) — rename headings carefully.
- The 34 vendor pages in [integrations/vendors/](integrations/vendors/README.md) share one
  column format (How it connects / Partner does / Assistant does / Newo only, plus the Newo
  side route); a format change ripples through all of them.

## ANTI-PATTERNS

- `PATCH` on connector settings reports success but silently ignores the settings — always
  `POST /api/v1/integrations/connectors/{id}/settings` ([08](08-connector-settings.md)). Send
  every setting; a partial body resets the others
  ([08, Change one setting](08-connector-settings.md#change-one-setting-without-resetting-the-others)).
- Level B fields: edit in the Workflow Builder, or with `newo workflow` (CLI 5.7.0+,
  [05](05-scenarios.md#edit-a-scenario-through-the-cli)); never write the canvas or its compiled
  attributes directly; never build a
  parallel structure next to the existing one ([07](07-health-check.md)).
- Never answer a settings question from memory — read the live value ([08](08-connector-settings.md)).
- No account details, personal data or secrets in public issues ([support/](support/README.md)).
- Create agents with the MCP's `create_customer` **(to confirm)**; the older plugin's `create_agent`
  only in that plugin's own chat. Never send the owner to agent.newo.ai/creator
  ([02, "Which path"](02-access-and-tools.md#which-path), [assistant-guide.md](assistant-guide.md)).

# reference/ — exact API and attribute formats

The source of exact formats. Guides and procedures live in ../docs/ and ../playbooks/.

## WHERE TO LOOK

| Need | Go to |
|---|---|
| Current API (Flow Designer V2) | [api.md](api.md) |
| Accounts without the V2 flag (archived V1) | [api-v1.md](api-v1.md) |
| What an attribute means, its tier and type | [attributes/index.md](attributes/index.md) → group page |
| Industry-specific settings | attributes/industries/ (9 pages: beauty, catering, cleaning, dental, general, home_service, hospitality, restaurant, sales) |
| CLI equivalents (`newo pull`, `newo push`) | [api.md](api.md), "Change a skill" (CLI 4.6.0+ for V2) |

## CONVENTIONS

- Decide the designer version first: `GET /api/v1/customer/settings/name/projects_v2_enabled`.
  On a V2 account, never change skills or publish through the old V1 requests ([api.md](api.md)).
- The attribute catalog lists IDN, title, setup tier (A basic, B common, C advanced), level and
  value type, then links to a group page for details; groups 1–6 also have `-advanced` variants.
- Attribute values are always strings — booleans are the strings `"True"` and `"False"`; send
  the whole attribute, not only the value.
- The live account wins: when it differs from this documentation, trust the live value
  ([README.md](README.md)).
- Other pages depend on anchors into api.md (`#which-designer`, `#attributes`, `#publish`,
  `#akb`, `#conversations`, `#integrations-and-connectors`, `#logs`, `#sandbox`) and
  api-v1.md (`#publish`) — do not rename those headings.
- Every endpoint row in [api.md](api.md) carries a status tag — `checked`, `from client code`,
  `from platform docs`, `from the API schema`; a `checked` row was called while the guide was
  written.
- Attribute descriptions sit inside a four-backtick fenced block (it nests triple-backtick
  examples); keep the outer fence at four backticks.

## ANTI-PATTERNS

- Never `DELETE`; ask the owner before every change (api.md, api-v1.md).
- Read-only settings: do not change them. Secret values: never display them.
- [attributes/8-system.md](attributes/8-system.md) attributes are platform-managed — "do not
  edit this attribute manually" applies throughout that file.
- The project attribute in [attributes/1-business.md](attributes/1-business.md) must not change
  after the agent is created.
- The connector `PATCH` accepts only `title` and `connector_idn` — `status` and `settings` are
  ignored, and there is no `PUT` route ([api.md](api.md)).
- `GET /api/v1/account` returns 403 with an account API key; use
  `GET /api/v1/customer/profile` ([api.md, Known limits](api.md#known-limits)).
- The reset attributes `project_attributes_rag_knowledge_base_append_text_reset` and
  `…_websites_reset` wipe appended AKB memory and cannot be undone from runtime state
  ([attributes/3-knowledge-base.md](attributes/3-knowledge-base.md)).
- Deprecated: language requirements must not be encoded in style fields
  ([attributes/2-agent.md](attributes/2-agent.md), "Deprecated Guidance"); the embedded schema
  in [attributes/4-agent-behavior-advanced.md](attributes/4-agent-behavior-advanced.md) is
  deprecated — use `resource`.

## HOTSPOTS (search inside, do not read whole files)

- attributes/8-system.md — 5,300+ lines, platform-managed throughout
- attributes/4-agent-behavior-advanced.md — 5,300+; 2-agent.md — 1,500+; 1-business.md — 1,200+;
  attributes/industries/restaurant.md — 1,700+; attributes/index.md — 370+

---
name: newo-knowledge
description: Use when working with Newo Knowledge Studio through the newo-knowledge connector - reading or editing an agent's knowledge base, running autotests, publishing, creating a Studio organization or a Newo voice agent, or configuring and debugging that agent through the Newo API (settings, connectors, sessions, logs, versions).
---

# Newo Knowledge Studio

The `newo-knowledge` connector signs in with your Google account through OAuth. You approve it once. After
the connector was added, the person quits the program completely and opens it again, then signs in. On the consent
screen the default is "All my organizations, including future ones": the organizations the person has now and the ones
they create or join later, with their own role in each. Every right needed to create, configure and debug the agent is ticked by default (read,
write, publish, "Full Newo access", organization and agent creation; version deletion is not). Never ask the person
to sign in again after `create_agent`: the same connection already has these rights in the created organization.
The person can instead choose "Only new organizations" or "Only one existing organization". An existing organization
that already has a Newo agent gives rights for knowledge work only, never for creating an agent.

## Working rules

1. Call `whoami` first. It returns the organization, the rights of this connection and today's budget.
2. One connection can work in several organizations: the one chosen at sign-in and every organization it created.
   `whoami` lists them in `organizations`. The newest one the connection created is the default; pass
   `organization_id` to work in another. There is no need to reconnect after creating an organization.
   **Before the first write, be sure which agent it is.** The list holds agents of other sessions and other
   businesses, and the default changes with every new agent. The person asks for a new agent: create it, never
   rewrite one that is already there. Change an agent that this session did not create only after the person named
   it or said "yes" to its name; a general "I approve everything" is not that choice. Pass `organization_id` in every call.
3. `create_agent` creates a real Newo account with a phone number. By default it also creates a new Studio
   organization for that business, so do not ask the person which organization to use; supply `business_name` or
   `website`. Pass `organization` only to target an existing organization that has no agent yet. At most 10
   organizations can be created per person per 24 hours. Call it only after the person explicitly
   confirms the business, the website, the language and the terms, in this conversation. Send it once, keep the same
   `idempotency_key`, and poll `get_agent_creation`; never resend on a timeout.
4. Publishing to production changes what callers hear. Confirm with the person before `promote_to_production`
   or `rollback`.
5. Never paste customer phone numbers, e-mails or other personal data into sources unless the person asks for it.
6. To configure or inspect the organization's own Newo agent (settings, connectors, sessions, logs, project
   versions), use `newo_request` on this connector. Do not ask the person to add a separate Newo connector.
   Request paths, parameters and bodies are documented in the API reference:
   https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md. Before the first call, check
   `GET /api/v1/customer/settings/name/projects_v2_enabled`; if it is off, use `reference/api-v1.md` instead.
   Use `match` and `fields` to keep answers short, and `next_offset` to read long answers in parts.
   Every change (POST, PUT, PATCH) needs the person's confirmation in this conversation first; DELETE is not
   available. Reading sessions, logs and conversations, and any change, need the "Full Newo access" right,
   which only an owner can grant. A connection made with the default choice already has it for the organizations it
created. If a call returns `forbidden_scope` (the person unticked a right, or chose an existing organization), say
which right is missing; only then ask the person to reconnect once and choose that organization.
7. After changing template-level settings that the agent reads at install time, call `reinstall_agent` once
   and report the returned event id. It does not refresh the opening hours or the phone greeting: those need the NAF
   account setup (in the plugin `newo-flight-book`: `nfb-harness/references/platform-tools.md`, "The account setup").

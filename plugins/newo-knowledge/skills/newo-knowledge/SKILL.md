---
name: newo-knowledge
description: Use when working with Newo Knowledge Studio through the newo-knowledge connector - reading or editing an agent's knowledge base, running autotests, publishing, or creating a Studio organization or a Newo voice agent.
---

# Newo Knowledge Studio

The `newo-knowledge` connector signs in with your Google account through OAuth. You approve it once. On the
consent screen the default is "New organization": the assistant creates a new Studio organization for each business.
You can instead open "Work in an existing organization" and pick one you belong to. Organizations that already have
a connected Newo agent are shown greyed; they can be used for knowledge work only, never for creating an agent.

## Working rules

1. Call `whoami` first. It returns the organization, the rights of this connection and today's budget.
2. One connection can work in several organizations: the one chosen at sign-in and every organization it created.
   `whoami` lists them in `organizations`. The newest one the connection created is the default; pass
   `organization_id` to work in another. There is no need to reconnect after creating an organization.
3. `create_agent` creates a real paid Newo account with a phone number. By default it also creates a new Studio
   organization for that business, so do not ask the person which organization to use; supply `business_name` or
   `website`. Pass `organization` only to target an existing organization that has no agent yet. At most 10
   organizations can be created per person per 24 hours. Call it only after the person explicitly
   confirms the business, the website, the language and the terms, in this conversation. Send it once, keep the same
   `idempotency_key`, and poll `get_agent_creation`; never resend on a timeout.
4. Publishing to production changes what callers hear. Confirm with the person before `promote_to_production`
   or `rollback`.
5. Never paste customer phone numbers, e-mails or other personal data into sources unless the person asks for it.

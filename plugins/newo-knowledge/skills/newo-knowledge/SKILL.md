---
name: newo-knowledge
description: Use when working with Newo Knowledge Studio through the newo-knowledge connector - reading or editing an agent's knowledge base, running autotests, publishing, or creating a Studio organization or a Newo voice agent.
---

# Newo Knowledge Studio

The `newo-knowledge` connector signs in with your Google account through OAuth. On the consent screen you pick
the Studio organization the connection works in and tick the rights it may use. Only organizations you belong to
are listed.

## Working rules

1. Call `whoami` first. It returns the organization, the rights of this connection and today's budget.
2. A connection never switches organizations. `create_organization` creates a new organization you own, but the
   current connection stays on the organization chosen at sign-in. To work in the new one, reconnect (`/mcp` in
   Claude Code) and choose it. A user with no organizations at all can tick only "Create Studio organizations";
   that connection binds itself to the first organization it creates.
3. `create_agent` creates a real paid Newo account with a phone number. Call it only after the person explicitly
   confirms the business, the website, the language and the terms, in this conversation. Send it once, keep the same
   `idempotency_key`, and poll `get_agent_creation`; never resend on a timeout.
4. Publishing to production changes what callers hear. Confirm with the person before `promote_to_production`
   or `rollback`.
5. Never paste customer phone numbers, e-mails or other personal data into sources unless the person asks for it.

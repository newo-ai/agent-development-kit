# newo-knowledge plugin

Adds the Newo Knowledge Studio MCP connector (`https://app.knowledge.newo.ai/mcp`) and a short skill with the
working rules for it. The connector covers the knowledge base and the organization's own Newo agent
(`newo_request`, `reinstall_agent`), so no separate Newo connector is needed.

## Install

- **Claude desktop app:** Plugins → newo-knowledge (organization library) → Install. No command line needed.
- **Claude Code CLI:** `/plugin marketplace add newo-ai/agent-development-kit`, then
  `/plugin install newo-knowledge@newo`.
- **Without the plugin:** add a custom connector with the address above (desktop app: Settings → Connectors), or run
  `claude mcp add --transport http -s user newo-knowledge https://app.knowledge.newo.ai/mcp`. In the desktop app this
  command can fail with "command not found: claude" even when the CLI is installed, because the app's shell does not
  load the PATH from `~/.zshrc`; run it in a separate Terminal window. Add the server once: not as a user server and
  again in a project `.mcp.json`.
- **Google Antigravity:** it does not read this plugin's `.mcp.json`, and one of its two layouts hides the list of MCP
  servers. Follow the [step-by-step guide](../newo-flight-book/skills/nfb-discovery/references/connect-antigravity.md).

## Sign in

A session loads its connectors when it starts. After installing or adding the connector, start a new session, then
open `/mcp`, choose `newo-knowledge` and sign in with Google. On the consent screen keep "New organization" (the
assistant creates one Studio organization per business) and press Allow. For a new organization the screen starts
with every right the assistant needs already ticked: read, write, publish, "Full Newo access", and organization and
agent creation. Only version deletion starts unticked. This one sign-in is enough to create the agent and then
configure and debug it (settings, skills, connectors, sessions, logs, reinstall): there is no second sign-in after
`create_agent`. Choosing an existing organization instead starts with the sensitive rights unticked; only an owner
can tick "Full Newo access".

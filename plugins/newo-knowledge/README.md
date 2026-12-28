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

A program reads its list of connectors when it starts. After installing or adding the connector, **quit the program
completely and open it again** (Claude desktop app, Claude Code, Codex, Antigravity or another one; on a Mac Cmd+Q,
closing the window is not enough). Then the connector is in the list and waits for your sign-in:

- **Claude desktop app and Claude Code:** type `/mcp`, press Enter, choose `newo-knowledge`, press Authenticate.
- **Codex:** Settings → MCP servers → Authenticate; in a terminal `codex mcp login newo-knowledge`.
- **Antigravity:** the [step-by-step guide](../newo-flight-book/skills/nfb-discovery/references/connect-antigravity.md).

Sign in with Google. On the consent screen keep "All my organizations, including future ones", leave the ticks as they
are and press Allow once. Every right the assistant needs is already ticked: read, write, publish, "Full Newo access",
and organization and agent creation; only version deletion starts unticked. This one sign-in is enough to create an
agent and then configure and debug it (settings, skills, connectors, sessions, logs, reinstall): there is no second
sign-in after `create_agent`.

**The browser shows `{"error":"invalid_request"}`:** Allow was pressed twice, or the page belongs to an earlier or
expired attempt. Do not press Back. Close the Studio tabs, look in the program whether the connector already works, and if not, start the
sign-in again from the program and use only the new page.

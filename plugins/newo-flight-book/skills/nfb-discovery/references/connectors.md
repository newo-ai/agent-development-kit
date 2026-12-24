# Connect Knowledge Studio and Google Sheets

Open this file only when a connector is missing or a sign-in fails. It is a part of §2.1.

_Connectors: order._ **Connectors come one at a time, and never in the first message.** Call `whoami` to see whether the Knowledge Studio MCP (`newo-knowledge`) is connected, and check the Google Sheets editor connector (§0.2). If one is missing, the **welcome message** ends with the first one, as its only request: "While I read, please connect X." **The two connectors come before everything else** (materials, questions, details of the plan): the user has the most energy at the start, and nothing can be built or written down without them. Knowledge Studio comes first (the agent can be created only through it, §6.1). Ask for the Google Sheets editor only after the user said Studio is connected and `whoami` answers; never list both in one message.

_Connectors: the message._ Each such message is three to five lines: what to connect, why in half a sentence, and the steps for the user's own client only, for example in the Claude desktop app: "While I read your site, please connect Newo Knowledge Studio: in Claude open Plugins, install newo-knowledge, then sign in with Google, keep 'New organization' and press Allow. Tell me when it is done."

_Connectors: reference, not text for the user._ Everything below is your reference, not text for the user: give a part of it only when the user's case needs it (another client, a failure, the consent screen when they reach it). Reference for connecting Knowledge Studio (no API key, the user signs in with their Google account; never ask for a key in the chat). The server is `https://app.knowledge.newo.ai/mcp`.

(a) **Claude desktop app, Code tab, the usual case** with a local session (the harness never runs in the Chat tab, in Claude Code in a browser or in a cloud session: `nfb-harness`, preflight step 0): install the plugin **newo-knowledge** from the app's Plugins (the organization library, or the ADK marketplace `newo-ai/agent-development-kit`; it carries the connector). This is the default: many partners have no CLI, and the app's own shell may not find it even when it is installed, or add a custom connector in Settings → Connectors → Add custom connector: name `Newo Knowledge Studio`, URL `https://app.knowledge.newo.ai/mcp`.

(b) **Only if the user works in the CLI**: offer to run `claude mcp add --transport http -s user newo-knowledge https://app.knowledge.newo.ai/mcp` and run it on their "yes". In the desktop app's own shell and its terminal pane this can fail with "command not found: claude" even when the CLI is installed (that shell does not load the user's PATH); then ask the user to run the same command in a separate Terminal window. Never also add a project `.mcp.json` with a server of the same name: two copies mean two sign-ins.

_New session._ **New tools appear only in a new session**: a session loads its MCP servers when it starts, so a connector added mid-session brings no tools, even after sign-in. After adding it, ask the user to start a new session with the NFB Harness (or reload). (Antigravity is different: `connect-antigravity.md`.) In the new session your first message asks only for the sign-in, as numbered steps, one action per line, and pressing Enter is a step of its own (users type `/mcp` and wait, because they do not know they must press Enter): 1. Type `/mcp` in the message box. 2. Press **Enter**. 3. In the list that opens, choose `newo-knowledge`. 4. Press **Authenticate**. 5. Sign in with Google. 6. On the consent screen keep "New organization", leave the ticks as they are and press **Allow**. Then call `whoami`. In a claude.ai chat, turn the connector on for this chat.

(c) Codex and other clients: add an HTTP MCP server with the same URL and sign in.

(d) **Antigravity: always open `connect-antigravity.md` first** and send the steps from there. Its own agent explains this wrongly from memory (it names a menu of another program), and the app hides the list of servers until one setting is changed.

_"Not available to org members"._ If the user shows the plugin page with the connector marked "Not available to org members" and "Contact an organization owner to add connectors", they are in a chat or a browser or cloud session, where the company's Claude owner decides which connectors members may use. Do not troubleshoot it: send them to a desktop coding agent with a local folder (preflight step 0). Only if they must use the chat, they ask their Claude organization owner to make the connector available to members.

_No custom connectors._ If the company account does not allow custom connectors, the user creates the agent in the Knowledge Studio web app (§6.1) and gives you the IDN. Do not search the connector directory for it: it is not listed there. Keep reading the site meanwhile; check again with `whoami` before §6.1.

_Consent screen._ On the consent screen (say this in the same message as the sign-in, it is part of that one action) the user keeps the default "New organization" and presses Allow without changing the ticks: for a new organization every right you need is ticked by default (read, write, publish, "Full Newo access", organization and agent creation), so this one sign-in covers creating, configuring and debugging the new agent (§6.1). Only version deletion stays unticked; it is not needed. The same holds in the Claude desktop app, Claude Code and Codex. Do not tell the user to pick an existing organization: an organization that already has an agent gives knowledge-only rights and cannot create an agent.

_After sign-in._ After connecting, call `whoami`. Rights listed in `pending_scopes` are already granted; they apply to the organization `create_agent` will create. Do not call `create_organization` and do not ask the user to reconnect before `create_agent`. Never ask for a second sign-in after `create_agent`: the same connection already has every right in the organization it created.

_Reconnect._ Ask the user to reconnect only if a call returns `forbidden_scope` (a right was unticked): before `create_agent`, tell them to keep "New organization" and leave every box ticked except version deletion; after `create_agent`, tell them to choose the organization `create_agent` created and tick the missing right.

_Several organizations._ One connection works in every organization it created; `whoami` lists them in `organizations`, the newest is the default, `organization_id` selects another. Never reconnect to switch organizations.

---
Where the § references lead (open one only when the step needs it):
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §0.5, welcome message: `website-and-connectors.md`
- §6.1: `../../nfb-build/references/create.md`

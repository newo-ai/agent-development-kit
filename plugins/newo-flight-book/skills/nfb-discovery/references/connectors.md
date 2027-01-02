# Connect Knowledge Studio and Google Sheets

Open this file only when a connector is missing or a sign-in fails. It is a part of §2.1.

_Connectors: order._ **Connectors come one at a time, and never in the first message.** Call `whoami` to see whether the Knowledge Studio MCP (`newo-knowledge`) is connected, and check the Google Sheets editor connector (§0.2). Ask for the missing ones **right after the user chose one of the three ways** (`../../nfb-harness/references/housekeeping.md`), one message each: "Please connect X." **They come before everything else** (materials, questions, details of the plan): the user has the most energy at the start, and nothing can be built or written down without them. Knowledge Studio comes first (the agent can be created only through it, §6.1). Ask for the Google Sheets editor only after the user said Studio is connected and `whoami` answers; never list both in one message.

_Connectors: the message._ Each such message is three to five lines: what to connect, why in half a sentence, and the steps for the user's own client only, for example in the Claude desktop app: "First, please connect Newo Knowledge Studio: in Claude open Plugins, install newo-knowledge, then sign in with Google, keep 'All my organizations, including future ones' and press Allow. Tell me when it is done."

_Connectors: reference, not text for the user._ Everything below is your reference, not text for the user: give a part of it only when the user's case needs it (another client, a failure, the consent screen when they reach it). Reference for connecting Knowledge Studio (no API key, the user signs in with their Google account; never ask for a key in the chat). The server is `https://app.knowledge.newo.ai/mcp`.

(a) **Claude desktop app, Code tab, the usual case** with a local session (the harness never runs in the Chat tab, in Claude Code in a browser or in a cloud session: `nfb-harness`, preflight step 0): install the plugin **newo-knowledge** from the app's Plugins (the organization library, or the ADK marketplace `newo-ai/agent-development-kit`; it carries the connector). This is the default: many partners have no CLI, and the app's own shell may not find it even when it is installed, or add a custom connector in Settings → Connectors → Add custom connector: name `Newo Knowledge Studio`, URL `https://app.knowledge.newo.ai/mcp`.

(b) **Only if the user works in the CLI**: offer to run `claude mcp add --transport http -s user newo-knowledge https://app.knowledge.newo.ai/mcp` and run it on their "yes". In the desktop app's own shell and its terminal pane this can fail with "command not found: claude" even when the CLI is installed (that shell does not load the user's PATH); then ask the user to run the same command in a separate Terminal window. Never also add a project `.mcp.json` with a server of the same name: two copies mean two sign-ins.

_Restart the app after adding a server, then sign in._ **In every coding agent:** a program reads its list of MCP servers when it starts. A server added while it runs is often missing from the list, and a new session alone does not always bring it. Do not send the user through the menus, and do not ask for a new session: ask them to **quit the program completely and open it again**. The order is always the same:
1. Add the server or install the plugin.
2. Save the state (`../../nfb-harness/SKILL.md`, "Every turn"), so that nothing is lost.
3. Ask the user to quit and open the program again (the table), in the same project folder, and to write "Continue <business>" there.
4. The server is now in the list, **not signed in yet**. This is normal: say so in advance.
5. Your first message after the restart asks only for the sign-in. Then call `whoami`.

| Program | Quit and open again | Where to sign in |
|---|---|---|
| Claude desktop app, Code tab | Mac: **Cmd+Q**. Windows: quit from the icon near the clock; closing the window leaves the app running | type `/mcp`, press **Enter**, choose `newo-knowledge`, press **Authenticate** |
| Claude Code in a terminal | type `/exit`, then `claude` in the same folder | the same |
| Codex app | Mac: **Cmd+Q**; Windows: quit the app | Settings → **MCP servers** → **Authenticate** next to `newo-knowledge` |
| Codex in a terminal | leave it, then `codex` in the same folder | `codex mcp login newo-knowledge` in the terminal |
| Antigravity | Mac: **Cmd+Q**; Windows: quit the app | `connect-antigravity.md`, section 2 |
| Another program, or a code editor with an extension | quit the whole program, not only the chat panel | its list of MCP servers |

> "I have added Newo Knowledge Studio. Now please quit this app completely (Cmd+Q on a Mac; closing the window is not enough) and open it again. Open the same folder and write: Continue <business>. Then I will ask you to sign in, that is one click and your Google account."

_The sign-in message_ (Claude Code and the Claude desktop app; the other programs by the table) has numbered steps, one action per line, and pressing Enter is a step of its own (users type `/mcp` and wait, because they do not know they must press Enter): 1. Type `/mcp` in the message box. 2. Press **Enter**. 3. In the list that opens, choose `newo-knowledge`. 4. Press **Authenticate**. 5. Sign in with Google. 6. On the consent screen keep "All my organizations, including future ones", leave the ticks as they are and press **Allow** once; if the page shows an error, do not press Back. Then call `whoami`. Still not in the list after the restart: check that the server was really added (its name and address in the program's settings), then restart once more.

_The browser shows `{"error":"invalid_request"}` instead of coming back._ The page did not accept this **Allow**. Usual reasons: it was pressed twice, the page is from an earlier attempt or was open for more than 10 minutes, or two sign-ins were open at once. Ask the user to: 1. close every browser tab of app.knowledge.newo.ai; 2. go back to the program and look whether `newo-knowledge` is already connected (call `whoami`): the first press may have worked (the user can also see it in Studio: Admin keys → Connected assistants); 3. if not, press **Authenticate** again and use only the new page, one press on **Allow**. The same error twice in a row: ask them to try once with another browser as the default one, and give Newo the time of the attempt and the name of the browser. Never ask for the address line of that page: it can hold a sign-in code.

(c) **Codex:** in the app, Settings → **MCP servers** → **Add server**, name `newo-knowledge`, type **Streamable HTTP**, the same URL, save; or put `[mcp_servers.newo-knowledge]` with `url = "https://app.knowledge.newo.ai/mcp"` into `~/.codex/config.toml` after the user's "yes" ([Codex: MCP](https://learn.chatgpt.com/docs/extend/mcp)). **Other clients:** add an HTTP MCP server with the same URL. Then restart and sign in, as above.

(d) **Antigravity: always open `connect-antigravity.md` first** and send the steps from there. Its own agent explains this wrongly from memory (it names a menu of another program), and the app hides the list of servers until one setting is changed.

_"Not available to org members"._ If the user shows the plugin page with the connector marked "Not available to org members" and "Contact an organization owner to add connectors", they are in a chat or a browser or cloud session, where the company's Claude owner decides which connectors members may use. Do not troubleshoot it: send them to a desktop coding agent with a local folder (preflight step 0). Only if they must use the chat, they ask their Claude organization owner to make the connector available to members.

_No custom connectors._ If the company account does not allow custom connectors, the user creates the agent in the Knowledge Studio web app (§6.1) and gives you the IDN. Do not search the connector directory for it: it is not listed there. Keep reading the site meanwhile; check again with `whoami` before §6.1.

_Consent screen._ On the consent screen (say this in the same message as the sign-in, it is part of that one action) the user keeps the preselected "All my organizations, including future ones" and presses Allow without changing the ticks: every right you need is ticked by default (read, write, publish, "Full Newo access", organization and agent creation), so **one sign-in is enough for all their agents**, the ones they have now and the ones they create or join later, with the user's own role in each. Only version deletion stays unticked; it is not needed. The screen says that agents which already take calls are included: that is access, not permission to change them (`../../nfb-harness/references/which-agent.md`). A user who does not want that chooses "Only new organizations". (This choice is live since 26.12.2026; what the user sees on the screen: *to confirm* on a real project.) The same holds in the Claude desktop app, Claude Code and Codex. Do not tell the user to pick "Only one existing organization": with an agent in it, it gives rights for the knowledge only and cannot create an agent.

_After sign-in._ After connecting, call `whoami`. Rights listed in `pending_scopes` are already granted; they apply to the organization `create_agent` will create. Do not call `create_organization` and do not ask the user to reconnect before `create_agent`. Never ask for a second sign-in after `create_agent`: the same connection already works in the new organization.

_Reconnect._ Ask the user to reconnect only if a call returns `forbidden_scope` (a right was unticked): tell them to keep "All my organizations, including future ones" and leave every box ticked except version deletion, before and after `create_agent` alike. **An older sign-in** (made before this choice existed) goes on working, but only in the organizations it already has. The user needs an agent that `whoami` does not list: ask once to connect again and keep "All my organizations, including future ones". Everything needed is in the list: do not ask for a new sign-in.

_Several organizations._ `whoami` lists them in `organizations`. Pass `organization_id` in **every** call: Studio does not choose for you, and a call without it can be refused with `organization_required`. Then take the ID from `whoami` and the line `Target agent` of the notes; when it is not clear which organization is meant, ask the user. Never reconnect to switch organizations.

---
Where the § references lead (open one only when the step needs it):
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §0.5, welcome message: `website-and-connectors.md`
- §6.1: `../../nfb-build/references/create.md`

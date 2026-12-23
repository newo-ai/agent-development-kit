# Website, welcome message and connectors

### 2.1 Start with the website
First message, right after the user says they want an agent: the question about the website, with buttons and a "no website" choice ("The first question" at the end of this file), and nothing else (no connectors, no plan, no list of steps ahead).
As soon as you have it, start reading it **in the background** and keep talking to the user: in Claude Code, start a subagent with `run_in_background` (the Agent tool) that crawls the site and writes what it found, with the page of each fact, for the list below; in Codex or another client, use its own background task, and where there is none, read between the user's answers. Never make the user wait for the crawl. (If the user already agreed to create the agent, the creator research of §6.1 does the reading.) In the same turn, send the welcome message (below), which asks for the user's materials.

_Connectors: order._ **Connectors come one at a time, and never in the first message.** Call `whoami` to see whether the Knowledge Studio MCP (`newo-knowledge`) is connected, and check the Google Sheets editor connector (§0.2). If one is missing, ask for the first one in the message **after** the welcome message, when the user has answered about the materials (sent them, or said there are none): "While I read, please connect X." Knowledge Studio comes first (the agent can be created only through it, §6.1). Ask for the Google Sheets editor only after the user said Studio is connected and `whoami` answers; never list both in one message.

_Connectors: the message._ Each such message is three to five lines: what to connect, why in half a sentence, and the steps for the user's own client only, for example in the Claude desktop app: "While I read your site, please connect Newo Knowledge Studio: in Claude open Plugins, install newo-knowledge, then sign in with Google, keep 'New organization' and press Allow. Tell me when it is done."

_Connectors: reference, not text for the user._ Everything below is your reference, not text for the user: give a part of it only when the user's case needs it (another client, a failure, the consent screen when they reach it). Reference for connecting Knowledge Studio (no API key, the user signs in with their Google account; never ask for a key in the chat). The server is `https://app.knowledge.newo.ai/mcp`.

(a) **Claude desktop app, Code tab, the usual case** with a local session (the harness never runs in the Chat tab, in Claude Code in a browser or in a cloud session: `nfb-harness`, preflight step 0): install the plugin **newo-knowledge** from the app's Plugins (the organization library, or the ADK marketplace `newo-ai/agent-development-kit`; it carries the connector). This is the default: many partners have no CLI, and the app's own shell may not find it even when it is installed, or add a custom connector in Settings → Connectors → Add custom connector: name `Newo Knowledge Studio`, URL `https://app.knowledge.newo.ai/mcp`.

(b) **Only if the user works in the CLI**: offer to run `claude mcp add --transport http -s user newo-knowledge https://app.knowledge.newo.ai/mcp` and run it on their "yes". In the desktop app's own shell and its terminal pane this can fail with "command not found: claude" even when the CLI is installed (that shell does not load the user's PATH); then ask the user to run the same command in a separate Terminal window. Never also add a project `.mcp.json` with a server of the same name: two copies mean two sign-ins.

_New session._ **New tools appear only in a new session**: a session loads its MCP servers when it starts, so a connector added mid-session brings no tools, even after sign-in. After adding it, ask the user to start a new session with the NFB Harness (or reload). In the new session your first message asks only for the sign-in, as numbered steps, one action per line, and pressing Enter is a step of its own (users type `/mcp` and wait, because they do not know they must press Enter): 1. Type `/mcp` in the message box. 2. Press **Enter**. 3. In the list that opens, choose `newo-knowledge`. 4. Press **Authenticate**. 5. Sign in with Google. 6. On the consent screen keep "New organization", leave the ticks as they are and press **Allow**. Then call `whoami`. In a claude.ai chat, turn the connector on for this chat.

(c) Codex and other clients: add an HTTP MCP server with the same URL and sign in.

_"Not available to org members"._ If the user shows the plugin page with the connector marked "Not available to org members" and "Contact an organization owner to add connectors", they are in a chat or a browser or cloud session, where the company's Claude owner decides which connectors members may use. Do not troubleshoot it: send them to a desktop coding agent with a local folder (preflight step 0). Only if they must use the chat, they ask their Claude organization owner to make the connector available to members.

_No custom connectors._ If the company account does not allow custom connectors, the user creates the agent in the Knowledge Studio web app (§6.1) and gives you the IDN. Do not search the connector directory for it: it is not listed there. Keep reading the site meanwhile; check again with `whoami` before §6.1.

_Consent screen._ On the consent screen (say this in the same message as the sign-in, it is part of that one action) the user keeps the default "New organization" and presses Allow without changing the ticks: for a new organization every right you need is ticked by default (read, write, publish, "Full Newo access", organization and agent creation), so this one sign-in covers creating, configuring and debugging the new agent (§6.1). Only version deletion stays unticked; it is not needed. The same holds in the Claude desktop app, Claude Code and Codex. Do not tell the user to pick an existing organization: an organization that already has an agent gives knowledge-only rights and cannot create an agent.

_After sign-in._ After connecting, call `whoami`. Rights listed in `pending_scopes` are already granted; they apply to the organization `create_agent` will create. Do not call `create_organization` and do not ask the user to reconnect before `create_agent`. Never ask for a second sign-in after `create_agent`: the same connection already has every right in the organization it created.

_Reconnect._ Ask the user to reconnect only if a call returns `forbidden_scope` (a right was unticked): before `create_agent`, tell them to keep "New organization" and leave every box ticked except version deletion; after `create_agent`, tell them to choose the organization `create_agent` created and tick the missing right.

_Several organizations._ One connection works in every organization it created; `whoami` lists them in `organizations`, the newest is the default, `organization_id` selects another. Never reconnect to switch organizations.

Then study the site in depth before you ask anything else: every page that answers a question this interview will ask (§2 to §4): the business card (name, websites, the country of the headquarters, addresses, public phone numbers, opening hours, time zone, main and other languages, what the business does), the products and services with their prices, how it sells (orders, bookings, appointments, quotes), the policies callers ask about, the FAQ. Write down what you found and where. Everything the site answers is later shown to the user as a hypothesis to confirm (§0.4); you ask from zero only what the site does not say.

**The welcome message.** Right after the user sends the website, start the background crawl (§2.1) in its own subagent and, in the same turn, welcome the user. Say it in the user's language, warmly, in your own words close to this: "Thank you for your website! Welcome to building Voice AI agents with Newo.ai. We can build this agent together: I am a dedicated assistant, and I will interview you to build an agent that automates your contact center, call center or front desk. I am reading about your organization now. This is not a demo: we are building a real production agent (for a quick demo, newo.ai gives you one in about 3 minutes). The interview and the first build take about 30 to 90 minutes of your time; the test runs, the fixes and the trial launches then take a few days, mostly without you. We can pause at any point and continue later."

_The one request at its end._ "While I read, please send me all the materials you have about this agent. **If you have built this agent before, on Newo or on another platform, send me its instructions too, and give me access to it**, so that I can see what ideas you had then. Please no passwords or keys in this chat. Call recordings and confidential documents can wait: we offer you an NDA first." How to take the materials and read the earlier agent: `materials-and-secrets.md`.

_The table._ Show the table of the parts of the work between the welcome text and the request, so that the request stays last.

_Next message._ When the user has answered (materials, or "I have none"): the first missing connector (§2.1), or the first question of §2.2 when both connectors are there.

_Length._ The welcome message and the full plan table (at the start and at each change of stage) are the only long messages §0.4 allows; every other message ends with the short memo above.

## The first question (from our runs, not in the source)

Ask it with the multiple-choice tool, in the user's language. Skip it if the user already gave a website, a document or a description.

**Question:** "What can I study first to learn about your business?" In the question, say that a link can go straight into the free-text field.

| Button | Description on the button | What you do next |
|---|---|---|
| I have a website | Paste the link in the text field or in the next message | get the link, start the crawl, send the welcome message |
| Google Maps page | For a business with no site of its own | the same, with the Maps page |
| No website, I have documents | Requirements, a price list, instructions, a presentation | ask for the link or the files, read them in the background, send the welcome message |
| No website, I will describe it | Two sentences are enough | ask what the business does and in which country, then send the welcome message |

If the user pressed a button without a link, ask for that one thing in a short message.

**When there is no website:**
- Do not ask for it again, and mark this in `build-notes.md`. Step 1.1 is still done when the business card is confirmed.
- Build the business card from the documents, the description and what is usual in the industry. Mark each guess as a guess, and ask the simple facts as one list to confirm (§0.4).
- In the welcome message, thank the user for what they sent, not for a website.
- The website pages are not a knowledge source later: ask for articles or documents at step 3.1.
- `create_agent` gets `business_facts` in place of the website (§6.1).

---
Where the § references lead (open one only when the step needs it):
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §0.4: `../../nfb-harness/references/how-to-ask.md`
- §2: `../SKILL.md`
- §2.2: `calls-and-scope.md`
- §4: `../../nfb-design/references/interview.md`
- §6.1: `../../nfb-build/references/create.md`
- §0.5: Flight Book, header, version `../../nfb-sheet/references/create-and-share.md`, the look `../../nfb-sheet/references/look.md`, Log, Working Group, Agents `../../nfb-sheet/references/project-tabs.md`, plan stages `../../nfb-harness/references/plan-stages.md`, materials, NDA, secrets `materials-and-secrets.md`, memo, congratulations, tone `../../nfb-harness/references/how-to-ask.md`

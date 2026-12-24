# Website, welcome message and connectors

### 2.1 Start with the website
First message, right after the user says they want an agent: the first question, with buttons ("The first question" at the end of this file: a demo or a real agent, and the website), and nothing else (no connectors, no plan, no list of steps ahead).
As soon as you have it, start reading it **in the background** and keep talking to the user: in Claude Code, start a subagent with `run_in_background` (the Agent tool) that crawls the site and writes what it found, with the page of each fact, for the list below; in Codex or another client, use its own background task, and where there is none, read between the user's answers. Never make the user wait for the crawl. (If the user already agreed to create the agent, the creator research of §6.1 does the reading.) In the same turn, send the welcome message (below), which ends with the first missing connector.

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

Then study the site in depth before you ask anything else: every page that answers a question this interview will ask (§2 to §4): the business card (name, websites, the country of the headquarters, addresses, public phone numbers, opening hours, time zone, main and other languages, what the business does), the products and services with their prices, how it sells (orders, bookings, appointments, quotes), the policies callers ask about, the FAQ. Write down what you found and where. Everything the site answers is later shown to the user as a hypothesis to confirm (§0.4); you ask from zero only what the site does not say.

**The welcome message.** Right after the user sends the website, start the background crawl (§2.1) in its own subagent and, in the same turn, welcome the user. Short, warm, in the user's language, close to this:

> Thank you! I am reading your site now. Welcome to building a voice agent with Newo.ai. I will lead you through six stages:
> 1. **Getting started and your materials** ← we are here
> 2. The plan
> 3. Knowledge and customer data
> 4. Designing the agent
> 5. Building and testing
> 6. Going live
>
> About one to two hours of your time until the first tested version, in as many sessions as you like (an estimate).
>
> **First, please connect Newo Knowledge Studio:** *(the steps for the user's own client, three or four short lines)*

_Six lines, no table._ Do not show the steps of a stage (1.1, 1.2, …), their times, what is needed and what is delivered: a table of thirty rows at the start costs the user the energy you need for the connectors. The steps are in the Implementation Plan tab. If the user asks how a stage works, tell them about that stage only. This message has no memo at its end: the list already says where we are.

_Then, one message each:_
1. Knowledge Studio answers `whoami`: ask for the Google Sheets editor.
2. Google Sheets works: create the Flight Book, send its link in one line, and in the same message ask for the materials: "Now please send me the materials you have about this agent. **If you have built it before, on Newo or on another platform, send me its instructions and give me access to it**, so that I can see what ideas you had then. Please no passwords or keys in this chat. Call recordings and confidential documents can wait: we offer you an NDA first." How to take them: `materials-and-secrets.md`.
3. After the answer: the first question of §2.2.

A connector that is already there is skipped without a word. When both are there, the welcome message ends with the request for the materials. A connector that does not work after two attempts does not hold up the start: say so in one line, go on with the materials, and come back to it.

## The first question (from our runs, not in the source)

Ask with the multiple-choice tool, in the user's language. The tool can show **two questions in one message**: this is the one place where you use that, so that the start costs the user one answer. A client that shows only one question at a time: the demo question first.

**Question A: a demo or a real agent?** Leave it out when the user already said it: "a demo", "something simple", "for tomorrow's event" is a demo; a business that wants its calls answered, its systems connected or an older agent replaced is a real agent. "Quickly" alone, or signs of both: ask.

"What do you want to have at the end of today?"

| Button | Description on the button | What you do next |
|---|---|---|
| A quick demo, about 10 minutes | I decide everything from your website. It answers questions, takes messages and leads to one link. Not for real customers yet | load `nfb-demo` and leave this stage |
| A real agent, 1 to 2 hours of joint work | Your scenarios, your systems, tests. It can take real calls | stage 1, as below |

Recommend neither: both are right, for different wishes. A demo can become the real agent later, so nobody chooses wrong; say this when the user hesitates. A user who chose the demo gets **no** interview.

**Question B: the website.** Skip it if the user already gave a website, a document or a description.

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

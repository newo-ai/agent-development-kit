# Website and welcome message

### 2.1 Start with the website
First message, right after the user says they want an agent: the first question, with buttons (`first-question.md`: a demo or a real agent, and the website), and nothing else (no connectors, no plan, no list of steps ahead).
As soon as you have it, start reading it **in the background** and keep talking to the user: in Claude Code, start a subagent with `run_in_background` (the Agent tool) that crawls the site and writes what it found, with the page of each fact, for the list below; in Codex or another client, use its own background task, and where there is none, read between the user's answers. Never make the user wait for the crawl. (If the user already agreed to create the agent, the creator research of §6.1 does the reading.) In the same turn, send the welcome message (below), which ends with the first missing connector.

_Connectors:_ one at a time, never in the first message, Knowledge Studio first, and both before everything else (materials, questions, details of the plan). When one is missing, open `connectors.md`.

Then study the site in depth before you ask anything else: every page that answers a question this interview will ask (§2 to §4): the business card (name, websites, the country of the headquarters, addresses, public phone numbers, opening hours, time zone, main and other languages, what the business does), the short address of the booking page if there is one that can be said aloud (such as /reservations), the products and services with their prices, how it sells (orders, bookings, appointments, quotes), the policies callers ask about, the FAQ. Write down what you found and where. Everything the site answers is later shown to the user as a hypothesis to confirm (§0.4); you ask from zero only what the site does not say.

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

_Two tips, one line each_, right before the request for the connector: the model and the permission mode for the user's own client (`../../nfb-harness/references/your-client.md`). Leave a tip out when the client already runs that way. In Antigravity, where the connector steps are long, send them in the message after `whoami` answered.

_Then, one message each:_
1. Knowledge Studio answers `whoami`: ask for the Google Sheets editor.
2. Google Sheets works: create the Flight Book, send its link in one line, and in the same message ask for the materials: "Now please send me the materials you have about this agent. **If you have built it before, on Newo or on another platform, send me its instructions and give me access to it**, so that I can see what ideas you had then. Please no passwords or keys in this chat. Call recordings and confidential documents can wait: we offer you an NDA first." How to take them: `materials-and-secrets.md`.
3. After the answer: the first question of §2.2.

A connector that is already there is skipped without a word. When both are there, the welcome message ends with the request for the materials. A connector that does not work after two attempts does not hold up the start: say so in one line, go on with the materials, and come back to it.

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

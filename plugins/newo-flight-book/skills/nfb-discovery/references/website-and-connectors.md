# Website and welcome message

> **Pack note** (C19): §2.1 asks for the website as plain text. Ask it with buttons and a "no website" option: see `first-question.md`.

### 2.1 Start with the website
First message, right after the user says they want an agent: two or three lines that ask for the website and nothing else (no connectors, no plan, no list of steps ahead): "Give me your website, and I will study it first. A Google Maps link works too; if you have neither, tell me in two sentences what the business does."
As soon as you have it, start reading it **in the background** and keep talking to the user: in Claude Code, start a subagent with `run_in_background` (the Agent tool) that crawls the site and writes what it found, with the page of each fact, for the list below; in Codex or another client, use its own background task, and where there is none, read between the user's answers. Never make the user wait for the crawl. (If the user already agreed to create the agent, the creator research of §6.1 does the reading.) In the same turn, send the welcome message (below).

_Connectors:_ one at a time, never in the first message, Knowledge Studio first. Only when one is missing, open `connectors.md`.

Then study the site in depth before you ask anything else: every page that answers a question this interview will ask (§2 to §4): the business card (name, websites, the country of the headquarters, addresses, public phone numbers, opening hours, time zone, main and other languages, what the business does), the products and services with their prices, how it sells (orders, bookings, appointments, quotes), the policies callers ask about, the FAQ. Write down what you found and where. Everything the site answers is later shown to the user as a hypothesis to confirm (§0.4); you ask from zero only what the site does not say.

**The welcome message.** Right after the user sends the website or describes the task, start the background crawl if there is a site, and send this in the same turn, in the user's language. Nothing more: no introduction of yourself, no table, no list of steps.

> Understood: <the task in one or two sentences>.
>
> **Plan:**
> 1. **Materials and calls** ← we are here
> 2. Launch plan
> 3. Data and test API
> 4. Dialogs
> 5. Build and tests
> 6. Launch
>
> About 30 to 90 minutes of your time before the tests (an estimate). [Detailed plan](<link to the Implementation Plan tab>)
>
> **<one question or action>**

- Name stage 3 by what this agent needs: "Knowledge" for answers from documents, "Data and test API" for the caller's own data.
- No sheet yet: leave out the link.
- The question is the first missing connector (`connectors.md`), or the first question of §2.2 when both are there, or a fact that decides the account.
- When you created the sheet in this turn, add one line: our messages are recorded in its log, and everyone with access can read them.

**When there is no website:**
- Do not ask for it again, and mark this in `build-notes.md`. Step 1.1 is still done when the business card is confirmed.
- Build the business card from the documents, the description and what is usual in the industry. Mark each guess as a guess, and ask the simple facts as one list to confirm (§0.4).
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

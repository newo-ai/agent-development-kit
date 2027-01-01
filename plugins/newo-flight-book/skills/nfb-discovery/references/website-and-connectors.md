# Website and welcome message

### 2.1 Start with the website
The website comes before the three ways (`first-question.md`), and no connector, plan or list of steps with it.
As soon as you have it, start reading it **in the background** and keep talking to the user: in Claude Code, start a subagent with `run_in_background` (the Agent tool) that crawls the site and writes what it found, with the page of each fact, for the list below; in Codex or another client, use its own background task, and where there is none, read between the user's answers. Never make the user wait for the crawl. (If the user already agreed to create the agent, the creator research of §6.1 does the reading.) 

_Connectors:_ right after the user chose the way, all of them one after the other, Knowledge Studio first: `../../nfb-harness/references/housekeeping.md`. When one is missing, open `connectors.md`.

Then study the site in depth before you ask anything else: every page that answers a question this interview will ask (§2 to §4): the business card (name, websites, the country of the headquarters, addresses, public phone numbers, opening hours, time zone, main and other languages, what the business does), the short address of the booking page if there is one that can be said aloud (such as /reservations), the products and services with their prices, how it sells (orders, bookings, appointments, quotes), the policies callers ask about, the FAQ. Write down what you found and where. Everything the site answers is later shown to the user as a hypothesis to confirm (§0.4); you ask from zero only what the site does not say.

**The welcome message of way 3, together,** right after the housekeeping. Short, warm, in the user's language, close to this:

> Thank you, everything is connected, and I am reading your site now. I will lead you through six stages:
> 1. **Getting started and your materials** ← we are here
> 2. The plan
> 3. Knowledge and customer data
> 4. Designing the agent
> 5. Building and testing
> 6. Going live
>
> About three hours until the first tested version, in as many sessions as you like (an estimate).
>
> **First, please send me the materials you have about this agent.** If you have built it before, on Newo or on another platform, send me its instructions and give me access to it, so that I can see what ideas you had then. Please no passwords or keys in this chat. Call recordings and confidential documents can wait: we offer you an NDA first.

_Six lines, no table._ Do not show the steps of a stage (1.1, 1.2, …), their times, what is needed and what is delivered: a table of thirty rows at the start costs the user the energy you need for the questions. The steps are in the Implementation Plan tab. If the user asks how a stage works, tell them about that stage only. This message has no memo at its end: the list already says where we are.

_Before it:_ Google Sheets works, so create the Flight Book and send its link in one line. _After the answer:_ the first question of §2.2. How to take the materials: `materials-and-secrets.md`. A connector that does not work after two attempts does not hold up the start: say so in one line, go on with the materials, and come back to it.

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

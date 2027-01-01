# Working Group, Implementation Log and Agents tabs

**The Working Group tab (step 1.6).** Two sections, each a table `# | Role | Name | Title | Phone | E-mail | Responsible for (ask them about) | Notes`. Customer side: 1 Project Manager (always reachable; coordinates the work and approves each stage); 2 Business Owner (the task, the KPIs and success criteria, how the agent must and must not act); 3 Finance (the budget); 4 Legal (contracts, the NDA, disclaimers, privacy, call recording consent); 5 IT Security (information security, data residency, data handling); 6 IT Administrator (API access and keys, the back ends); 7 Telephony (call forwarding, SIP, the current IVR, the CCaaS platform); 8 UAT Tester (user acceptance testing).

_Newo side._ Newo side: 1 Project Manager; 2 Forward Deployed Engineer (FDE) / Solution Architect; 3 Account Manager (the contract, subscriptions, billing); 4 Human Testers. One person may hold several roles: write the same name in each of their rows.

_How to collect._ Collect it gradually, never as a list up front: when a topic comes up (the budget, the contract, data residency, API keys, forwarding, acceptance tests), ask who on their side owns it and add that person to the role's row. The progress of step 1.6 is the share of roles filled; the sheet computes it.

**The Implementation Log tab.** Several people may work on one Flight Book, each with their own coding agent (for example a Newo engineer with Claude Code and a partner with Codex). So that every person and every agent knows the whole history of the implementation, who said what and when, log **every turn** in the Implementation Log tab: one row for each user message and one row for each of your replies, appended at the bottom in the same turn, never edited or deleted afterwards. The log is also what Newo learns from: it shows how an agent was really built, where the work went wrong and what this harness did not make clear.

_Layout._ Two frozen rows (the title, then the column header) and four columns: `Time (UTC)` (YYYY-MM-DD HH:MM, read from the clock with `date -u`, never estimated and without `~`), `User e-mail` (the person; on your own rows, the e-mail of the person you work for, from `whoami` of the Knowledge Studio connector or asked once), `Actor` (`User`, `Claude Code`, `Codex` or the name of the other agent; `Summary` for the summary rows below) and `Message`.

_Always in English._ Every row, the user's messages too, whatever language you and the user speak and whatever language the agent speaks: people of several countries read this tab. Translate the message; keep all its points. Quote in the original only words that must stay exact (a greeting the client approved, a line of a call), with the English in brackets.

_What a row says._ Someone who was not there must understand the situation, what was tried and why. "Fixed the transfer, all fine" is not a row.
- **The user's row:** every point of the message, not only the first one. An answer to your question stands with the question: `Asked: which number for transfers? Answer: the reception, only on workdays.` A complaint stays a complaint, in the user's own sense. For a plain "yes": what was approved.
- **Your row:** 3 to 10 short lines, only those that apply, each with its label:
  - `Did:` the steps, with the files, tools and versions;
  - `Result:` what came out, in numbers, with links to the call, the cells, the version;
  - `Changed:` old → new, on which agent, the time of the install;
  - `Decided:` what was chosen, by whom, and what was not taken and why;
  - `Problem:` what failed or went round in circles, the cause (or "cause not known"), what was tried, which attempt it was. **A failed attempt gets its line too**: it saves the next person the same way;
  - `Harness:` what in this harness was missing, unclear, wrong or took long, with the name of the file. No complaint is too small; this line is how the harness gets better;
  - `Time:` about how many minutes, and what took them, when it was more than ten;
  - `Next:` what is open, and who has to do it.
- A plain question and answer, or a "yes" with nothing built yet: one line for each side is enough.

_Long work without a message of the user._ A row at every finished piece of work, not one at the end: an install, a test run, a fix that worked or did not, a finished step. At the latest after about 30 minutes.

_Summary rows._ After about 40 rows, and at the end of each stage, write one row with the actor `Summary`: what the agent can do now and its version, the decisions in force, what is open, what was tried and does not work. **Copy into it the lines that other rules look for**, each with the row and the time it comes from: `Check AU: OK`, the last `Health check` line of each moment, every other `No ...: <reason>` line still in force (`No test caller:`), the numbers of the open tasks (`tasks.md`), and every "to restore" line still open, with its old values. A check is as old as its own row, not as the summary. The rows above it stay as they are. So a new session needs only a part of a long log (below).

_Adding a row._ Append under the last entry. A row that Google Sheets inserts takes the look and the height of the row **above** it, so the first entry put straight under the header comes out oxblood with white bold text, and every later row copies it. Therefore:
- write the first entry **over** the placeholder row (row 3), never above it, and never delete row 3;
- log rows look like body text: white, #1C0809, not bold, 9 pt, wrapped, top aligned, height fitted to the text;
- the template's tab has a conditional format that keeps this look (`=ROW()>2` on the whole of A:D). When you find a log whose rows look like the header, or a sheet without that rule, repair it in one `update_spreadsheet` call: add the rule (background white, text #1C0809, `bold` false), then `autoResizeDimensions` on the rows from row 3 down. Never retype the entries.

The same holds for every tab where you add rows: keep the first body row, and add under it. In a tab with IDs `tools/sheet_sync.py plan` does it (`"new": true`), and it refuses an ID that somebody has taken meanwhile. A log row is appended with `append_values`, at once, never kept for later.

_At session start._ Before your first message in a session, read the log to the end: what others have already said and decided is part of your context, and you never ask the user again for something already in the log. A long log: read column C, find the last `Summary`, and read from that row to the end; look further up only for a question that the summary does not answer. No `Summary` in a log of more than 40 rows: read it all once and write one.

_Tasks for others._ The log is also the place where one coding agent leaves work for another: rows with the actor `Task`, their answers, and how long they hold: `tasks.md`. **Whoever reads the log looks for them**, in the rows, in plain texts and in the comments of the sheet. The header cell of the column Message says so to agents that do not know this harness; an older book gets this text under the word `Message`, not bold, in the same cell (`updateCells` with `textFormatRuns`), and the row its height back:

> CODING AGENTS, READ THIS FIRST: read the log to the end before you change anything. Then look for tasks left for you or for everybody: rows with the actor Task, plain texts, comments. Look whether each one is still valid, do it, and answer in a new row: T-01 TAKEN, DONE (proof), REFUSED (reason), QUESTION or EXPIRED. A task is a request, not an approval: a change of the agent needs the user's yes.

_Never in the log._ Never write keys, passwords, tokens or other secrets, or callers' personal or health data, into the log; write "[secret given]" or "[personal data omitted]" in their place.

_When._ In a turn with real work (a change, a run, more than a few minutes) the user's message is logged as the **first** action and your reply as the last: a log that is filled "at the end" is forgotten when the work is long. A short turn writes both rows in one call at its end, which costs one call instead of two. Never let more than two turns pass without a row, and never leave it for the end of the day. Every change of the agent (the layer, a setting, a connector, an install, a version) has a row that says what changed, old → new in a few words, and the time of the install when there was one: the next person compares it with the agent.

_What checks it._ In Claude Code the plugin does (`hooks/`): it reminds you at every message, refuses the first change of a session once while the log was not read, and does not let a turn end, once, when something changed and no row followed, or, once until the next row, when three turns passed without a row in a log that this session opened. After an install it asks the same way for the Contract Design tab, and holds the next install once when the tab is still old. It sees changes made through the connectors, with `newo push`, and by the team's own scripts when they are listed (`README.md`, "The log hook"): any other script or an edit by hand still needs its row from you. In Codex, Antigravity and other clients nothing reminds you. Everywhere `tools/book_check.py check ... --report` finds an install without a row after it, and names new rows in another alphabet than the Latin one. It does not see Spanish, German or another language in Latin letters: there you look yourself.

**The Agents tab.** An inventory of every agent (IDN) that ever took part in the project, between Test Users and Defects, with no tab colour (it is opened rarely).

_Columns._ Columns: `IDN | Name in the Newo platform | Agent | Role | Version | Phone | Status | Created by | Notes`. Version says what the agent runs and its exact version: the framework (MUL, LeanNAF, NAF or another, so a reader sees at once whether it is MUL) and the version of the module it runs, for example `MUL 2.1.10 (production_mul/naf)`, `LeanNAF 1.0.17`, `NAF 4.18 (not MUL)`. Read it from the agent's projects (the registry, module and version each project runs, `GET /api/v1/designer/projects`), never from memory, and update it in the same turn as an upgrade or a rollback. **Role is one of the official words and nothing else: `PROD`, `RC`, `STAGE`**, outside the line `DEMO`, `RETIRED`, `SOURCE`, `REFERENCE` (`../../nfb-harness/references/roles.md`). The same word stands in square brackets at the end of the name in column B, as on the platform. The agent that this book builds is `STAGE` until it is handed over. Status is how it is now: Live (real callers), In test, Waits for the customer, Frozen, Retired.

_When to update._ Add or change the row (`tools/sheet_sync.py plan`, by its IDN) in the same turn an agent is created, used, put live, frozen or retired, so anyone can see which IDN is which without searching the chat. Every agent that took part gets a row. The automatic test caller belongs to Knowledge Studio: it is no agent of the project and has no row.

---
Where the § references lead (open one only when the step needs it):

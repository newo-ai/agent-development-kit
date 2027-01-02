# Newo Flight Book Harness (plugin)

The process for building a Newo voice agent, from the business website to go-live (with two short paths:
a demo in 5 to 10 minutes, and a full agent that is built automatically), split into sixteen
skills. The project's state lives in its Flight Book (a Google Sheet) and in `build-notes.md`, not in
the chat. Version 4.0.0 (02.01.2027; 2.1 is the frozen Google Doc).

**Where it runs.** Only in a desktop coding agent with a project folder on the user's own computer: the
Claude desktop app (Code tab, local session), Claude Code in a terminal, the Codex desktop app or CLI, or
Antigravity. Not in a chat, not in Claude Code in a browser (claude.ai/code) and not in any cloud
session: there the harness asks the user to switch, and does nothing else.

**Who leads.** Building a new agent end to end, with a Flight Book: the NFB Harness (`nfb-harness`)
leads and decides the order of work. One task on an existing agent without a Flight Book (a change, a
test run, a fix): the ADK delivery skills lead. The ADK's safety rules apply in both cases.

**This plugin is the only source of the NFB Harness.** The Google Doc "Newo Flight Book Harness" and
the Markdown copy in Newo's own repository are frozen at 2.1 and are not updated. Every change goes
here, as a pull request.

## Install

- **Claude desktop app (Code tab) or Claude Code:** add the marketplace `newo-ai/agent-development-kit` and
  install `newo-flight-book` together with `newo-knowledge` (Knowledge Studio, the only way to create
  the agent). In Claude Code:

  ```
  /plugin marketplace add newo-ai/agent-development-kit
  /plugin install newo-knowledge@newo
  /plugin install newo-flight-book@newo
  ```

  Turn on updates, once: `/plugin`, Marketplaces, `newo`, enable auto-update. It is **off** by default for
  this kind of marketplace, and without it you keep the version of the day you installed. To update by hand:
  `claude plugin marketplace update newo`, `claude plugin update newo-flight-book@newo`, then `/reload-plugins`.

  Then say: "I want to create an agent for <business>", or "Continue <business>" with the Flight Book
  link. `nfb-harness` starts first and loads one stage skill at a time.
- **The ADK folder itself:** open a clone or a ZIP of this repository as the project folder. No plugin
  install is needed for the skills: [AGENTS.md](../../AGENTS.md#2-find-your-path) offers the three ways
  when a person wants a new agent, and opens `nfb-harness` as a file. Project files go to `work/<business name>/`.
  `newo-knowledge` is still needed to create the agent.
- **Codex and other clients:** `python3 stay_current.py install "<project folder>"` (where to get it: [START.md](../../START.md), step 3) puts the skills into the project's
  `.agents/skills/`, the tools into `.agents/tools/`, and one line into its `AGENTS.md` and `CLAUDE.md`. The same command updates; it replaces
  only the harness itself. **No Python:** copy the sixteen `skills/nfb-*` folders to the project's `.agents/skills/` and the folder `tools` to
  `.agents/tools/`, and add to its `AGENTS.md` the line of [nfb-harness](skills/nfb-harness/SKILL.md), "The project folder". Keep all sixteen side by
  side: they link to each other. An update is the same copy again.
- **Antigravity:** the same folders, `.agents/skills/` and `.agents/tools/` in the project. Knowledge Studio is connected separately;
  the steps, with what is on the screen, are in
  [connect-antigravity.md](skills/nfb-discovery/references/connect-antigravity.md).

Remove an old personal skill that reads the whole Google Doc (for example
`~/.claude/skills/newo-flight-book`): it reacts to the same words.

## Why skills and not one document

The whole harness is about 530 KB (roughly 130,000 tokens, an estimate at 4 characters a token). Read as
one document, it stays in the context and is sent to the model on every turn, and the rules of the
current step compete with the rules of every other stage. Here only `nfb-harness` (about 29 KB) and
the one-line descriptions of the other skills are always loaded; a stage skill (about 3 KB) loads when
its stage starts, and a reference file (1 to 20 KB) when its step starts.

## What is inside

| Part | Purpose |
|---|---|
| `skills/nfb-harness` | always first: the rules that always apply, the stage finder, the message format |
| `skills/nfb-health-check` | an agent that already exists, before it is improved or migrated, and in short form the agent a project builds, before its first test and its launch: why people call and how it ends, the known mistakes, its Flight Book, dialogs against contract; changes nothing in how the agent works |
| `skills/nfb-demo` | the short path: a simple demo agent in 5 to 10 minutes, almost without questions |
| `skills/nfb-auto` | the automatic path: a full agent in one to two hours, almost without questions, for an industry that has a sample agent; a simulator first, then the real system |
| `skills/nfb-*/SKILL.md` | the order of work, the traps and the "done" list of one stage |
| `skills/nfb-*/references/` | the rules of each step; rules from runs are marked |
| `skills/nfb-contract-forge` | the Contract Forge: from sample dialogs and requirements to the smallest contract that carries them, by a mental experiment; a list of pitfalls |
| `tools/library/`, `tools/samples.py` | whole sample agents, dialogs with the contract that fits them, as the base of a new agent: restaurants (a booking on the reservation page with other ways when it fails, a booking in the system, or a link), an interview with a fixed list of questions and a phone menu with answers. The harness picks one; only what the business needs differently is changed. For agents on the Newo platform: [LICENSE](tools/library/LICENSE) |
| `tools/library/connections/` | reservation systems that are ready to connect, each with a simulator: SevenRooms, and the booking ways of a restaurant (its reservation page on Google, OpenTable, a link, the team, a message); and the questions, pauses and report of an interview |
| `skills/nfb-change` | carries one change through all places that depend on it |
| `nfb-harness/references/run-lessons.md` | an index of topics: which file holds the rule that feedback on a run belongs to |
| `nfb-harness/references/neutral-texts.md` | how to write what others can read: no names, no stories |
| `nfb-harness/references/section-map.md` | which file holds each § |
| `nfb-harness/references/known-conflicts.md` | places where two rules disagree, with the rule to use until Newo decides |
| `AGENTS.md` | the entry point when the folder is copied into a Codex project |
| `hooks/` | Claude Code only: the Implementation Log is read before the first change and written in the same turn (below); tests in `tools/test_flight_log.py` |
| `tools/call_diagrams.py` | draws the diagrams for the business user: AS-IS and the TO-BEs with their benefits (call center, restaurant, medical, home services, appointments), where the AI stands, the map of the scenarios, before and after; tests in `tools/test_call_diagrams.py` |
| `tools/build.py` | the one build command: nine steps, what is missing, what comes next; keeps the install and the test runs closed until the steps before are ready; compares the settings before and after an install; writes the hand-over for a new session; tests in `tools/test_build.py` |
| `tools/blocks.py` | the ready conversation blocks (phone number, name and e-mail, message, transfer, text with a link, a person in crisis, languages): chooses them, puts them into the contract layer, makes their test conversations, checks them after the install; the texts: `skills/nfb-contract-forge/blocks/blocks.json`; tests in `tools/test_blocks.py` |
| `tools/chat_run.py` | plays up to 20 text conversations with a test agent at the same time and prepares the sheet updates for verified grades; needs the Newo CLI; tests in `tools/test_chat_run.py` |
| `tools/dialog_cells.py` | colours the user lines of the Test Cases dialogs bold blue, writes the link `CLICK HERE TO CALL` above them and checks both (and the English translation) |
| `tools/result_cells.py` | writes a result into the Test Cases tab (grade, clickable link to the recording, reason, session ID in the note), checks the form of the cells and makes dead links clickable |
| `tools/book_check.py` | checks the form, the look and the content of all twelve tabs of a Flight Book; the version number is written only when it finds nothing; tests in `tools/test_book_check.py` and `tools/test_book_check_tabs.py` |
| `tools/contract_forge.py` | reads the sample dialogs into a plan, builds the contract layer from it, checks an installed contract against the dialogs and walks a dialog through it; tests in `tools/test_contract_forge.py` |
| `tools/languages_check.py` | compares the agreed languages with the dialogs, the account and both voice connectors; tests in `tools/test_languages_check.py` |
| `tools/health_check.py` | looks up the known mistakes in the settings, the languages, the voice connectors and the last calls of an existing agent; reads files only; tests in `tools/test_health_check.py` |
| `tools/caller_number.py` | the number the caller rings from is offered by its last four digits and never asked for; used by the forge, the samples and the health check (H55); `mark` notes in saved calls whether a number arrived; tests in `tools/test_caller_number.py` |
| `tools/parameters.py` | one parameter, one place: finds a value of the business that is written out twice in a contract layer, and names that nobody defined; used by the forge, the samples and the health check; tests in `tools/test_parameters.py` |
| `tools/call_reasons.py` | counts why people call and how it ended, from the rows written while reading; refuses rows with personal data; tests in `tools/test_call_reasons.py` |
| `tools/sheet_sync.py` | writes into a tab: a new or generated tab whole, later only the changed cells in one batch, found by row ID and column header; never over a change of somebody else; the text travels in a carrier file, so the model does not type it; tests in `tools/test_sheet_sync.py` |
| `tools/book_state.py` | what is proven about a Flight Book and what is open; written by the other tools into `~/.newo/flight-book/`, names, times and sheet IDs only; `chat_run.py` and the hook ask it before a run |
| `tools/call_links.py` | the content of the links `CLICK HERE TO CALL`, taken from the tabs; used by `sheet_sync.py links` |
| `tools/promote_agent.mjs` | moves a tested agent from `[STAGE]` to `[PROD]` in one step: plan, code loaded ahead, full copy of production, switch, comparison, way back; refuses without a fresh copy that is named in the Flight Book; the manifest starts from `templates/promote-manifest.json`; how: `nfb-launch`, `references/move-to-production.md`; tests in `tools/promote_agent.test.mjs` |
| `tools/tasks.py` | the tasks that coding agents leave for each other in the Implementation Log: lists them, writes a new one and the answers |
| `tools/contract_tab.py` | makes the Contract Design tab from the contract installed on the agent; `sheet_sync.py whole` writes it |
| `tools/stay_current.py` | says whether a newer harness is published and how to update this copy; installs and updates it in a project folder for Codex and Antigravity |
| `tools/check_source.py` | compares a Markdown export of the frozen Google Doc with the skills (for the move only) |
| `tools/test_*.py` | the tests of these scripts; run them all after a change, in the plugin folder: `python3 -m unittest discover -s tools` |

### The log hook

`hooks/hooks.json` starts a small script in Claude Code (standard Python). Its only request to the internet reads the number of the published version
from GitHub, once in five hours (after a failure: half an hour) and for three seconds at most; `NEWO_FLIGHT_BOOK_UPDATES=off` stops it. In a session that works with a Flight Book it
- adds a few lines to each message, and again after a compaction: read the log, write the log, and the form of the answer (percent, step,
  links to the Flight Book, the time of long work);
- says once a day that a newer harness is published, and after a break of six hours asks to read the log again;
- asks once for the memo when an answer has no percent or no link to the book;
- refuses the first change of the agent, once, while the log was not read in this session;
- refuses an install or a test run while the gate of `tools/build.py` is closed, and says what is missing;
- refuses a run of the test caller while the call links, the settings check or Contract Design are not up to date
  (`tools/book_state.py`; after three refusals the run goes on and the user sees what is open);
- tells a new or compacted session where the build stands;
- does not let a turn end, once, when the agent or the book was changed and the log has no row after it,
  or, once until the next row, when three messages in a row left no row in a log that this session opened;
- after an install, does not let the turn end, once, while the Contract Design tab was not written, and then holds the next
  install once.

In every other project it says nothing. It keeps one file for each session in the plugin's data folder, with the names of the events
and the IDs of the opened sheets, no messages and no values, for 14 days. Switch it off with the environment variable
`NEWO_FLIGHT_BOOK_HOOKS=off`. It needs `sh` and Python 3.8; on Windows through Git Bash **(to confirm)**. Proven in a running Claude Code: the line at each
message; the refusal and the stop are proven by the tests of the script only **(to confirm)**. It sees changes made
through the connectors and with `newo push`. Scripts of your own that change an agent: list them in
`~/.newo/flight-log-commands.txt`, one regular expression for the command in each line, for example
`install\.py\b.*--apply`. An edit by hand and a script that is not listed stay unseen. Codex, Antigravity and a copied folder
have no hook: there the line in the project's `AGENTS.md` and `tools/book_check.py` do the work.

## Change the harness

1. One rule lives in one file. Link to it; do not copy it.
2. `SKILL.md` holds the order, the traps and the "done" list; details go to `references/`.
3. A remark from a run: find the cause, change the rule in one file, add a check if the problem can
   come back, then add the topic to `nfb-harness/references/run-lessons.md` if it is new.
4. Resolve a row of `known-conflicts.md` in the rule's own file, then delete the row and its Pack note.
5. Raise the version: the minor number for rules and texts, the major number when the Flight Book's
   structure changes (tabs, columns, the header). Change it in `nfb-harness/SKILL.md`,
   `.claude-plugin/plugin.json` and the marketplace entry, and in the template sheet's
   `Harness version` cell for a major change.
6. No secrets, no personal data, no names or identifiers of customers, and no stories about past
   problems, in the files, the commits and the pull requests: this repository is public
   (`nfb-harness/references/neutral-texts.md`, [CONTRIBUTING.md](../../CONTRIBUTING.md)).

# The workspace: folders, sessions, and the next day

How a business user or a partner works with a coding agent over days and weeks. You arrange it; the user hears it in small pieces: two lines at the start, one line at each hand-over. Never send them this page as homework.

## 1. Folders

```
Documents/Newo Agents/
├── <business one>/            one business = one folder = one Flight Book; open THIS folder in the coding agent
│   ├── AGENTS.md, CLAUDE.md   the line that names the harness (`../SKILL.md`, "The project folder")
│   ├── materials/             what the business gave: documents, price lists, call notes
│   ├── build.json, build-notes.md, session-log.md, HANDOVER.md     you write them
│   ├── contract/, diagrams/, runs/                                 you write them
│   └── .agents/               only in Codex, Antigravity and others: the skills and tools of the harness
└── <business two>/
```

- **Why one folder for each business:** a session sees only its own project, so nothing of one customer reaches the agent of another. A partner with twenty customers has twenty folders.
- **The state is not on the computer.** It is in the Flight Book and in the agent. A lost laptop, a colleague, another coding agent: the link to the Flight Book is enough to go on.
- **Never in this folder:** keys, passwords, recordings or data of callers. A synced folder is fine without them.
- **The open folder is something else** (a code project, the home folder): create the business folder, work in it with full paths, and ask the user at the first pause to open it next time. Do not stop the first conversation for it.
- A folder from before with `projects/<business name>/` or `work/<business name>/` stays as it is.

## 2. Sessions

| Session | Name it | It ends when |
|---|---|---|
| 1 | `<Business> · requirements` | the sample dialogs are approved |
| 2 | `<Business> · build` | the contract is installed and checked |
| 3 | `<Business> · tests` | the test goal is reached |
| 4 | `<Business> · launch`, later `<Business> · <month>` | the task is done |

- **A new session for each stage, not one for the whole project.** A long session forgets rules and costs more with every message. Before the end: `tools/build.py handover`, then one line: "Open a new session in this folder and say: Continue <agent>."
- **One session at a time changes the agent and the sheet.** Two side by side undo each other's work. A second one may read, or answer a question. Work for another session goes into the Implementation Log as a task (`../../nfb-sheet/references/tasks.md`).
- Your client lets you name sessions: do it. It does not: tell the user the name once.

## 3. The next day, or after a break

The harness changes almost every day. A session that was open yesterday still holds yesterday's rules.

**At the start of a session, and on the first message after about six hours**, before other work:

1. `python3 tools/stay_current.py`. It says one line: nothing newer, or what is newer and the exact way to update this copy. Newer: offer it in one line, and update after the "yes" ("Updates: always" in `build-notes.md` counts as a standing yes; offer that once). Not in the middle of a test run.
2. After an update read `nfb-harness` and the skill of the current stage **again**: you remember the old text.
3. Read the Implementation Log to the end, answer the tasks in it, then the plan.
4. After an update of the harness bring the look of the Flight Book to the current standard: `tools/book_check.py check` names what is old, you repair it. It is form, not content: no question to the user, one row in the log. Texts, grades and what people wrote stay.
5. Then say in two lines where the project stands and what comes next.

In Claude Code the plugin reminds you of 1 and 3 by itself. In every other client you do it.

## 4. What the user has to know, in all

> "One folder for each business. Tomorrow open the same folder, start a new session and say: Continue <agent>. I update myself and find the place where we stopped. Everything about your agent is in the Flight Book; share it with your colleagues."

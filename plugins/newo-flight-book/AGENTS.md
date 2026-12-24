# Newo Flight Book Harness

This folder holds the process that takes a Newo voice agent from requirements to go-live. It is split into skills, one for each stage, so that you read only what the current step needs.

**To build a new Newo agent end to end, or to continue a project that has a Flight Book, load the skill `nfb-harness` first.** For one task on an existing agent without a Flight Book, the ADK delivery skills lead. `nfb-harness` holds the rules that always apply and the preflight of every session, finds the current stage and names the next skill. Do not start from a stage skill or from memory. In the harness, the platform is reached through the Knowledge Studio connector (the Newo MCP only to read the installed contract), never through repositories, scripts or keys.

| Skill | Use |
|---|---|
| `nfb-harness` | always first: rules, stage finder, message format |
| `nfb-sheet` | the Flight Book (Google Sheet) |
| `nfb-demo` | the short path: a demo agent in about ten minutes, instead of stages 1 to 5 |
| `nfb-discovery` | stage 1: website, materials, call reasons |
| `nfb-plan` | stage 2: levels and phases |
| `nfb-data` | stage 3: knowledge base, test users, mock |
| `nfb-design` | stage 4: requirements, sample dialogs, contract |
| `nfb-contract-forge` | step 4.3 and after every change of a dialog or requirement: from the sample dialogs to a checked contract |
| `nfb-build` | step 5.1: create, configure, check |
| `nfb-test` | steps 5.2-5.3: cases and runs |
| `nfb-debug` | step 5.4: find the cause and fix |
| `nfb-change` | any time the agent exists and a dialog, greeting, question or rule changes |
| `nfb-launch` | stage 6: hand-over and go-live |

Skills are in `skills/` — [skills/AGENTS.md](skills/AGENTS.md) maps the folders, the reference
files and the format rules. If your client does not load skills, open `skills/<skill>/SKILL.md`
as a file. On Codex and Antigravity the skill folders are copied side by side to
`.agents/skills/`.

## How to read

- One stage skill at a time. Open a reference only when its step starts, and read it in full.
- The state of a project is in its Flight Book and in `build-notes.md`, not in the chat. Start a new session for a new stage and continue from there.
- Put each agent's files in `projects/<business name>/`. Do not put secrets or callers' personal data in this folder.
- Remove an old personal skill that reads the whole Google Doc (for example
  `~/.claude/skills/newo-flight-book`): it reacts to the same words.

## tools/

Six Python scripts, standard library only (Python 3.8+). `contract_forge.py` turns sample
dialogs into a checked contract layer: its `check` prints RED (must be fixed before a test run)
and LOOK (yours to decide, with a reason); no test runs while a RED line stands. Run its suite
with `python3 tools/test_contract_forge.py` (unittest, invented dialogs only).
`contract_tab.py` copies setting names, never values. On Codex and Antigravity the tools are
copied to `.agents/tools/`.

## When you change the harness

- One rule lives in one file. Link to it; do not copy it.
- `SKILL.md` holds the order, the traps and the "done" list. Details go to `references/`.
- Feedback from a run goes in as `nfb-harness/references/run-lessons.md` describes.
- Keep the § numbers: they connect the files to each other and to the frozen Google Doc 2.1.
- The harness version is pinned in `skills/nfb-harness/SKILL.md` and the plugin version in
  `.claude-plugin/plugin.json`; check freshness against `.claude-plugin/marketplace.json` on
  GitHub `main`.

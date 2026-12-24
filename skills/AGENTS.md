# skills/ — one-task delivery procedures

One skill per delivery task, run by a coding assistant for a partner. [README.md](README.md) is
the index (stage → skill → artifact → trigger); this file holds the editing contract. The plugin
tree with its own loading discipline is
[../plugins/newo-flight-book/skills/](../plugins/newo-flight-book/skills/AGENTS.md).

## WHERE TO LOOK

| Need | Go to |
|---|---|
| Which skill for a task, what it produces | [README.md](README.md) |
| Change this repository itself (issue, pull request, learning) | [github-workflow](github-workflow/SKILL.md) — the only skill that does |
| The person is stuck, a step failed twice the same way | [get-unstuck](get-unstuck/SKILL.md) |
| Steps the person does by hand (connect the MCP, sign in, edit a scenario) | [../docs/sop/](../docs/sop/README.md) |

## CONVENTIONS

- The front matter is machine-checked by [../scripts/check.py](../scripts/check.py), run from
  the repository root before a pull request: `name` equals the folder name, lowercase words
  joined by hyphens, at most 64 characters; `description` is a one-line YAML scalar of at most
  1024 characters. The description is the routing contract — keep its "Use when" triggers exact.
- Every SKILL.md opens with a `Stage:` line (`01-discover` … `05-operate`, or any) linking into
  [../delivery/](../delivery/README.md); the stage page owns the steps, the skill adds how to
  run them.
- One `SKILL.md` per skill folder here, no `references/` subfolders — the supporting detail
  lives in [../delivery/](../delivery/README.md), [../docs/](../docs/AGENTS.md) and
  [../playbooks/](../playbooks/README.md).
- Where artifacts go (`work/<agent-name>/`, never this repository) and the prose-path versus
  Markdown-link path rules are in [README.md](README.md).

## ANTI-PATTERNS

- Drafts are never sent: `draft-support-request` and `draft-customer-comms` produce text for
  the person to send.
- A field the person did not answer stays `unknown` (or goes to "Open questions"), never a
  guess; commercial terms in a SOW stay `[PARTNER TO FILL]`.
- `write-acceptance-criteria`: never renumber agreed criteria — `AC-NNN` ids are stable across
  stages; cover every "must never" item.
- `export-docx`: never put the `.docx` into this repository.
- `github-workflow`: nothing reaches GitHub without the person's clear "yes", and
  `python3 scripts/check.py` runs first; no caller personal data in an issue.
- Transcripts and call notes stay where they are (`newo logs --session-id <id>`); do not copy
  names or numbers into files.

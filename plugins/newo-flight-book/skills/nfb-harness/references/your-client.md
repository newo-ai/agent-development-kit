# The user's coding agent: which model, and fewer permission questions

One line each at the start of a new project, in the welcome message or right after it. Advice, never a condition: the user decides, and you go on whatever they choose. Say it once; a second time only when one of the signs in section 3 appears.

## 1. The model

**The rule does not change, the names do.** Take the model that the maker of the user's client recommends for everyday agent work, or a stronger one, with the thinking level at Medium or higher. **Never the lightest and fastest one:** it loses the rules of a long process, skips checks and asks what it could find itself.

You know which client you run in. You do not always know which model: ask nothing, give the line. Open the client's page and take today's name from it. No internet: say the rule without a name.

| Client | Page | On 26.12.2026 | Not for this work |
|---|---|---|---|
| Claude Code, Claude desktop app | https://code.claude.com/docs/en/model-config | Opus | Haiku |
| Codex | https://learn.chatgpt.com/docs/models.md | GPT-6.2 Sol | GPT-6 Luna |
| Antigravity | https://antigravity.google/docs/models | Gemini Neon | Gemini Helium (the default on the free plans), Hydrogen |
| Another one | its own model page | the model for everyday agent work | the lightest one |

> "One tip: for this work choose <model> in the model menu, thinking Medium or higher. The lightest model forgets steps in a long project."

## 2. Permissions

Building an agent means hundreds of small steps. A client that asks about each one tires the user until they press "Allow" without reading, and then the question protects nobody. So advise the mode that lets routine steps run and still stops risky ones:

| Client | Mode | Where |
|---|---|---|
| Claude Code, Claude desktop app | **Auto**: routine steps run, a background check blocks the risky ones | desktop app: the mode menu under the message box; terminal: Shift+Tab ([page](https://code.claude.com/docs/en/permission-modes)). Not in the list: the company has switched it off, or the model does not have it; then "Always allow" for the two connectors below |
| Codex | **Auto** (work in the project folder, ask for the rest) | `/permissions` or the menu under the message box ([page](https://learn.chatgpt.com/docs/agent-approvals-security.md)) |
| Antigravity | **Auto**, with "always allow" for the two connectors below **(to confirm on a real project)** | the settings of the agent |

The two connectors of the harness: `newo-knowledge` and Google Sheets. Nothing else needs a standing permission.

- **Never advise a mode without any check** (bypass permissions, full access, Turbo). When the user chooses one, that is their decision; do not comment on it twice.
- **Never change the mode or a permission rule yourself**, and never ask the user to allow one blocked step: that rule stays (`how-to-ask.md`, "A blocked step is never a question").
- **Your own questions stay.** The client's mode replaces none of them: the creation "yes", money, a change to a live agent, a message to real people.

> "Second tip: switch the mode under the message box to Auto. Then you are not asked about every small step. I still ask you before anything that costs money or changes a working agent."

## 3. When to say it again

- The user complains about the many "Allow" questions, or answers them for minutes: section 2.
- You notice that you skipped a rule that you had read, or the user has to remind you of steps: section 1, in one plain line, and correct the mistake first.

# Scenarios

A **scenario** is what the agent does for a caller intent: book an appointment, take an order, a
price question, a complaint. Each industry ships with a default scenario set.

## Where scenarios live

| What | Where | Rule |
|---|---|---|
| Which scenario set is used | `project_attributes_scenario`: `Default Scenario` or `Custom Scenario` | Keep `Default Scenario` unless the account really has a custom workflow. |
| The scenario cards (intents, scenarios, procedures) | **Workflow Builder** in the Newo portal | Change them there by hand, or with `newo workflow` (CLI 5.7.0+, [below](#edit-a-scenario-through-the-cli)). |
| The cards' source text | `project_attributes_private_dynamic_workflow_builder_canvas` (JSON: `introduction`, `intent_types`, `scenarios`, `procedures`; each card has `idn`, `title`, `body`, `description`, `is_from_library`) | Read only. Read it, or `newo workflow show`, to quote or check a card. |
| What the agent runs | `project_attributes_private_dynamic_ami_template`, `project_attributes_private_dynamic_ami_compiled`, the `..._itm_*` intent lists | Rebuilt by the platform when a card is saved. Read only. Never quote them as a card's text. |
| The card library | `..._workflow_builder_canvas_library`, `..._canvas_library_custom` | System-managed. Read only. |

## How to change a scenario

1. First check whether a setting does it: transfer rules, booking settings, information the
   agent may send by SMS or email, explicit constraints. Most "scenario" requests are settings.
2. If not, change the scenario card: with `newo workflow`
   ([below](#edit-a-scenario-through-the-cli)), or by hand in the Workflow Builder
   ([SOP: edit a scenario](sop/edit-a-scenario.md)). Cards you edit yourself are kept when Newo
   updates the library; cards that come from the library are re-synced by updates.
3. In the Workflow Builder, a card save rebuilds what the agent runs on its own (a scenario in
   seconds, an intent in about 30 seconds). Wait about a minute, then test in a new
   conversation. `newo workflow` waits until the agent's instructions are rebuilt; test as in its
   steps. For an intent card, judge the change by the agent's behaviour in that conversation, not
   by searching the compiled intent lists: NAF rewrites them with a model.
4. To check what the agent really received, read the logs of the next conversation
   ([debugging](debugging/README.md)): the instructions it ran with appear in the logs of that
   session.

## Edit a scenario through the CLI

`newo workflow` (Newo CLI 5.7.0 or later) changes a card the way the Workflow Builder does.
Writing the canvas attribute directly doesn't reach the agent; a Builder save or `newo workflow`
is the reliable way to rebuild what the agent runs. (A NAF publish also recompiles unless
initialization is skipped, and it refreshes library cards.)

1. **The right tool.** Check `newo --version`: 5.7.0 or later. Older, or no CLI: the Workflow
   Builder by hand ([SOP: edit a scenario](sop/edit-a-scenario.md)). The Newo MCP has no card
   tools, so this is a CLI task. Prefer a session on the person's computer (the **Code** tab of
   the Claude desktop app with **Local**, or Claude Code); in a Cowork task the sign-in can
   finish with the pasted address ([setup check 2](setup-check.md#2-signed-in)).
2. **Read.** Check the account ([AGENTS.md](../AGENTS.md#4-how-you-reach-the-platform)).
   `newo workflow list` shows every card, marked library, `copy of <idn>`, or own.
   `newo workflow show <idn>` gives a card's title and text, to quote, and the cards that mention
   it.
3. **Ask first, and say it is live.** No publish holds the change: it reaches callers within a
   minute ([AGENTS.md, rules 1 and 8](../AGENTS.md#3-rules-always)). Ask: "This changes your live
   agent now: <card>, old text → new text. Yes?" For a library card, also say that the copy no
   longer gets Newo library updates. After the "yes", run the command with `--yes`.
4. **Change it.** Your own card or a copy:
   `newo workflow edit <idn> --body-file <path>` (or `--title <text>`). A library card is read-only:
   `newo workflow clone <library-idn> --body-file <path>` makes an editable copy with the new text,
   as "Clone this library item" does in the Builder. Each command saves the canvas to
   `.newo/<customer>/workflow-backups/` (it prints the path) and waits until the agent's
   instructions are rebuilt (120 seconds by default; an intent takes about 30 seconds, because
   the working-hours and non-working-hours intent lists are rebuilt too).
5. **Exit code 1** has two kinds:
   - **A timeout:** with `--json`, read `applied` and `compiled`. Applied but not compiled: don't
     run `edit` again. Check the card with `newo workflow show <idn>` and the External Event IDs
     it printed with `newo logs --event-id <id>`, then follow
     [get-unstuck](../skills/get-unstuck/SKILL.md).
   - **A usage error** (`USAGE_ERROR`: a library card passed to `edit`, a missing flag, no
     `--yes`, an edit that changes nothing): fix the command and run it again. Only this kind is
     run again.
6. **Test** in a practice chat, in a new conversation, against the criterion. For an intent card,
   judge by the agent's behaviour there, not by searching the compiled intent lists: NAF
   rewrites them with a model. On an account with native voice, also test with a call
   **(to confirm: native voice after a CLI change)**. If the CLI warned that other cards still
   mention the library card, tell the person: native voice can add the library card back next
   to the copy.
7. **Undo** is a live change too, with its own "yes". A copy: `newo workflow revert <copy-idn>`
   removes it and puts the library card back. Your own card: `newo workflow edit` back to the old
   text, from `show` before the change or the backup the CLI printed.

## When the owner should not hear about scenarios

Owners think in outcomes: "it should take reservations", "it should not give prices". Talk about
that. Do not bring up scenarios, the Workflow Builder or skills unless the owner asks or
the standard setup cannot do what they want.

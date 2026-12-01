# Scenarios

A **scenario** is what the agent does for a caller intent: book an appointment, take an order, a
price question, a complaint. Each industry ships with a default scenario set.

## Where scenarios live

| What | Where | Rule |
|---|---|---|
| Which scenario set is used | `project_attributes_scenario`: `Default Scenario` or `Custom Scenario` | Keep `Default Scenario` unless the account really has a custom workflow. |
| The scenario cards (intents, scenarios, procedures) | **Workflow Builder** in the Newo portal | Change them there by hand, or through the CLI with the steps below. |
| The cards' source text | `project_attributes_private_dynamic_workflow_builder_canvas` (JSON: `introduction`, `intent_types`, `scenarios`, `procedures`; each card has `idn`, `title`, `body`, `description`, `is_from_library`) | Read it to quote or check a card. Write it only with the [CLI steps](#edit-a-scenario-through-the-cli), together with the two below. |
| What the agent runs | `project_attributes_private_dynamic_ami_template`, then `project_attributes_private_dynamic_ami_compiled` | Compiled from the canvas. The agent runs `..._ami_compiled`. Never quote it as a card's text. Never write it alone: only with the canvas, in the [CLI steps](#edit-a-scenario-through-the-cli). |
| The card library | `..._workflow_builder_canvas_library`, `..._canvas_library_custom` | System-managed. Read only. |

## How to change a scenario

1. First check whether a setting does it: transfer rules, booking settings, information the
   agent may send by SMS or email, explicit constraints. Most "scenario" requests are settings.
2. If not, change the scenario card: through the CLI
   ([below](#edit-a-scenario-through-the-cli)), or by hand in the Workflow Builder
   ([SOP: edit a scenario](sop/edit-a-scenario.md)). Cards you edit yourself are kept when Newo
   updates the library; cards that come from the library are re-synced by updates.
3. In the Workflow Builder, publish the `naf` project, wait 2 to 5 minutes, and test the intent
   with a new conversation. The CLI steps write what the agent runs directly and end with their
   own test.
4. To check what the agent really received, read the logs of the next conversation
   ([debugging](debugging/README.md)): the instructions it ran with appear in the logs of that
   session.

## Edit a scenario through the CLI

The canvas is the source; the agent runs `..._ami_compiled`. The platform compiles the canvas into
`..._ami_template` and `..._ami_compiled` only on a Workflow Builder save or a NAF publish;
`newo publish` of a project version is not the trigger. A rebuild also replaces every card with
`is_from_library: true` by its library copy.

A write to the canvas alone does not change what the agent runs: tested on 2026-12-01 on a test
account, the canvas held the new text, and `..._ami_template` and `..._ami_compiled` were
unchanged 9 seconds and again almost 3 minutes later. So these steps write all three attributes.
`newo update-attribute <attr> --file <path>` sends the whole value; read with
`newo pull-attributes`.

1. **Account and backup.** Check the account ([AGENTS.md](../AGENTS.md#4-how-you-reach-the-platform)),
   run `newo pull-attributes`, and save the canvas, `..._ami_template` and `..._ami_compiled` to
   `work/<agent>/backups/<date>-scenarios/`.
2. **Custom cards only** (`is_from_library: false`). A library card: the partner edits it once in
   the Workflow Builder, which makes it a custom copy; or the whole change goes through the
   Builder ([SOP: edit a scenario](sop/edit-a-scenario.md)).
3. **Ask once, and say it is live.** There is no publish to hold the change: it reaches callers
   the moment it is written ([AGENTS.md, rule 8](../AGENTS.md#3-rules-always)). Ask: "This
   changes your live agent now: <card>, old text → new text. Yes?" One "yes" covers the three
   writes.
4. **Find the text.** Change the same text in the canvas, `..._ami_template` and
   `..._ami_compiled`, and only if the old text appears exactly once in each. Otherwise stop and
   use the Workflow Builder.
5. **Write and read back.** Write each with `newo update-attribute <attr> --file <path>`. Run
   `newo pull-attributes` again and compare with the backup: only that text changed.
6. **Test** in a practice chat, in a fresh conversation, against the criterion.
7. **Anything wrong:** write all three back from the backup, and tell the person.
8. **Tell the person** the change lasts through the next Workflow Builder save or NAF publish,
   because the canvas holds it; a library card would not. After the next Builder save, pull
   again and check that `..._ami_compiled` still holds the new text **(to confirm: the compiler
   inserts card text unchanged)**.

Never write `..._ami_compiled` alone: the next compile replaces it from the canvas.

## When the owner should not hear about scenarios

Owners think in outcomes: "it should take reservations", "it should not give prices". Talk about
that. Do not bring up scenarios, the Workflow Builder or skills unless the owner asks or
the standard setup cannot do what they want.

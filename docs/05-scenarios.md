# Scenarios

A **scenario** is what the agent does for a caller intent: book an appointment, take an order, a
price question, a complaint. Each industry ships with a default scenario set.

## Where scenarios live

| What | Where | Rule |
|---|---|---|
| Which scenario set is used | `project_attributes_scenario`: `Default Scenario` or `Custom Scenario` | Keep `Default Scenario` unless the account really has a custom workflow. |
| The scenario cards (intents, scenarios, procedures) | **Workflow Builder** in the Newo portal | Change them there. |
| The cards' source text | `project_attributes_private_dynamic_workflow_builder_canvas` | **System-managed.** Read it to quote or check a card. Never write it through the API or the CLI ([why](#why-not-edit-the-canvas-directly)). |
| What the agent runs | `project_attributes_private_dynamic_ami_template`, then `project_attributes_private_dynamic_ami_compiled` | Compiled from the canvas by the platform. The agent runs `..._ami_compiled`. Never edit, never quote as a card's text. |

## How to change a scenario

1. First check whether a setting does it: transfer rules, booking settings, information the
   agent may send by SMS or email, explicit constraints. Most "scenario" requests are settings.
2. If not, change the scenario card in the Workflow Builder. Cards you edit yourself are kept
   when Newo updates the library; cards that come from the library are re-synced by updates.
3. Publish the `naf` project, wait 2 to 5 minutes, and test the intent with a new conversation.
4. To check what the agent really received, read the logs of the next conversation
   ([debugging](debugging/README.md)): the instructions it ran with appear in the logs of that
   session.

## Why not edit the canvas directly

The canvas is the source; the agent runs the compiled versions. A write to the canvas attribute
(`newo update-attribute` with the canvas file) changes the canvas but not what the agent runs:

- Tested on 2026-12-01 on a test account: after the CLI write, the canvas held the new text, and
  `..._ami_template` and `..._ami_compiled` were unchanged 9 seconds and again almost 3 minutes
  later. The canvas was then put back.
- The CLI has no command that compiles only the canvas. `newo publish` publishes the whole NAF
  project version, a much larger change **(to confirm: whether it compiles a canvas written
  through the CLI)**.
- Until a compile, the Workflow Builder shows text the agent does not run, and the next compile
  makes it live without anyone deciding to.

So edit scenarios in the Workflow Builder, as in
[SOP: edit a scenario](sop/edit-a-scenario.md).

## When the owner should not hear about scenarios

Owners think in outcomes: "it should take reservations", "it should not give prices". Talk about
that. Do not bring up scenarios, the Workflow Builder, Vibe mode or skills unless the owner asks or
the standard setup cannot do what they want.

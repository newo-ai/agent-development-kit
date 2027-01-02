---
name: plan-tests
description: Build a prioritized test plan (P0-P3) for one agent from the ADK test library of its industry, the agent's acceptance criteria and what is active on its Workflow Builder canvas, with a runner for each item (sandbox chat, phone call, other system). Use after the static check, or when a partner asks "make a test plan", "what should we test", "which tests apply to this agent".
---

# Plan the tests

Stage: [03-test](../../delivery/03-test/README.md). Produces `work/<agent>/testing/test-plan.yaml`
([format](../../test-library/schema/case-format.md#test-plan-testingtest-planyaml-format-adk-test-plan1)).
Nothing on the platform changes.

## Before you start

- `work/<agent>/testing/agent-profile.json` exists: run
  [run-static-checks](../run-static-checks/SKILL.md) first. Without it the plan takes every group
  of the industry and cannot tell which scenarios are active.
- `work/<agent>/acceptance-criteria.yaml` exists if the agent went through discovery
  ([write-acceptance-criteria](../write-acceptance-criteria/SKILL.md)). Without it the plan has
  library cases only: say so.
- Cases for the agent's own custom scenarios go in `work/<agent>/testing/custom-cases/*.yaml` in
  the [case format](../../test-library/schema/case-format.md). Write them from the scenario card
  for anything the library does not cover (a custom intake, a special transfer rule); show them
  first.

## 1. Build the plan

```bash
python scripts/testing/build_test_plan.py --agent-dir work/<agent>
```

Options: `--industry <folder>` when the profile's industry is wrong; `--channels chat` or
`--channels phone` when only one is in scope; `--include-group <id>` / `--exclude-group <id>` to
override the automatic choice of groups.

How the plan decides:

- **Groups.** Required groups of the industry always; optional groups (a booking variant, an
  integration) only when a matching scenario is on the agent's canvas. Each group in the plan
  says why it is in or out.
- **Priority.** P0 must pass before the customer tests: smoke cases of required groups,
  critical-path cases and `critical` criteria. P1: other smoke cases, `important` criteria. P2:
  regression cases and other criteria. P3: low-priority cases.
- **Runner.** Library and custom cases get `sandbox` for what a chat shows (the assistant runs
  it) or `call` for voice, transfer, silence, interruptions, caller ID. Criterion checks of type
  `system` get `system`: a person looks in the other system. A library case that books or sends
  something still passes only when its "Check after the call" items hold (logs, the other
  system), not on the agent's words. Call items carry `assessor: planned`: Assessor will run
  them later; for now a person calls.
- **When.** `[WH]` / `[NWH]` cases run inside / outside working hours.
- **Real actions.** Criteria and custom cases default to `action_real: true`. Set
  `action_real: false` on a criterion or custom case only after deciding it cannot act for real.

## 2. Review it with the person

Show the summary the script prints (items by priority and runner, the estimate) and the groups
left out. Ask about anything that looks wrong: a group left out that the customer uses, a
channel not in scope. Re-run with the options above. Fill the `[placeholders]` the plan lists
from the agent's settings when you run each case, not in the plan file.

## Next

[run-tests](../run-tests/SKILL.md).

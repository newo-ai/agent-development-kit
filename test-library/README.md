# Test library

Standard and edge-case test cases for Newo agents, one folder per industry. The test plan of an
agent is built from these cases, from the agent's own acceptance criteria and from what is
active on the agent ([plan-tests](../skills/plan-tests/SKILL.md)).

The cases describe the **stock** Workflow Builder library of each industry: what an agent
without custom changes must do. They hold no agent names, business names, phone numbers,
account IDNs or links. Values that differ per agent are `[placeholders]`: replace them with the
values of the agent under test.

## Layout

```
test-library/
├── README.md
├── schema/                    # formats: a case, labels, the plan, the results, the findings
└── industries/
    └── <industry>/            # beauty, catering, cleaning, dental, general, home_service,
        ├── industry.yaml      # hospitality, restaurant, sales
        ├── cross-industry/    # cases every agent gets (group CMN)
        └── <group>/           # one folder per scenario group, one YAML file per case
```

`industry.yaml` lists the groups, whether each is required for every agent of the industry,
how to run the cases (attributes to note, when to call) and the placeholders used.

| Industry | Cases | | Industry | Cases |
|---|---|---|---|---|
| beauty | 59 | | home_service | 45 |
| catering | 45 | | hospitality | 43 |
| cleaning | 44 | | restaurant | 79 |
| dental | 70 | | sales | 40 |
| general | 74 | | **total** | **499** |

The agent's industry comes from the attribute `project_business_industry`
([static check](../skills/run-static-checks/SKILL.md) reads it). An agent with no matching
folder uses `general`.

## A case

```yaml
id: DNT-S0-01
title: '[WH] Greeting and open question when the caller gives no reason'
labels: [base, smoke, hours-working]
priority: high
severity: normal
group: S0
preconditions: ...
steps:
- n: 1
  action: 'Caller: (Call and stay silent after the greeting)'
  expected: 'Agent greets ... and asks: "Would you like to schedule an appointment, ...?"'
```

The full format: [schema/case-format.md](schema/case-format.md). Labels:
[schema/labels.yaml](schema/labels.yaml).

- `[WH]` / `[NWH]` in a title: run inside / outside the business's working hours, in the
  business's time zone.
- A quoted agent phrase is a library code-phrase: the agent says it word for word (or its
  translation). "Something like" allows a paraphrase.
- A step marks `Transfer? ...` only where a transfer is expected or possible. No mark: the
  conversation must not be transferred at that step.

## How it is used

```
Newo Customer MCP ─► snapshot/ ─► static_check.py ─► agent-profile.json, static-findings.json
                                                   │
test-library/industries/<ind>/ ──┐                 ▼
acceptance-criteria.yaml ────────┼────────► build_test_plan.py ─► test-plan.yaml (P0-P3)
testing/custom-cases/*.yaml ─────┘                                     │
                                                                       ▼
                                   run_tests.py (sandbox) / calls by hand / Assessor (later)
                                                                       │
                                                                       ▼
                                          render_report.py ─► report.html, report.md
```

The scripts are in [scripts/testing/](../scripts/testing/); the skills that run them:
[run-static-checks](../skills/run-static-checks/SKILL.md),
[plan-tests](../skills/plan-tests/SKILL.md), [run-tests](../skills/run-tests/SKILL.md).

## Cases of one agent

Cases for a custom scenario of one agent do not belong here. Put them in the agent's folder,
`work/<agent>/testing/custom-cases/*.yaml`, in the same format; the test plan picks them up.

## Changing the library

The library is generated from Newo's internal test library by
`scripts/testing/sync_test_library.py`, which removes agent names, business names, phone
numbers, IDNs, links, ticket numbers and internal tool names, and fails if any is left. Do not
edit the YAML by hand: a correction goes as an issue
([github-workflow](../skills/github-workflow/SKILL.md)) and is made at the source, then synced.
Never add a real business, caller or phone number: fictional numbers are `555-01xx`, e-mails are
`@example.com`.

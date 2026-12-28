# Delivering an agent: from requirements to production

Use this when a partner delivers an agent **for a customer** and wants a repeatable process: what
to agree first, how to build, how to prove it works, how to go live, and how to keep it healthy.

A business owner who only wants to adjust their own agent does not need the whole process. Go
straight to [docs/03-configure-and-customize.md](../docs/03-configure-and-customize.md) or to the
[playbooks](../playbooks/README.md).

## The stages

| Stage | Done when | It produces |
|---|---|---|
| Setup | the assistant can read the account: the Newo Customer MCP by default, the Newo CLI when a task needs it | nothing to keep. See [README.md, "Set up"](../README.md#set-up): for the CLI, the agent's folder in `work/` with its `.env`; do not run `newo init` there |
| [01-discover](01-discover/README.md) | the customer agreed on what the agent must do, in statements that can be tested | `requirements.md`, `acceptance-criteria.yaml`, `sow.md`; optional `feasibility.md`, `project-plan.md` |
| [02-build](02-build/README.md) | the agent is configured, passes the health check, and answers the critical cases in a sandbox chat | `build-notes.md` |
| [03-test](03-test/README.md) | every acceptance criterion has a check, and every critical one passes | test scenarios, `test-report.md` |
| [04-launch](04-launch/README.md) | the customer accepted the agent, and it answers real callers | `go-live-checklist.md`, `uat-report.yaml`, `customer-signoff.md` |
| [05-operate](05-operate/README.md) | calls are reviewed, issues are fixed and do not come back | `weekly-review.md` |

Each stage page says what to do, links to the pages and the [playbooks](../playbooks/README.md)
of this repository that explain how, and has templates for what it produces. A playbook is one
task on one agent, step by step; a stage says when to run it and what must be true after it.

Every stage, 01-discover to 05-operate, has skills that run its steps: see [skills/](../skills/README.md).

## How to use the stages

1. **Find the stage you are in.** Ask the person, or look at what already exists: is there a list
   of acceptance criteria? Is the agent taking real calls? Start from the first stage that is not
   done.
2. **Do not skip the criteria.** Stages 02 to 05 all work from `acceptance-criteria.yaml`. If an
   agent was built without one, write it before you test (01-discover, step 3).
3. **Finish a stage before the next one.** Each page has a "Done when" list. If something on it is
   not true, say so to the person and let them decide.

## Next options

At the end of a delivery step or a task, end with **Next:** and the 3 or 4 options for the stage
the person is in ([AGENTS.md, rule 13](../AGENTS.md#3-rules-always)). Leave out an option that is
already done. [get-unstuck](../skills/get-unstuck/SKILL.md) is the exception: it gives one step.

| Stage | Next: |
|---|---|
| 00 Setup | 1. Run the [setup check](../docs/setup-check.md) · 2. Start discovery ([gather-requirements](../skills/gather-requirements/SKILL.md)) · 3. Change my own agent, no delivery ([AGENTS.md, section 2](../AGENTS.md#2-find-your-path)) · 4. I'm stuck ([get-unstuck](../skills/get-unstuck/SKILL.md)) |
| 01 Discover | 1. Write the acceptance criteria ([write-acceptance-criteria](../skills/write-acceptance-criteria/SKILL.md)) · 2. Check feasibility ([check-feasibility](../skills/check-feasibility/SKILL.md)) · 3. Write the SOW ([draft-sow](../skills/draft-sow/SKILL.md)) · 4. Check the discovery gate ([check-discovery-gate](../skills/check-discovery-gate/SKILL.md)) |
| 02 Build | 1. Build the agent ([build-agent](../skills/build-agent/SKILL.md)) · 2. Connect a system ([connect-integration](../skills/connect-integration/SKILL.md)) · 3. Run the [health check](../docs/07-health-check.md) · 4. Start testing ([run-tests](../skills/run-tests/SKILL.md)) |
| 03 Test | 1. Run the tests ([run-tests](../skills/run-tests/SKILL.md)) · 2. Fix what failed, then rerun all tests · 3. Send the customer a status email ([draft-customer-comms](../skills/draft-customer-comms/SKILL.md)) · 4. Start UAT ([run-uat](../skills/run-uat/SKILL.md)) |
| 04 Launch | 1. Run UAT ([run-uat](../skills/run-uat/SKILL.md)) · 2. Prepare go-live ([prepare-go-live](../skills/prepare-go-live/SKILL.md)) · 3. Get sign-off ([collect-signoff](../skills/collect-signoff/SKILL.md)) · 4. Email the customer ([draft-customer-comms](../skills/draft-customer-comms/SKILL.md)) |
| 05 Operate | Read [05-operate](05-operate/README.md) and take the options for where the work is. Otherwise: 1. The week's numbers ([agent-session-audit](../skills/agent-session-audit/SKILL.md)) · 2. Why conversations went wrong ([review-agent](../skills/review-agent/SKILL.md)) · 3. Fix one issue ([fix-issue](../skills/fix-issue/SKILL.md)), or run the [health check](../docs/07-health-check.md) · 4. I'm stuck ([get-unstuck](../skills/get-unstuck/SKILL.md)) |

## Where the files go

The files a stage produces belong to the partner, not to this repository.

- Keep them in the partner's own private folder or repository, next to the agent's files, for
  example `work/<agent-name>/`. Copy the templates from the stage folders there.
- They hold business details. **Never** commit them to this repository, and never put callers'
  personal data, API keys or passwords into them. The rules in [AGENTS.md](../AGENTS.md) apply to
  every stage.

## Status (November 2026)

This is the first version of the delivery process. The steps link to what the platform and the
Newo CLI can do today. It will grow from real deliveries: if a step was wrong, missing or
unclear, propose a fix or a learning ([CONTRIBUTING.md](../CONTRIBUTING.md)).

---
name: run-static-checks
description: Check an agent's configuration, read through the Newo Customer MCP into a snapshot, without calling the agent - contradictions, empty required settings, transfer loops, broken Workflow Builder links, test mode left on - and against the agent's requirements and acceptance criteria. Read-only. Use before the test plan, before UAT or go-live, or when a partner asks "check the configuration", "static test", "validate the configuration", "is the setup consistent with the SOW".
---

# Check the configuration (static test)

Stage: [03-test](../../delivery/03-test/README.md), before any conversation is run; also useful
at the end of [02-build](../../delivery/02-build/README.md). Read-only: nothing on the platform
changes. Produces `work/<agent>/testing/agent-profile.json` and
`work/<agent>/testing/static-findings.json` ([formats](../../test-library/schema/case-format.md)).

## 1. Take a snapshot through the MCP

Read the agent through the Newo Customer MCP and save what you read into
`work/<agent>/testing/snapshot/`, step by step as in
[snapshot-format.md](../../test-library/schema/snapshot-format.md): the account check with
`get_customers` (say the name and IDN back, get a "yes"), every setting with
`search_customer_attributes` (secret-like values masked as `"<set>"`), whole values with
`get_customer_attribute` where the checks need them, the Workflow Builder canvas, the projects
(`list_projects`, `read_project_version_files`) **(to confirm)** and the knowledge topic counts.

Masking by IDN is the minimum. Also replace any value visibly holding a credential with `"<set>"`:
a key or token inside a URL, a JSON config with key, token or password fields, or a bearer header.
Apply the same masking to canvas values before saving `canvas.json`. Reports may show canvas card
titles, so shorten any title holding personal data before saving it. The snapshot and
`agent-profile.json` are private and stay in `work/` only.

Only reads: nothing on the platform changes. The snapshot stays in `work/`, which git ignores.
Never print a setting's value in the chat, attach the snapshot to an issue or send it anywhere.

## 2. Run the rule checks

```bash
python scripts/testing/static_check.py --snapshot work/<agent>/testing/snapshot --out work/<agent>/testing
```

Exit code: 0 no critical finding, 1 at least one critical finding, 2 the snapshot could not be
read (the message says why: a missing file, invalid JSON, or a secret that is not masked; mask it
and run again).

What the rules look for (severity in brackets):

- test mode on for the whole account (major; ask whether real callers already reach the account,
  and if they do, tell the person at once: [AGENTS.md, rule 10](../../AGENTS.md#3-rules-always));
- a transfer number that is the agent's own number (critical, a loop), transfer on without a
  number, without criteria, or with one working-hours period only;
- empty business name, time zone, working hours or language; an unknown time zone;
- `[placeholders]` left in settings the agent says to callers;
- a scenario that sends a link while the link setting is empty, or a link without `https`;
- no knowledge;
- Workflow Builder canvas: a link to a card that does not exist (critical), duplicate links,
  cards nothing leads to, duplicate titles, intents with no target;
- projects with automatic updates off, custom projects (worth a look at code);
- settings saved cut short (read them whole if a check depends on them);
- an industry with no folder in the test library.

The script prints IDNs and counts, never values. `agent-profile.json` keeps a few setting values
(the industry value, language names and booking type) and canvas card titles for the test plan.
It stays in `work/` like the snapshot. Findings name canvas cards by title. The scripts
refuse an output folder elsewhere in the repository. Neither do you print values: when a finding needs a value
(which number is the loop), read it only to judge, and write "the escalation phone equals the
agent's own number", not the number.

## 3. Review against the requirements

The rules cannot know what the customer asked for. Read the configuration the script inventoried
(settings by IDN, canvas card titles and bodies) against `requirements.md`,
`sow.md` and `acceptance-criteria.yaml`. The snapshot holds topic counts only. Read the knowledge
topics needed for this review with `list_knowledge_base_topics` / `search_knowledge_base_topics`
(MCP; **to confirm**), or mark comparisons requiring them as not checked. Look for:

- a requirement or criterion that nothing in the configuration delivers (no setting, card,
  knowledge or tool);
- contradictions: working hours in the settings differ from the hours in the knowledge or the
  greeting; a transfer promised in the SOW but switched off; a service the agent books that the
  business does not offer; two cards that give different answers to the same question;
- languages, channels or integrations in scope but not configured;
- a criterion that depends on another system with no test account named in `build-notes.md`.

Add each one to `static-findings.json` with `"source": "review"`, an id `R-001`..., a severity
(`critical` when a critical criterion cannot pass, `major` for an important one, else `minor`),
`where` (IDNs or file names, no values) and `fix`. Show the list to the person before you write
it.

## 4. Tell the person

Say in plain words: how many findings by severity, the critical ones one by one with what to do,
and that nothing was changed. Fixes go through [build-agent](../build-agent/SKILL.md) or
[adjust-scenarios](../adjust-scenarios/SKILL.md) with the person's "yes"; after a fix, take the
changed parts of the snapshot again and re-run this check.

## Next

[plan-tests](../plan-tests/SKILL.md). The findings also appear in the run report.

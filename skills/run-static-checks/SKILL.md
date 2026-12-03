---
name: run-static-checks
description: Check an agent's exported configuration (a newo export ZIP or a newo pull folder) without calling it - contradictions, empty required settings, transfer loops, broken Workflow Builder links, test mode left on - and against the agent's requirements and acceptance criteria. Read-only. Use before the test plan, before UAT or go-live, or when a partner asks "check the configuration", "static test", "validate the export", "is the setup consistent with the SOW".
---

# Check the configuration (static test)

Stage: [03-test](../../delivery/03-test/README.md), before any conversation is run; also useful
at the end of [02-build](../../delivery/02-build/README.md). Read-only: nothing on the platform
changes. Produces `work/<agent>/testing/agent-profile.json` and
`work/<agent>/testing/static-findings.json` ([formats](../../test-library/schema/case-format.md)).

## 1. Get the configuration

Work in the agent's folder `work/<agent>/` on the CLI path ([setup check](../../docs/setup-check.md);
`newo profile` names the account: say it back and get a "yes").

- **Export ZIP** (preferred, it holds the whole account):
  `newo export --output work/<agent>/exports/<agent>-export.zip`
- **Or** the folder of `newo pull` that is already there.

The export holds attribute values, including keys and passwords. It stays in `work/`, which git
ignores. Never print it, open it in a chat, attach it to an issue or send it anywhere. The script
unpacks it into a temporary folder and deletes it afterwards.

## 2. Run the rule checks

```bash
python scripts/testing/static_check.py --export work/<agent>/exports/<agent>-export.zip --out work/<agent>/testing
```

Add `--lint` to also run `newo lint` on custom project code. Exit code: 0 no critical finding,
1 at least one critical finding, 2 the export could not be read.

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
- projects with automatic updates off, custom projects (worth a look at code), lint errors;
- an industry with no folder in the test library.

The script prints IDNs and counts, never values. `agent-profile.json` also keeps canvas card
titles and the industry value, for the test plan: it stays in `work/`, like the rest. The scripts
refuse an output folder elsewhere in the repository. Neither do you print values: when a finding needs a value
(which number is the loop), read it only to judge, and write "the escalation phone equals the
agent's own number", not the number.

## 3. Review against the requirements

The rules cannot know what the customer asked for. Read the configuration the script inventoried
(settings by IDN, canvas card titles and bodies, knowledge file names) against `requirements.md`,
`sow.md` and `acceptance-criteria.yaml`, and look for:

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
[adjust-scenarios](../adjust-scenarios/SKILL.md) with the person's "yes"; after a fix, export
again and re-run this check.

## Next

[plan-tests](../plan-tests/SKILL.md). The findings also appear in the run report.

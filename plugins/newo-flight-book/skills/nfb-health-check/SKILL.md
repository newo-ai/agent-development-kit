---
name: nfb-health-check
description: Health check of a Newo agent that already exists. Looks up the known mistakes of earlier agents (words before every tool, orders of silence, gates, session timings, languages on the voice connectors, greeting copies, transfers, promises without an action, the last calls) in what is installed now, and gives the user a short ranked list with a fix for each. Use when the user asks to check, audit or review an existing agent, when an agent was built some days ago and not updated since, before a hand-over or launch, and when an old project is opened again. It only reads; every fix needs its own yes.
---

# Health check: does this agent have a mistake we already know?

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

An agent is as good as the harness on the day it was built. This check takes what was learned since, from the contract, the sample dialogs and the debugging of other agents, and looks it up in **this** agent. It takes about ten minutes, writes nothing and calls nobody.

## Steps

1. **Which agent?** Name, organization, IDN, and whether real people call it (`../nfb-harness/references/which-agent.md`). Never check another business's agent. On a live agent you read settings, connectors and the install report; its conversations only when the user asked for that.
2. **Read into a private folder**, not into the chat: all settings, the four contract values, the named settings of both voice connectors, the list of connectors, and the last ten calls and chats. Which reads: the head of `../../tools/health_check.py`. Conversations hold personal data: they stay on this computer and are deleted after the check.
3. **Run the tool:** `python3 <plugin folder>/tools/health_check.py settings.json --connectors connectors.json --calls calls/*.json`. It answers points H1 to H19.
4. **Do the rest by reading:** points H20 to H27 of `references/checkpoints.md`. With a Flight Book also its own checks (H25).
5. **Prove every hit before you report it.** Look at the setting, the text or the call itself. A counter of a list is no proof, and neither is "the agent is old". A hit that you could not prove is a question, not a finding.
6. **Report** (below). Then stop: the user decides.
7. **After a "yes":** the fix goes by `../nfb-change/SKILL.md` and, for something a newer template brings, `../nfb-change/references/old-agent-update.md`: first on a test copy, with the way back saved. Then H28, and the same tool once more.

## What you may call a mistake

- **A mistake:** callers get something wrong, wait in silence, hear something that is not true, or the business does not get what it was promised. Offer the fix.
- **A newer standard:** the agent works, and new agents do it differently (another voice, another order of questions). Name it once, as an option. It is not applied to a running agent by itself.
- **A mistake of the template** and not of this agent: `../nfb-debug/references/mine-or-the-template.md`. No patch in this account; one line to Newo.

## The report

At most one screen, in the user's language, no internal names, the worst first:

> **Health check of <agent>, <IDN>, <phone>.** 24 of 27 points are fine.
> 1. **Callers wait in silence while the agent looks up the account** (seen in 3 of 10 calls, 9 seconds). Fix: it says what it is looking for. Risk: low. _I recommend it._
> 2. ...
> **Not checked:** <point>, because <reason>.

- Three to seven rows. The rest goes into the project folder as `health-<date>.md`, and with a Flight Book the mistakes into the Defects tab and one line into the Implementation Log.
- For each row: what the caller notices, how often it was seen, the fix, the risk, your recommendation. "RED" and "LOOK" are words of the tool, not of the report.
- One question at the end: which of them to fix, with "the first <n>" as the recommended answer.

## Done when

- [ ] Every point is fine, a finding, or "not checked" with its reason.
- [ ] Every finding was seen in the agent itself.
- [ ] Nothing was written to the agent, and nobody was called.
- [ ] The user has the short list and one question.
- [ ] The saved conversations are deleted.

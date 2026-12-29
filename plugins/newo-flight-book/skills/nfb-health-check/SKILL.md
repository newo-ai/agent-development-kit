---
name: nfb-health-check
description: Health check of a Newo agent that already exists, and the first step whenever somebody wants to improve, continue, refresh or migrate one. Reads the last 50 to 100 conversations (why people call, how many ended well), looks up the known mistakes of earlier agents (languages, phrases before tools, voice, session timings, gates, integrations), compares the sample dialogs with the installed contract and brings the Flight Book check in. Ends with a short ranked list and a project - repair, refresh or migrate. Use when the user asks to check, audit, review, improve or go on with an existing agent, for an agent that is being built - before its first test and again with its first calls -, before a hand-over or launch, and when a project is opened again and the agent was changed or took calls. Without a Flight Book only when the user chose the NFB Harness, otherwise docs/07-health-check.md of the ADK. It only reads the agent; every fix needs its own yes.
---

# Health check: how does this agent do, and what do we do next?

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

An agent is as good as the harness on the day it was built. This check looks at three things: how it does with real callers, whether it has a mistake that is already known from other agents, and whether its papers (Flight Book, dialogs, contract) still say what it does. It writes nothing to the agent and calls nobody.

## When

**Somebody wants to improve, continue, refresh or migrate an existing agent: this comes first**, before any design, change or new sample dialog. Say so in one line: "First I check how the agent does today. It takes me about half an hour and changes nothing. Then we decide what to improve." A fix of one named mistake does not wait for it: fix it, then offer the check.

| | What | When |
|---|---|---|
| **Full** | all parts below, 50 to 100 conversations | before a project on an existing agent; before the hand-over of an agent that this project did not build; two to four weeks after the launch |
| **Short** | parts 2 and 3, the last ten conversations | the moments of the next table; or a full check is less than a month old |

### An agent that this project builds

The short check is a fixed part of the build. It takes a few minutes, only reads, and **you do not ask whether you may**: one line, "I am checking the agent for known mistakes", and then only what you found.

| Moment | What | Line in the Implementation Log |
|---|---|---|
| **After the install, before the first test** (`../nfb-build/SKILL.md`, row 12a) | the tool without `--calls`, and the _read_ points that need no call | `Health check, before the first test: 0 RED; repaired: H9, H14` |
| **After the first text run and the first voice run** (`../nfb-test/SKILL.md`, step 5b) | the same with `--calls`, the sessions of these runs: silence, the same thing twice, a promise without an action, wrong digits | `Health check, with the first calls: 0 RED` |
| **The contract, the template, a voice setting or a connector was changed**, by you or by anybody else, **or the project is opened again and people called since the last check** | tool, with the last ten conversations when there are new ones | `Health check, after a change: 0 RED` |
| **Before the hand-over and the launch** (`../nfb-launch/SKILL.md`) | tool, the last ten conversations, part 3 | `Health check, before the launch: 0 RED` |

- **The line** is the last one the tool prints, with the moment word for word as in the table. `<n> RED` is what is still open: a RED that you repaired or proved wrong is not counted and stands behind it, `0 RED; repaired: H9; proven wrong: H14 (<proof>)`. What the tool could not read stays in the line, `not checked: H13`: read it and run the tool again, or write why not.
- **Calls from before the last install are left out.** In a test run, check the calls played so far before you install a fix. Not one call was checked: the tool gives no line, and there is none to write.
- What decides is the event, not the clock: nothing changed and nobody called since the last check, no new check. One text fix in a run that goes on is no such change: the check comes once, after the last fix.
- **A RED stops the first test, the hand-over and the launch** until it is repaired or proven wrong; write the proof into the log. A RED found with the first calls does not stop the run: it is worked on like a Fail.
- **The check gives no new "yes" for a repair.** The creation "yes" covers the setup list while you set the agent up, and the fixes of your own test runs within the limits of `../nfb-test/references/run.md`, "Before the run". Every other repair needs its own "yes".
- A hit is a row in the Defects tab, like a Fail. The report below is for an agent that already existed; here two or three lines are enough, and nothing when all is well.
- **With health data**, "the last ten conversations" are your own test calls only (step 1). There are none: the tool runs without `--calls`.
- The check does not replace the contract check, checks A to AV or the test run. It looks for what these did not find on other agents.
- It cannot run: `No health check, <moment>: <reason>` in the log, for this moment only, and one line to the user before a launch. `tools/book_check.py` asks for a line once a case has a grade, and for the one before the launch when a trial launch starts.

## Steps

1. **Which agent?** Name, organization, IDN, and whether real people call it (`../nfb-harness/references/which-agent.md`). Never check another business's agent. **Health data?** A medical or dental practice, another business whose callers talk about their health, or HIPAA mode on (`project_attributes_setting_hipaa_mode_enabled`): save and open no raw conversation in any step, except your own test calls ("Live calls" in `../nfb-harness/SKILL.md` says how to know one: compare the session ID before you open or save it). Part 1 then works from anonymized transcripts or from the list alone (`references/conversations.md`), and part 2 gets only these test calls, or runs without `--calls`.
2. **Read into a private folder**, not into the chat: all settings, the four contract values, the named settings of both voice connectors, the list of connectors, the conversations (with health data only your own test calls, step 1). Which reads: the head of `../../tools/health_check.py`.
3. **Part 1, the conversations:** `references/conversations.md`. Why people call, in percent; Success A, Success B, Fail; what goes wrong most often.
4. **Part 2, the known mistakes:** `python3 <plugin folder>/tools/health_check.py settings.json --connectors connectors.json --calls calls/*.json`, then the points of `references/checkpoints.md` that are marked _read_. "Not read" in its answer: read that value and run it again, or put the point under "Not checked".
5. **Part 3, the Flight Book:** is there one, and is it up to date? `../nfb-sheet/references/bring-up-to-date.md`. The book is brought up to date in this check without a question; it changes nothing in the agent. No book: offer to make one, filled from the agent as it is.
6. **Part 4, dialogs and contract:** are the sample dialogs well made, and does the contract do what they say? `references/dialogs-and-contract.md`. You report a difference, you do not repair it.
7. **Prove every hit before you report it.** Look at the setting, the text or the call itself. A counter of a list is no proof, and neither is "the agent is old". A hit that you could not prove is a question, not a finding.
8. **Report** (below), then the project: `references/after-the-check.md`. Then stop: the user decides.
9. **After a "yes":** the fix goes by `../nfb-change/SKILL.md` and, for something a newer template brings, `../nfb-change/references/old-agent-update.md`: first on a test copy, with the way back saved. Then H28, and the same tool once more.

## What you may call a mistake

- **A mistake:** callers get something wrong, wait in silence, hear something that is not true, or the business does not get what it was promised. Offer the fix.
- **A newer standard:** the agent works, and new agents do it differently (another voice, another order of questions). Name it once, as an option. It is not applied to a running agent by itself.
- **A mistake of the template** and not of this agent: `../nfb-debug/references/mine-or-the-template.md`. No patch in this account; one line to Newo.

## The report

At most one screen, in the user's language, no internal names. First how it does, then the worst mistakes:

> **Health check of <agent>, <IDN>, <phone>.**
> **How it does:** 80 conversations, 1 to 20 December. 41% want to book, 22% ask about hours, 15% want a person. 71% ended well, 18% fair, 11% badly, most of these because <reason>.
> **What to repair:**
> 1. **Callers wait in silence while the agent looks up the account** (3 of 10 calls, 9 seconds). Fix: it says what it is looking for. Risk: low. _I recommend it._
> 2. ...
> **Dialogs and contract:** <one line: they agree, or where not>. **Flight Book:** <link>, up to date.
> **Not checked:** <point>, because <reason>.

- Three to seven rows. The rest goes into the project folder as `health-<date>.md`, and with a Flight Book the mistakes into the Defects tab and one line into the Implementation Log: `Health check, full: <n> RED`, for a short check `Health check, after a change: <n> RED`. `<n>` is what is still open; after the user decided, add a line: `Health check, full: 0 RED; repaired: H9; left by the user: H16`.
- For each row: what the caller notices, how often it was seen, the fix, the risk, your recommendation. "RED" and "LOOK" are words of the tool, not of the report.
- One question at the end: the project you recommend (`references/after-the-check.md`).

## Done when

- [ ] Every point is fine, a finding, or "not checked" with its reason.
- [ ] Every finding was seen in the agent itself.
- [ ] The reasons for calling have their shares, and the grades their number of conversations and dates.
- [ ] The Flight Book passes `tools/book_check.py`, or the open tab is named.
- [ ] Nothing was written to the agent, and nobody was called.
- [ ] The user has the short list, the recommended project and one question. For an agent that this project builds: the line stands in the Implementation Log, and no RED is open.
- [ ] The saved conversations are deleted.

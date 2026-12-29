---
name: nfb-interview
description: "The short path of the NFB Harness for a school or university admissions interview agent: a fixed list of questions, asked one by one in English, whose answers people judge. One school file gives the requirements, sample dialogs, test cases with their plans, the contract design and the settings; then one build and one voice run. (planned: the build needs the interview pack from Newo; without it this skill ends with an approved design and a filled Flight Book, and no agent.) Use when the user wants an interview agent for a school, a university or an admissions partner, or the next school on the same template. Not for job interviews, surveys or intake forms, not when the next question depends on the answer, not for timed stations or role-play, and not for an agent that schedules interviews."
---

# Interview agent: one school file, one build, one run

If `nfb-harness` is not loaded in this session, load it first: its rules hold here too, the creation "yes", the test mode and the human approval included. This skill replaces stages 2 to 4 for an interview agent and shortens 5.1 to 5.3. Stage 6 stays as it is.

**The aim:** the first voice run reaches 90% Success (A + B); the hand-over needs the 95% of `../nfb-test/references/run.md`, §8.3. That is a target, not a promise: only the calls show it, and you report the number as it is.

**How far it is proven.** The template was tried on one made-up school, in one voice run, by the people who wrote it. Several caller lines, the lines for candidate protection and SDU-27 to SDU-30 were changed or added after that run and have not been heard in a call **(to confirm)**. Tell the user before they promise a date to a school.

**Why this path is short.** An interview agent needs no new design. Three things decide the result, and they are the same for every school:
1. **A program keeps the interview, not the voice model.** It holds the questions, the place in the list, the follow-ups left, the one warning and the time. The model holds one question and asks for its next line with one tool. A model that holds the whole list skips, repeats and miscounts, and more instruction text does not cure it.
2. **The dialogs are complete before the build.** Pauses, silence, insults, a dropped call, questions that load late: a situation that no dialog shows is found by a candidate.
3. **A school is data.** Its name, questions, lines, closings and limits stand in one file. Nobody edits the contract, the program or the framework for a school.

## What must be there

| What | From where |
|---|---|
| The **interview pack** (`next_interview_line`, `tool_interview_step`) and the project **`interview_plan`** | **(planned: not in the standard base yet)** Look into the installed contract of the new agent first. Not there: ask Newo for both as files (`draft-support-request`), and do only steps 1 to 4 meanwhile: "Without the pack" below. Never copy them out of another client's account, and never write your own |
| The school's list of questions, word for word | the school |
| A person at the school who approves the greeting, the closings and the dialogs, and decides the five points of candidate protection (`references/intake.md`) | the school |

An older pack puts the whole plan into the model's text (`fact_interview_plan`) and has no `next_interview_line`. It is not the base for a new school.

**Without the pack** the result of this skill is the approved school file, the kit and the Flight Book up to Gate 1. Say in one line that the agent waits for Newo, promise no date, and stop there: no agent on another design "for the time being".

**The commands** below run in the project's folder; `<plugin folder>` is the folder that holds `skills/` and `tools/`.

## Steps

| # | Do | Read first |
|---|---|---|
| 1 | **Which agent, which school?** `../nfb-harness/references/which-agent.md`. Check the fit: a school admissions interview, a fixed list, English only, people judge the answers, no timed stations, no reading time, no role-play. One is not true: say which, and take the normal path. | `references/intake.md`, first part |
| 2 | **Fill the school file.** `python3 <plugin folder>/tools/interview_kit.py new work/<school>/school.json`, then replace every value. Ask only what the materials do not answer, one question per message. What nobody confirmed stays without a source and becomes an OPEN requirement. | `references/intake.md` |
| 3 | **`interview_kit.py check`** until no RED is left. Each LOOK gets one line in `build-notes.md`. | |
| 4 | **`interview_kit.py build work/<school>/school.json -o work/<school>/kit --pack <pack file>`.** Create the Flight Book and fill it from the kit with `<plugin folder>/tools/interview_book.py parts`; the summary, the plan and the working group by hand. **Gate 1:** `interview_book.py gate ... --before creation` ends with `go on`, or no agent is created. The owner approves the greeting, the closings and the dialogs in one reading; write who, where and on which day into `sources.template`. | `references/flight-book.md` |
| 5 | **Create the agent** with the creation "yes" (`nfb-build`, `references/create.md`), then install in the fixed order and read everything back. | `references/first-build.md` |
| 6 | **The checks before the first call,** the short health check among them. Every one is green, and the rest of the book is filled: Agents, the call links, Contract Design and Scenario Blocks from the installed contract. **Gate 2:** `interview_book.py gate ... --before calls` ends with `go on`, or there is no test call, not even one. | `references/first-build.md`, "Before the first call"; `references/flight-book.md` |
| 7 | **Three calls first**, then all cases once on the same build. Grade from the recording. | `references/run-and-fix.md` |
| 8 | **Below 95%: one round of fixes at a time**, each at its right place, then all cases again. From 90% the school may make its own calls beside it; at 95% `nfb-launch`. | `references/run-and-fix.md` |

## Rules of this path

- **No `tools/build.py` on this path.** Its steps ask for a layer, blocks and a text run, and an interview agent has none of them. Do not start it here: the three gates of this skill take its place. A `build.json` for this agent is there already: its gate holds, and `build.py open ... --why` with the reason in the Implementation Log is the only way past it.
- **The book first, the calls second.** A test run against an empty Flight Book cannot be read by anybody else: no dialog to compare with, no place for the grade. The gates are commands with an exit code, not a judgement. "I fill it while the calls run" is a red gate. The same before every later run: a change stands in the book before its calls start.
- **Change the school file, never its products.** A new wording goes into `school.json`, then `check`, `build`, and the Flight Book and the agent from the new kit. A dialog corrected by hand in the sheet is lost with the next build, and the agent never learns of it.
- **The closing is also the sign to hang up.** The kit computes the final phrases from the closings. A closing changed on the agent alone leaves a call that does not end.
- **No promise that the school did not confirm:** "by email", a date, a decision. The lines of the template are proposals too: they stay OPEN until somebody at the school has read them.
- **Gate 3, before a real candidate:** `interview_kit.py ready work/<school>/school.json` ends with `go on`. It asks for what a good test run does not show: consent to the recording, another way for a candidate who needs one, candidates under age, who sees the recordings and for how long, a candidate in danger. You collect the school's answers; you give no legal advice and make up none of them.
- **Nothing the agent says is a judgement.** No "great answer", no summary, no "did I hear that right?".
- **A second school is a second file.** Never start from another school's agent, sheet or dialogs.
- **A defect that another school would meet too** is a defect of the template: it goes to Newo with the case and the recording, not into this school's settings.

## Done when

- [ ] `check` shows no RED, and each LOOK has its line in the notes.
- [ ] Both gates ended with `go on`. The Flight Book holds the requirements, dialogs, cases and contract design of the last build of the kit; OPEN requirements are listed for the school.
- [ ] The settings read back from the agent equal the kit (`interview_kit.py live` with both files: the settings and the connectors).
- [ ] All cases ran on **one** build with at least 95% A + B and at most one in ten a RETEST; the Executive Summary names the counted cases, the RETESTs and the requirements that no case tests.
- [ ] No Fail is left that costs a candidate the interview: a lost or invented question, an answer cut off, a wrong end, no report.
- [ ] The school heard one whole interview and approved it.
- [ ] Before the first real candidate: Gate 3 ended with `go on`; test plan off, real source on, test mode decided with the user, the report seen by its receiver.

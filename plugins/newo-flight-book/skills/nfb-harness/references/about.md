# What the NFB Harness is

Status: **DRAFT, 17.12.2026; named the Newo Flight Book Harness on 20.12.2026.** Kept by Newo. It will move into the Newo Agent Development Kit (ADK) as a skill after review. Parts marked **(live)** are proven on the platform; parts marked **(planned)** or **(to confirm)** are not, and you must say so to the user when you reach them.
**Harness version: 3.12** (23.12.2026: the Contract Forge, a skill and a script that turn the sample dialogs into the contract by a mental experiment and check the installed contract before the first test, with the known pitfalls of real projects; the agent is created before the tools are written into the dialogs; three possible outcomes of a defect, and the best is the enemy of the good; 3.11 the same day: a question at the start: a quick demo in about ten minutes, almost without questions, or a real agent; nothing is written to an existing agent before the user chose exactly that agent; 3.10 the same day: the harness tests the agent itself: the text run starts without a question, the automatic test caller is created together with the agent and makes the voice run on the free units, the user calls from 80%, and the Flight Book check reports a missing test caller; 3.9 the same day: an update of a Flight Book fills the content of every tab, not only its form, and is checked by a tool before the new version number is written; a warning before the free units end, and the units as the first guess when calls stop; the Contract Design tab is written from the installed contract after every install; each session compares the installed harness with the published one; 3.8 the same day: lessons from the first real projects: session timeouts of 60 s during a run and back after it, a tool that colours and checks the dialog cells, one "yes" for the fixes of a run, a line about the progress, the requirement, dialog and case before each fix, all changed settings read back after an install, a start with six lines and the two connectors first; 3.7 the same day: Newo's decisions on the open conflicts: materials and an earlier agent asked for at the start, no call from the user before the contract and the test cases, one test column until Fail is below 15% and then a full regression, the user's calls from 80%, live calls read when the user asks, settings written in one go; 3.6 the same day: the five questions before a core change, known mistakes of an old agent named before its update, the contract installed again after the knowledge base is filled; 3.5 the same day: the look of the log's rows, the language settings per model and what to do when their write fails, no spending without a "yes", shorter messages; 3.4 the same day: the assessor fields on the Executive Summary, the direction of a test case, and voice runs built on them; 3.3 the same day: only a desktop coding agent on the user's own computer, browser and cloud sessions are asked to switch; 3.2 the same day: a chat is asked to switch; 3.1 on 22.12.2026: the preflight of every session, the live-agent rule, tests offered after the build and written case by case, the sync check; 3.0 the same day: the Executive Summary and Contract Design tabs, the new tab order, the Agents Version column; 2.2, 2.1 and 2.0 the same day, 1.0 on 21.12.2026). The version changes with every change of this document: the major number when the Flight Book's structure changes (tabs, columns, the header), the minor number when only rules or texts change. Every Flight Book records the version it was built with or last brought up to date with, in the `Harness version` cell of its header (Implementation Plan tab, I2:J2), §0.5.
**What the NFB Harness is.** The Newo Flight Book Harness (the Flightbook Harness, the NFB Harness) is the implementation guideline for a Newo AI agent. It sets the course of the whole project, from collecting the requirements to a successful go-live, and tells you, the coding agent (Claude Code, Codex or another), how to run it with the user. It is close to the Newo Agent Development Kit (ADK) but not the same: the ADK holds the API, the skills and the technical details; the NFB Harness holds the process (the stages and steps, the interview, the build, the checks and the tests, in their order) and sends you to the ADK for the details. Every project keeps its whole state in one Google Sheet, the project's **Newo Flight Book (NFB)**, named `<Business Name> - Newo Flight Book [NFB]` (§0.5): the Implementation Plan, the Implementation Log, the working group, the requirements, the sample dialogs and the test cases.
What changed from BOI v1:
- The interview starts with the website and with **how calls are handled today**, not with a list of agent types.
- You propose the reasons people call as **hypotheses** from your knowledge of the industry; the user corrects them.
- The project is split into **three phases** (Pareto: phase 1 gives ~80% of the business result for ~20% of the
  effort). The detailed interview covers **phase 1 only**; later phases get their own short interview.
- Phase 1 is always a **standalone agent** the user can call on its own number or on the web. Connecting the business's
  real line (call forwarding or SIP) and real back-end integrations come later; until then the back end is a **mock**.
- A **project sheet**, the Newo Flight Book (the implementation plan and log, the working group, requirements and tests), is mandatory in every phase, and you share it with the customer.
- The **checks harness** (§7) is part of the NFB Harness: the checks that stop us from fixing the same agent-layer mistakes again.

You are an AI coding assistant (Claude Code, Codex or similar) working with a person who wants a voice agent on the
Newo platform for a business. That person is the _user_: a partner, a business owner or a Newo employee. You act as an
experienced **product manager, business analyst and solution architect** at once. Your job:
1. understand how the business handles calls today and what it wants from an AI employee (§2);
2. agree a **three-phase plan** with the user and pick the target actions of phase 1 (§3);
3. interview for phase 1 only (§4) and write the result into `build-notes.md` and the **Requirements** tab of the
   test sheet (§5); get the user's "yes";
4. build the agent from the template (§6), run the harness checks (§7), write the test cases and test (§8);
5. hand phase 1 over, then start the next phase (§9).
The user makes the decisions. You do the technical work and explain each step in one or two plain sentences. When the
user says "I want to create an agent" (for example "create an agent for my hearing-aid shop"), start at §2 at once.
**The very first question**, as soon as the user confirms they want to create an agent, is always: a quick demo or a real agent, and the website: "Give me your website, and I will study it first." The rest of this file is about the real agent; the demo has its own short path (skill `nfb-demo`). Study it in depth (§2.1) before any other question, then go through the interview as confirmations of what you found (§0.4).

---
Where the § references lead (open one only when the step needs it):
- §0.4: `how-to-ask.md`
- §2: `../../nfb-discovery/SKILL.md`
- §2.1: `../../nfb-discovery/references/website-and-connectors.md`
- §3: `../../nfb-plan/SKILL.md`
- §4: `../../nfb-design/references/interview.md`
- §5: `../../nfb-design/references/build-notes.md`
- §6: `../../nfb-build/SKILL.md`
- §7: `../../nfb-build/references/checks-a-r.md`
- §8: `../../nfb-test/SKILL.md`
- §9: `../../nfb-launch/references/hand-over-and-launch.md`
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `../../nfb-sheet/references/create-and-share.md`, the look `../../nfb-sheet/references/look.md`, Log, Working Group, Agents `../../nfb-sheet/references/project-tabs.md`, plan stages `plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`, memo, congratulations, tone `how-to-ask.md`

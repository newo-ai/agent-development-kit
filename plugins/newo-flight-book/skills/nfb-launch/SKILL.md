---
name: nfb-launch
description: Stage 6 of the NFB Harness (steps 6.1-6.5). Hand over a tested Newo agent, replace the mock with the real back end, connect the real phone line by forwarding or SIP, run the trial launches and the full launch, and start the next phase. Use when a Newo agent is prepared for real callers, goes live, or starts phase 2 or 3. Only for a project run with a Flight Book.
---

# Stage 6: go live

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** the test bar met and step 5.4 Done.

Read `references/hand-over-and-launch.md`, then the rows of stage 6 in `../nfb-harness/references/plan-stages.md`.

0. **The short health check** (`../nfb-health-check/SKILL.md`, "An agent that this project builds"), before the hand-over and once more before step 6.3 when something was changed in between. It changes nothing in how the agent works; no question, except for its record on an agent with real callers. An open RED: no hand-over and no launch.
1. **Hand over phase 1.** The customer tries and accepts it before the launch: the account becomes `[RC]`, in its name, the Agents tab and every list in the same turn, and is frozen: only what the customer finds is repaired. Work goes on meanwhile: on a `[STAGE]` of its own (`../nfb-harness/references/roles.md`). What goes along: the IDN, the phone number, `build-notes.md`, the sheet and the list of open defects.
2. **Step 6.1** (level 3 only): replace the mock with the real system. A ready connection (`connection/connection.json`): its mode to the real one, one test reservation through all actions, as in `../nfb-auto/SKILL.md`, "The real system". Credentials go only through the secure channel (`../nfb-discovery/references/materials-and-secrets.md`). Run the SDA dialogs again on it, and check that no tool still points to the mock project.
3. **Get the approvals** (first two boxes below) before anything connects the real line. If the user wants to go live below the target of step 5.4, do not agree in passing: say which cases still fail or were never played, and what a caller would lose, and get the business owner's decision too.
3a. **The business has an agent on a production account already, or a new release goes to `[PROD]`:** only with `references/move-to-production.md`: everything prepared, a full copy of production on this computer and its row in the log, then one button.
4. **Step 6.2:** ask who manages the phone line. Prepare forwarding or SIP with the ADK. Switch it on only for a short window agreed with the business, make one test call through the real number, then switch it off again until the launch.
5. **Steps 6.3-6.5:** a few hours at night, then a whole night, then the full launch. After each one, analyse the calls and fix the defects (`nfb-debug`) before the next.
5a. **Two to four weeks after the full launch: the full health check**, 50 to 100 real conversations (`../nfb-health-check/SKILL.md`). Name the date in the hand-over and offer it when the project is opened after it; you cannot come back by yourself.
5b. **At the full launch the account becomes `[PROD]`,** the old one of the business `[RETIRED]`, in the same hour. From now on changes are made on a `[STAGE]` copy and come here with a "yes" and a copy of production made first (`references/move-to-production.md`).
6. **Next phase:** a short interview for its call reasons only (`nfb-design`). Same sheet, new rows.

Use the ADK skills `prepare-go-live`, `run-uat` and `collect-signoff` when they are installed. If they are not, tell the user which one is missing.

## Approvals and switches

- [ ] The user approved the launch in the chat.
- [ ] The business owner approved it (record who and when).
- [ ] The testers' numbers and e-mails are replaced by the real ones, and every value is read back.
- [ ] The payment methods are attached to both accounts (step 5.1a): without them the agent stops answering real callers when the free units end.
- [ ] The log has the line `Health check, before the launch: 0 RED`, newer than the last change of the agent. No task in the log is open for this project (`../nfb-sheet/references/tasks.md`).
- [ ] No test-call pass is left: `list_test_call_passes`, asked by an owner or editor of the agent's organization, shows none for this agent. One is left: its links open calls for everybody who has the book. Revoke it, then write all links again without it (`../nfb-sheet/references/call-link.md`, "The pass", steps 6 and 7).
- [ ] The name says `[PROD]`, and no other account of this agent does.
- [ ] Every row `Production updated` in the log names its copy, and the row `Production copy` with the computer and the person stands before it.
- [ ] Test mode is off, and Newo enabled call transfer on the account.
- [ ] Phase 1 starts with a soft start where possible: only unanswered or after-hours calls.

Treat an agent that takes real callers as a production account (§0.1): no writes. Make each fix on a test agent or in a window with the line switched back, with a new "yes". In step 6.3 read the calls of the trial launch yourself, the same day, and analyse them: say so in one line, do not ask ("Live calls" in `nfb-harness`; for health data anonymized transcripts). How: `../nfb-health-check/references/conversations.md`.

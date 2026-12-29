---
name: nfb-launch
description: Stage 6 of the NFB Harness (steps 6.1-6.5). Hand over a tested Newo agent, replace the mock with the real back end, connect the real phone line by forwarding or SIP, run the trial launches and the full launch, and start the next phase. Use when a Newo agent is prepared for real callers, goes live, or starts phase 2 or 3. Only for a project run with a Flight Book.
---

# Stage 6: go live

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** the test bar met and step 5.4 Done.

Read `references/hand-over-and-launch.md`, then the rows of stage 6 in `../nfb-harness/references/plan-stages.md`.

1. **Hand over phase 1:** the IDN, the phone number, `build-notes.md`, the sheet and the list of open defects.
2. **Step 6.1** (level 3 only): replace the mock with the real system. Credentials go only through the secure channel (`../nfb-discovery/references/materials-and-secrets.md`). Run the SDA dialogs again on it, and check that no tool still points to the mock project.
3. **Get the approvals** (first two boxes below) before anything connects the real line. If the user wants to go live below the target of step 5.4, do not agree in passing: say which cases still fail or were never played, and what a caller would lose, and get the business owner's decision too.
4. **Step 6.2:** ask who manages the phone line. Prepare forwarding or SIP with the ADK. Switch it on only for a short window agreed with the business, make one test call through the real number, then switch it off again until the launch.
5. **Steps 6.3-6.5:** a few hours at night, then a whole night, then the full launch. After each one, analyse the calls and fix the defects (`nfb-debug`) before the next.
6. **Next phase:** a short interview for its call reasons only (`nfb-design`). Same sheet, new rows.

Use the ADK skills `prepare-go-live`, `run-uat` and `collect-signoff` when they are installed. If they are not, tell the user which one is missing.

## Approvals and switches

- [ ] The user approved the launch in the chat.
- [ ] The business owner approved it (record who and when).
- [ ] The testers' numbers and e-mails are replaced by the real ones, and every value is read back.
- [ ] The payment methods are attached to both accounts (step 5.1a): without them the agent stops answering real callers when the free units end.
- [ ] The test-call pass of the book is revoked **(planned)**: an owner or editor of the agent's organization calls `revoke_test_call_passes` once for all; its links open calls for everybody who has the book (`../nfb-sheet/references/call-link.md`, "The pass").
- [ ] Test mode is off, and Newo enabled call transfer on the account.
- [ ] Phase 1 starts with a soft start where possible: only unanswered or after-hours calls.

Treat an agent that takes real callers as a production account (§0.1): no writes. Make each fix on a test agent or in a window with the line switched back, with a new "yes". Before step 6.3, ask the user once: "Shall I read the calls of the trial launch myself and analyse them?" On a "yes", read them by the rule "Live calls" of `nfb-harness`; where that rule makes the exception for health data, or on a "no", take anonymized transcripts.

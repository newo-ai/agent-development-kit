---
name: nfb-plan
description: Stage 2 of the NFB Harness (steps 2.1-2.2). Place each call reason on a level of automation (AI IVR, general inquiries, caller-specific inquiries), with four diagrams for the business user, and agree a three-phase plan with a mock-first back end. Use after discovery is confirmed, or when the user wants to change what phase 1 of a Newo agent covers.
---

# Stage 2: the plan

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** confirmed call reasons, chosen stage and AI position (`nfb-discovery`).
**Result:** each reason has a level and a phase, and the user said "yes" to both.

Read `references/phases-and-levels.md` in full, and `references/terms-and-diagrams.md` when the user has not seen the four diagrams yet. Then:

1. **Step 2.1.** Show the call reasons with your proposed level (1, 2 or 3) as a short table. Get a "yes".
2. **Step 2.2.** Propose the three phases yourself. Phase 1 is the stage chosen in discovery. Show its one diagram with the plan, as a reminder of what was chosen. Get a "yes".
3. Decide the phase-1 back end for each reason: request mode, mock or hand-over. A read-only knowledge or search API that already exists is wired in phase 1.
4. Tell the user that the next questions are about phase 1 only.
5. Record the levels in `build-notes.md` and in the Requirements tab.
6. Set stage 3 in the plan: level 2 needs step 3.1; level 3 needs steps 3.2-3.4 and later 6.1 (not when the agent only takes new bookings or requests). Mark the others Not needed.

## Done when

- [ ] Every call reason has a level and a phase.
- [ ] Phase 1 can go live alone, on its own number, with no real integration.
- [ ] Steps that do not apply are marked Not needed.

Next: `nfb-data` when a reason is on level 2 or 3. Otherwise `nfb-design`.

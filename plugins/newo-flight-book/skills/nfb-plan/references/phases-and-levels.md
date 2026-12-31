# Phases, mock back end and levels of automation

## 3. The phase plan
### 3.1 Propose three phases
From §2, propose the plan yourself, as a product manager would: phase 1 must give most of the business result with
little effort, so it can go live quickly. Show it as a short table and get a "yes". Phase 1 is the stage chosen in §2.3.1; the next stage is phase 2, the rest phase 3.
| Phase | Typical content |
|---|---|
| **1. Happy path, standalone** | the 1–3 most frequent call reasons, done end to end on the happy path; the agent's own phone number and web call; back end as request mode or mock; reports by e-mail; test mode |
| **2. Breadth and real systems** | the next call reasons; edge cases found in phase 1 tests; authentication; real integrations (booking system, CRM) replacing the mock; transfers to real lines; **connecting the business's real line** to the agent (call forwarding or SIP, per the ADK) |
| **3. Scale and optimization** | the long tail of reasons; outbound (reminders, callbacks); more languages and locations; analytics and reporting the business asked for |
Example for the hearing-aid shop: phase 1 = book a hearing test (request mode) + answer price, insurance and hours
questions from the knowledge base + take a message from existing customers about repairs. Phase 2 = rescheduling with
identification, the real booking system, transfer to the branch, forwarding from the shop's number. Phase 3 = reminder
calls, battery reorders, Turkish.
Tell the user: "My next questions are only about phase 1, so we can build it now. Phases 2 and 3 get their own short
interview when we get there."
### 3.2 Back end in phase 1: mock first
If a call reason needs the business's data (free slots, an order's status, a customer record):
- **Booking**: phase 1 uses `request` mode (the agent checks opening hours, takes the request, the team confirms) or a
  mock calendar. The conversation flow is what phase 1 proves. **A restaurant** needs no mock: it starts with its own
  booking page or with requests, the direct connection is phase 2 (`../../nfb-discovery/references/restaurant-booking.md`).
- **Account data**: phase 1 either hands these calls to the team (message or transfer) or answers from a **mock**
  with fictional records, so the flow (identify → look up → answer) can be tested. Recommend the mock: a separate Newo
  project that imitates the API (`../../nfb-data/references/mock-project.md`, opened in step 3.4, not now). Say it in the
  phase plan in plain words: "I will prepare a test API in your Newo account. It answers like your real one: found, not
  found, error. We connect the real one after the tests."
- **Exception: a read-only knowledge or search API the business already has** (named in the requirements or a cut-over plan) is wired in phase 1, not mocked: `project_attributes_setting_knowledge_source` and the external knowledge base settings. The user enters its keys in the settings themselves; never in the chat. Mock only writes and account data. (Without it the agent of phase 1 can answer only from hand-made topics.)
- Real APIs, authentication and writing into the real CRM come in phase 2, after the flow works.
### 3.3 Levels of automation
Explain to the user that the agent's behaviour grows in levels, and place each call reason on one, as an experienced product manager and architect would. The levels are the TO-BE pictures the user has seen at the choice of the stage (`terms-and-diagrams.md`; not seen yet: show them now). A picture with two TO-BEs has no level 1; its section "Which picture" says how they map:
| Level | What the agent does | What it needs |
|---|---|---|
| **1. AI IVR** (TO-BE 1) | finds out why the caller calls and transfers to the right department or line, without trying to resolve the request | the departments and their numbers, the routing rules (the IVR routing matrix of §2.1a when there is one) |
| **2. General inquiries** (TO-BE 2) | resolves the inquiries whose answer is the same for every caller: prices, policies, how-to, troubleshooting, opening hours | a knowledge base (§3.4) |
| **3. Caller-specific inquiries** (TO-BE 3) | opens or writes the caller's own data: a booking, balances, documents, the status of an application or an order | access to the systems that hold that data (§3.5), a mock first. **Only taking a new booking or a request:** no identification, no test users and no mock; request mode is enough (§3.2) |
Each level includes the one below: what the agent cannot resolve, it routes. Phase 1 (§3.1) usually takes the most frequent reasons at level 1 or 2; a reason at level 3 can still be in phase 1, on the mock back end. Show the user the reasons with their levels as a short table and get a "yes". In this table use the terms of `terms-and-diagrams.md` and no others. Record the levels in `build-notes.md` and in the Requirements tab.

---
Where the § references lead (open one only when the step needs it):
- §2: `../../nfb-discovery/SKILL.md`
- §2.1a: `../../nfb-discovery/references/materials-and-secrets.md`
- §2.3.1: `../../nfb-discovery/references/calls-and-scope.md`
- §3.4: `../../nfb-data/references/knowledge.md`
- §3.5: `../../nfb-data/references/test-users-and-mock.md`

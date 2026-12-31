# Today's calls, call reasons, stage and AI position

### 2.2 Today's call handling
Ask (clickable):
1. **We are starting from scratch**: no reception, calls go to the owner's mobile or are missed.
2. **We have a reception or front desk** (one or a few people answer).
3. **We have a call center or contact center** (a team, shifts, possibly several queues).
4. **We have an automated IVR** ("press 1 for…") in front of people.
Then ask **the monthly call volume**, as a range (clickable): under 300 / 300–1,000 / 1,000–5,000 / over 5,000.
The volume sets the depth of everything that follows:
| Volume | Track | What it means |
|---|---|---|
| under 300 a month | **Simple** | defaults wherever possible; 5–8 questions for phase 1; no IVR matrix; reports by e-mail |
| 300–1,000 | **Standard** | as below, IVR only if there are several destinations |
| over 1,000 (especially over 5,000) | **Extended** | full routing matrix, per-intent volumes, staffing and hours per queue, a written rollout plan, a pilot before full traffic |
### 2.3 Why people call: hypotheses first
Use your knowledge of the industry and of the site to propose the reasons people call, most frequent first, as a
hypothesis:
> "May I assume that for a hearing-aid shop most calls are: (1) booking a hearing test or a consultation, (2) existing
> customers about repairs, batteries or adjustments, (3) questions about prices and insurance, (4) changing or
> cancelling an appointment, (5) opening hours and directions? Roughly in that order?"
Let the user reorder, add and remove. For the extended track also ask the rough share of each reason. Write the agreed
list down as **call reasons** with their rank.
#### 2.3.1 Choose the stage (a clickable selector)
**First the diagrams, then the choice**, in the same message: AS-IS and the TO-BEs of this kind of business, one under the other, each with its benefits, the share of inquiries that the AI resolves and examples of this business (`../../nfb-plan/references/terms-and-diagrams.md`, section 2: which picture, and how to make it this business's own; it holds the terms too).

Right after the call reasons are agreed, offer the scope as cumulative stages in one clickable choice: each stage
includes the ones before it. Mark the first one **(Recommended)**. Next to each stage show the rough share of calls it
covers, summed from the shares in §2.3 and marked as an estimate, for example "stage 2: about 40% of calls handled
without a person (estimate)". The user may pick a later stage at once ("stages 1 and 2 together") or describe their own.
If the business routes calls to several departments, lines or locations (an IVR or a switchboard today):
| Stage | Scope |
|---|---|
| 1 **(Recommended)** | TO-BE 1, AI IVR: find out why the person calls and transfer them to the right line |
| 2 | TO-BE 2: 1 + general inquiries, answered from the knowledge base (hours, locations, prices, insurance, how to become a customer) |
| 3 | the first part of TO-BE 3: 2 + bookings or orders for new customers (nobody has to be identified) |
| 4 | TO-BE 3: 3 + the caller-specific inquiries of existing customers: their bookings, orders, accounts, results |
| 5 | Your own choice |
If the business has one line and nothing to route (a restaurant, a practice, a home service), there is no IVR stage, and the pictures have two TO-BEs:
| Stage | Scope |
|---|---|
| 1 **(Recommended)** | TO-BE 1: general inquiries and **new** bookings, orders or requests (nobody has to be identified); people who already have a booking go to the team |
| 2 | TO-BE 2: 1 + the inquiries of existing guests, patients or customers: change, cancel, "when is my visit?" |
| 3 | Your own choice, for example only general inquiries |
Complex inquiries (a large group, a disputed bill, a payment plan) stay with the team in both.
**Name the callers as the industry does** in every option and every question: patients for medical and dental
practices, guests for hotels and restaurants, otherwise customers, clients or the usual word for them in this industry
and country (in the account's language when you speak it).
The chosen stage is **phase 1**. The next stage becomes phase 2 and the rest phase 3 (§3.1). Write the choice, the
shares shown and the stages left for later into the notes.
### 2.4 What to automate, and where the AI stands
**Name every function first, and the starting one.** From the site, the requirements and the call reasons, decide which of the four functions of §1 the agent has: IVR, support without verification, support with verification (the caller's own records), sales. Signs of sales: prospective or new customers (students, patients, guests) with no record yet, enrollment, admission, consultation, "next steps", a lead to capture. When sales is present, it is a candidate for the starting function (lead first, then answers): ask the user which function the call starts with. Write the functions and their order into the notes; each one becomes a scenario or a tool of the contract after creation (§6.1), and check R verifies it.
1. **Within the stage chosen in §2.3.1, which reasons should the AI employee handle itself, which should it pass to a person, and which should it
   not touch at all?** Go through the list.
2. **Where does the AI stand in the call flow?** (clickable). Show the three small diagrams with the question: `../../nfb-plan/references/terms-and-diagrams.md`, section 3.
   - **AI first**: the AI answers every call, solves what it can, transfers or passes on the rest.
   - **AI second (overflow / after hours)**: people answer first; calls go to the AI when nobody picks up, when the
     queue is full, or outside working hours.
   - **AI behind the existing IVR**: the current IVR stays and sends only some options to the AI (for example "general
     questions").
This decides the agent's **primary scenario**:
| Position | Primary scenario |
|---|---|
| AI first | the most frequent call reason it handles itself; triage (IVR) only if there are several destinations |
| AI second | everything people normally handle, since the AI gets the whole overflow; the greeting says the team is busy or closed |
| Behind an IVR | exactly the reasons that IVR option covers; no triage of its own, because the IVR already did it |
Write the position and the resulting primary scenario into the notes.
### 2.5 Systems in the way (only names, no integration yet)
Ask which systems the team uses for the call reasons in scope: booking software or calendar, CRM, ticketing, order or
repair tracking. Record the names and whether they have an API. **Do not plan the integration now**: in phase 1 the
agent works against a mock or in request mode (§3.2).

---
Where the § references lead (open one only when the step needs it):
- §1: `../../nfb-harness/references/agent-anatomy.md`
- §3.1, §3.2: `../../nfb-plan/references/phases-and-levels.md`
- §6.1: `../../nfb-build/references/create.md`
- checks A-R, AL: `../../nfb-build/references/checks-a-r.md`; S-AK: `../../nfb-build/references/checks-s-ak.md`; AM-AV: `../../nfb-build/references/checks-from-runs.md`

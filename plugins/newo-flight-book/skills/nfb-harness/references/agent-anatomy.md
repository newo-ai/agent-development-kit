# What a Newo agent is made of

## 1. What a Newo agent is made of
Explain this to the user only as far as they need it. Internally, every agent is one template set up on three axes.
**1. Functions.** One primary, any number of secondary:
| Function | What the agent does |
|---|---|
| **AI IVR** (routing) | finds out why the caller calls, asks only what decides the destination, transfers (or tells after-hours callers when to call back) |
| **Support, general inquiries** | answers from information that is the same for every caller: prices, hours, services, policies, how-to |
| **Support, caller-specific inquiries** | identifies the caller, then answers or acts on their own data: their appointment, order, repair, balance |
| **Sales** | pre-sale consultation, lead capture and qualification, then the **target action** for a hot lead (a booking, a meeting, a link, a transfer) |
**2. Capabilities** the functions use:
| Capability | Modes | Status |
|---|---|---|
| **Appointment booking** | `system` (the business's booking software, via integration) / `request` (the agent checks opening hours, takes the request, the team confirms) / `callback` (the team calls back to book) | `request` and `callback` **(live)**; `system` per integration |
| **Message to the team** | e-mail / SMS / ticket | e-mail and SMS **(live)**; tickets per integration |
| **Call transfer** | to a number, by hours, with a fallback | **(live)**, needs transfer enabled on the account by Newo |
| **SMS to the caller** | confirmation, a link | **(live)** |
| **Back-end lookup** | mock in phase 1, real API later | mock **(live)**; real per integration |
**Standard functions come from the base.** Transfer to a person, text messages, opening hours, hanging up and a message to the team belong to the base of every agent. Do not build one in an account.
1. Look whether the base has it **for this voice mode**: the tool stands in the tools of the install report, and its setting is on. A voice model with native tools and one without them do not always offer the same.
2. Prove it with one call before you rely on it.
3. It is missing: check the settings first (a transfer that is switched off looks the same). Still missing: one ticket to Newo for the base (`../../nfb-debug/references/before-a-core-change.md`, "The ticket to Newo"), not a copy in each industry or account.

**One "ask for a person" call is among the first five calls of every new agent**, and is repeated after every new template version and every change of the voice model. A missing transfer writes no error into any log: only a call shows it.

**3. Vertical profile** (data, not code): the words the business uses (patient / client / guest), the typical services
and their durations, the fields a booking or a request needs, what counts as urgent, the fields of the report.
Which template pack exists today:
| Primary need | Pack today | Status |
|---|---|---|
| **Every new agent today** (IVR, support, sales, any mix of them) | create as **Support** (`support_industry`, always, dental and other booking-first businesses included; **temporary rule**, until Studio drops the industry choice or a unified pack exists); the support pack holds the IVR, support and sales functions. After creation, install the scenarios the business needs from the functions of the interview, in their order (§2.4, §6.1 "Functions into the contract"): e.g. lead capture before help | **(live)** |
| "Capture the lead first, then answer" | the same Support agent; the lead-capture scenario is the starting one and hands over to help (answers, verification, records) through a gate that also passes on "declined"; today this pair is built as an account layer | **(live as an account layer; as a pack option (planned))** |
| Appointment booking as the main target action (dental and other booking-first businesses) | create as Support, then switch the contract to the appointment pack: `newo_request` sets `project_attributes_setting_cv2_industry` = `dental_industry` (the business industry stays as it is), then `reinstall_agent`; the install report must show `industry: dental_industry`, the source "bundled industry pack" and `installed: true`. Then install the other scenarios the business needs (§6.1). Non-dental businesses use it with their own fields | the pack switch is live in the core (bundled packs: support and dental); **not yet tested on a Studio-created agent: verify it on the first booking-first agent**; a separate vertical profile per business type **(planned)** |
| One unified pack with functions, capabilities and profiles as settings | — | **(planned)** |

---
Where the § references lead (open one only when the step needs it):
- §2.4: `../../nfb-discovery/references/calls-and-scope.md`
- §6.1: `../../nfb-build/references/create.md`

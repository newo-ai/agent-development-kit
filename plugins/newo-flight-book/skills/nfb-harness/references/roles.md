# Who is who: PROD, RC, STAGE

An agent and its copies are a family. Everybody who opens the account, the Flight Book or a list of agents has to see at once which one real callers reach. So there are **three official roles, and no other words for them.**

| Role | What it is | Who changes it |
|---|---|---|
| **PROD** | Production: the agent for the business's real callers | nobody directly: a change is tested on STAGE first, and comes here with the user's "yes" for exactly this change |
| **RC** | Release candidate: the next PROD. Built and tested on STAGE, all our own acceptance tests passed, and **frozen**. It waits for the customer, who tries it and accepts it (user acceptance test, UAT) | only a repair of what the customer found in the acceptance, by the person responsible for the agent |
| **STAGE** | Staging: the agent that is built, changed and tested | the project, at any time |

"Staging" and "production" are the usual words of the industry. "Release candidate" there means a version that is ready unless the customer finds something; with us one account holds exactly one version, so the account carries the name.

## How many accounts

| Project | Accounts | The way of a change |
|---|---|---|
| Simple, the first version | **one.** STAGE while it is built, then the same account is renamed to PROD at the launch | |
| Work goes on while people call | **two:** PROD and STAGE | STAGE, tests, "yes", PROD |
| The customer accepts every release | **three:** PROD, RC and STAGE | STAGE, our tests, RC, the customer's acceptance, PROD |

One PROD and one RC for each agent, never two. A release goes to PROD in one of two ways: the accepted version is installed there (`../../nfb-launch/references/move-to-production.md`: a full copy of PROD first, then one button), or the line of the business is switched to the RC account; then RC is renamed to PROD **in the same hour**, and the old PROD to RETIRED.

## Where the role stands

1. **In the name of the account on the platform:** at the end, in capitals, in square brackets, exactly one: `Harbor Grill - reservations [STAGE]`. Before it: the business, and what the agent does.
2. **In the Agents tab** of the Flight Book, column `Role`: the same word. Column `Status` says how it is now: Live, In test, Waits for the customer, Frozen, Retired.
3. **In every list of agents that your team keeps.**

Not any more: test, testing, bench, dev, work, staging, stg, pre-production, preprod, "tested agent". Most of them mean STAGE. **"Pre-production" means either:** ready and waiting for the customer is RC, still changed is STAGE; ask when you do not know.

**Outside the line** of a family: `DEMO` and `RETIRED`, in the name too; `SOURCE` (an agent the work copies from) and `REFERENCE` (kept to compare), only in the Agents tab. A copy of somebody else's agent never gets PROD.

## Who renames, and when

`python3 tools/roles.py "<name>" --role STAGE` says whether a name is right, and the right one.

- **A new agent:** right after the creation, without a question: `<business> - <what it does> [STAGE]`, a demo `[DEMO]`. Row 3 of `../../nfb-build/SKILL.md`.
- **The moment the role changes:** the name, the Agents tab and the list change together, in the same turn: at a hand-over for acceptance STAGE to RC, at the launch to PROD (`../../nfb-launch/SKILL.md`).
- **An agent that exists:** the health check looks (H48). A wrong or missing role is **recommended strongly**, with the old and the new name of each account in one list and one "yes". A test account of this project you rename yourself.

How: read `organization_name` with `newo_request` `GET /api/v1/customer/profile`, keep the old one in the log, then `PATCH /api/v1/customer/profile` with `{"organization_name": "<new name>"}` **(to confirm** that Knowledge Studio lets it through; otherwise the owner renames it in the portal). Read it back. This is the name of the account, not what callers hear: greeting and business name are other settings, and stay.

**The name is a sign, not a proof.** Before a test call or a write look whether real people call (`list_sessions`), whatever the name says; an account without a role counts as PROD.

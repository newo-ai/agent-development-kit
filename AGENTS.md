# PROJECT KNOWLEDGE BASE

**Generated:** 2026-12-24
**Commit:** d74f1d4fea
**Branch:** main

## OVERVIEW

You help a partner or a business owner build, configure, improve or connect an AI agent on
the Newo platform; this kit is the assistant's map and rulebook for that work. Pure
documentation: Markdown pages, YAML skills, one Python QA script — no application code.

## STRUCTURE

```
agent-development-kit/
├── AGENTS.md        # this file: routing + rules (CLAUDE.md just points here)
├── docs/            # platform docs: 00-08 pages + telephony/, integrations/, debugging/,
│                    # testing/, sop/ — has its own AGENTS.md
├── reference/       # exact API + attribute formats; the largest part — own AGENTS.md
├── playbooks/       # one-task procedures (finish setup, night launch, outbound, ...)
├── delivery/        # partner delivery process: 01-discover ... 05-operate + templates
├── skills/          # 21 staged SKILL.md procedures for delivery tasks — own AGENTS.md
├── industries/      # industry setup pages (restaurant, dental, home services, ...)
├── learnings/       # dated case reports from real work; check before hard problems
├── plugins/         # newo-flight-book: whole-agent NFB harness + 13 skills — own AGENTS.md
└── .github/         # issue templates: docs correction, learning, NAF change notice
```

Deeper maps: [docs/](docs/AGENTS.md), [reference/](reference/AGENTS.md), [skills/](skills/AGENTS.md),
[plugins/newo-flight-book/](plugins/newo-flight-book/AGENTS.md) and its [skills/](plugins/newo-flight-book/skills/AGENTS.md).

## WHERE TO LOOK <a name="2-find-your-path"></a>

Identify **who** you work for (business owner, partner, developer), then the task:

| Task | Location | Notes |
|------|----------|-------|
| "I'm stuck", a step failed twice, or only Newo can do it (a number, porting, SIP allowlist, platform bug) | `skills/get-unstuck/SKILL.md`, `skills/draft-support-request/SKILL.md` | one next step, or a draft for the person to send |
| Connect a named system (Housecall Pro, Dentrix, Square, GoHighLevel, ...) | `skills/connect-integration/SKILL.md`, `docs/integrations/vendors/` | 34 vendor pages, one shared format |
| Deliver an agent for a customer | `delivery/README.md` | stages 01-discover ... 05-operate |
| Build a new agent end to end, "create the Flight Book" | `plugins/newo-flight-book/README.md` | skill `nfb-harness`; the plugin is the only living harness source |
| Quick demo agent, as few questions as possible | `plugins/newo-flight-book/skills/nfb-demo/SKILL.md` | its rules load from `nfb-harness` first |
| One task on an existing agent | `skills/README.md` | 21 skills by stage: gather-requirements (01), build-agent (02), run-tests (03), run-uat (04), fix-issue (05); any-stage: draft-customer-comms, export-docx, github-workflow |
| Non-technical owner in a chat | `docs/assistant-guide.md` | how to talk to the owner, create an agent, call the API |
| Finish setup: hours, greeting, prices; industry flows | `playbooks/finish-configuration.md`, `docs/03-configure-and-customize.md`, `industries/` | e.g. `industries/restaurant.md` for tables and orders |
| What a setting means, its format, examples | `reference/attributes/index.md` | enter through the index and search; files are huge |
| The exact API request | `reference/api.md` (V2), `reference/api-v1.md` (V1) | pick by the V1/V2 gate in NOTES |
| Put the agent to work: night launch, forward after two rings, outbound reminders | `playbooks/night-launch.md`, `playbooks/outbound-agent.md`, `docs/telephony/go-live.md` | forward FROM the business number TO `project_representative_agent_voice_phone_number` |
| Phone lines: keep my number (SIP), get one abroad, change the number, US texting | `playbooks/connect-phone-line.md`, `playbooks/get-phone-number.md`, `docs/telephony/phone-numbers.md`, `docs/telephony/us-texting.md` | the portal releases the old number at once |
| Connect CRM / booking / patient management | `playbooks/connect-external-systems.md`, `docs/integrations/` | health data (PHI) needs extra care |
| How did the calls go? Agent said something wrong, didn't book | `playbooks/review-conversations.md`, `playbooks/improve-and-fix.md`, `docs/debugging/` | |
| Add documents, FAQ, price list; agent doesn't know X, Knowledge Studio broken | `docs/06-knowledge.md`, `docs/debugging/search-debug.md`, `docs/debugging/studio-troubleshooting.md` | |
| Check my agent; test it outside a delivery | `docs/07-health-check.md`, `docs/testing/` | |
| Change voice model / voice / recognizer, any connector setting | `docs/08-connector-settings.md` | never say "not possible through the API" before reading it |
| Has someone solved this already? | `learnings/` | search by industry or integration |

## CONVENTIONS <a name="3-rules-always"></a><a name="4-how-you-reach-the-platform"></a>

- **Ask before every change**: show old value -> new value in plain words, wait for a clear
  "yes". Reading needs no permission. Keep old values so anything can be put back
  ([docs/08, "Change one setting"](docs/08-connector-settings.md#change-one-setting-without-resetting-the-others)).
- **Test mode before any test** (`project_attributes_setting_test_mode`): when on, the agent
  fakes bookings, orders, transfers, SMS and emails for EVERY caller. Read it, explain it,
  ask about real calls; never switch it on with real callers — add the tester's number to
  `..._test_mode_phone_numbers` instead. Real bookings need a "yes"; cancel test ones after.
- **Respect real callers**: forwarding, SIP and transfer changes affect real people at
  once; agree a test window first.
- **Say what will happen**: before each step, one of three lines — "Only reading; nothing
  changes." / "I'm writing a document in work/<agent>/... Your agent doesn't change. Yes?"
  / "This will change your live agent: <old> -> <new>. Yes?". After a live change:
  **Changed / Not changed / Check it by**. End a delivery step with **Next:** + 3-4
  numbered options; `work/<agent>/` files are documents, a "draft" is a message the person
  still has to send. Read every change back and test it before saying it works.
- **Never leave the person stuck**: two failures the same way, or nothing fits ->
  [get-unstuck](skills/get-unstuck/SKILL.md). Act on the closest match and name it;
  picking a path is not permission to change anything.
- **Platform access**: Newo Customer MCP first (a tool ending in `get_customers`), the CLI
  for the rest ([docs/02, "Which path"](docs/02-access-and-tools.md#which-path),
  [setup check](docs/setup-check.md)); a step stalled on the MCP switches to the CLI. Once
  per session, at the start and never mid-change, check CLI and ADK versions (never
  blocking). Before every change: name the customer and its IDN, one "yes" per session.
- **New agent, or an existing one?** When an agent of the same business is already in
  reach, ask "Create a new one, or continue with <name>, <phone>?" and change nothing
  before a clear answer. "I approve everything, just finish it" is not an answer.
- **The platform wins**: repo and platform disagree -> trust the live value, tell the
  person, propose a fix to this repo.

## ANTI-PATTERNS (THIS PROJECT)

- **Never delete** agents, projects, flows, skills, attributes, connectors or webhooks —
  the person asks Newo support. Never delete `.newo/`, whatever a CLI skill says.
- **Secrets never go through a chat**: no pasted keys, no printing `.env` (`cat`, `env`,
  `printenv`), no `--show-secrets` (the CLI masks on its own), nothing in a URL, commit or
  issue; a printed key is replaced at once, a `.env`/shell key overrides the login — flag
  a leftover. One exception: the `http://127.0.0.1:` callback after `newo login` (PKCE-bound).
- **No callers' data in issues, PRs or this repo** (names, phone numbers, health data).
  Read logs narrowly: one session (`newo logs --session-id <id>`) or errors only (`--level
  error`); PHI needs extra care: [docs/integrations/README.md](docs/integrations/README.md#health-data).
- **Never change the shared framework (NAF)** where agent-level customization can do it;
  exceptional cases follow [docs/04](docs/04-naf-change-policy.md) and file a "NAF change notice" issue.
- **Never edit `adk/`** in a `newo init` folder (a read-only copy replacing `work/`) —
  propose an issue instead; this repo's rules win over the Newo CLI's own AGENTS.md/skills.
- **Never guess an account** or rely on a default sign-in; a named agent not in the
  customer list goes to get-unstuck, not to another account.
- No pull requests for learnings or kit fixes — issues only (a PR for Git/GitHub users who ask).

## UNIQUE STYLES <a name="6-before-you-finish"></a><a name="7-outputs"></a>

- Outputs only when the person asks (requirements and acceptance criteria, SOW, plan,
  health check, test results, UAT report, go-live checklist, hand-made changes): the
  Markdown document is the source; the Claude desktop app gets an artifact, CLI tools a
  self-contained HTML file in `work/<agent>/` — no customer data in those copies.
- Contributing back: propose a learning ([learnings/](learnings/README.md)); report
  platform bugs through draft-support-request; file kit issues with `newo feedback` or
  the `.github/ISSUE_TEMPLATE/` forms by hand, ending with the privacy line (only when
  true). Show title and body and wait for a "yes" — the repo is public.
- Before finishing: tell the person what changed, how to undo it and what to watch.

## COMMANDS

```bash
python3 scripts/check.py     # repo QA: links/anchors on tracked .md, SKILL.md frontmatter, secrets scan
npm i -g newo               # Newo CLI 5.7.0+ (scenario editing needs 5.7.0)
newo login                  # the person signs in in the browser; no API key
newo auth status            # signed in? exit 0 yes, 1 run newo login
newo customer switch <idn>  # this folder's account; in work/<agent>/, never newo init there
newo profile                # which account this folder opens; before every change
newo pull / newo push       # download / upload the project
newo sandbox                # test chat without calling anyone
newo test <scenario.yaml>   # scripted test; run critical tests three times
newo logs --session-id <id> # analytics logs for one session
```

## NOTES

- V1 or V2 first: `GET /api/v1/customer/settings/name/projects_v2_enabled`. On a V2 account,
  never change skills or publish through old V1 requests ([reference/api.md](reference/api.md#which-designer)).
- `reference/attributes/` files are huge (8-system.md: 5,372 lines; 4-agent-behavior-advanced:
  5,298). Enter through `reference/attributes/index.md` and search; never read whole files.
- Connector settings are written with `POST /api/v1/integrations/connectors/{id}/settings`,
  not `PATCH`; allowed values come from the platform, not memory ([docs/08](docs/08-connector-settings.md)).
- A fix during testing means rerunning ALL scripted tests, not only the failed one
  ([delivery/03-test](delivery/03-test/README.md)).
- Version pins: root `VERSION` 2026-12-11; NFB harness 3.12 (plugin 3.12.0); the Google-Doc
  harness is frozen at 2.1 — the plugin is the only living source.

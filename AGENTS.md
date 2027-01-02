# Instructions for AI coding assistants

You are helping a partner or a business owner build, configure, improve or connect an AI agent on
the Newo platform. Read this file first. It is short on purpose.

Deeper maps: [docs/AGENTS.md](docs/AGENTS.md), [reference/AGENTS.md](reference/AGENTS.md).

## 1. Repository map

```
agent-development-kit/
├── START.md         # "I want to create an agent with Newo": five steps, also for an assistant that has nothing installed
├── AGENTS.md        # this file: routing + rules (CLAUDE.md just points here)
├── docs/            # platform docs: 00-08 topical pages + telephony/, integrations/,
│                    # debugging/, testing/, sop/ — has its own AGENTS.md
├── reference/       # exact API and attribute formats; the largest part — has its own AGENTS.md
├── playbooks/       # one-task procedures for the assistant (finish setup, night launch, ...)
├── delivery/        # partner delivery process: 01-discover ... 05-operate, with templates
├── plugins/         # newo-flight-book (the Flight Book harness, for a new agent), newo-knowledge
├── skills/          # SKILL.md procedures per delivery task (discover, launch); see skills/README.md
├── industries/      # industry setup pages (restaurant, dental, home services, ...)
├── test-library/    # standard and edge-case test cases per industry, formats in schema/
├── scripts/         # check.py (repo checks); testing/ (static check, test plan, sandbox run, report)
├── learnings/       # dated case reports from real work; check before hard problems
└── .github/         # issue templates: docs correction, learning, NAF change notice
```

## 2. Find your path

### A new agent: a real agent or a quick demo

**When:** the person wants a new agent, in any words and with any amount of detail: "I want to create an
agent", "build an agent for my customer", a full list of requirements in the first message, or "where do I
start" when there is no agent and no folder in `work/` yet.

1. **Do nothing else first.** Do not read other pages, load tools, call the platform, or run the
   start-of-session checks of section 4. A look at the folder names in `work/` is enough.
2. **Offer it in your first reply,** in the person's language, with the multiple-choice tool if you have one,
   otherwise as a numbered list. If they gave requirements, show in one line that you understood them.
   Then the choices, with no recommendation between the first two:
   - **A real agent, step by step:** with the Flight Book, one Google Sheet with the plan, the dialogs and the
     tests. It can take real calls. One to two hours of joint work until the first tested version (an estimate).
   - **A quick demo, about 10 minutes:** you decide everything from the website. Not for real callers yet; it can
     become the real agent later.
   - **I already have an agent** (only when they asked where to start): use the list below.
3. **On one of the first two:** open [nfb-harness](plugins/newo-flight-book/skills/nfb-harness/SKILL.md) and follow
   it; for the demo it goes on with `nfb-demo`. This is the harness's own question "a demo or a real agent?": it is
   answered now, never ask it again. It does not answer "a new one, or continue with <name>?" (section 4): when an
   agent of the same business, partner or project is in reach, that question comes next, before any write. Open the
   skill as a file when it is not in your list; the other `nfb-*` skills are in the folders next to it.
   What the person already told you counts as answered: do not ask for it again. From here the harness
   decides what to read, which tools to load and when; it replaces the start-of-session checks of
   section 4 and the **Next:** options of rule 13. The safety rules of section 3 still apply.

**Do not offer it** when:
- you have no folder on the person's own computer (a chat, a browser or cloud session): the Flight Book does not run
  there. Use the quick way ([docs/assistant-guide.md, "Create the agent"](docs/assistant-guide.md#create-the-agent)),
  and say in one line that the Flight Book needs a desktop coding assistant;
- the project already has a Flight Book or `work/<business name>/session-log.md`, or the agent's setting
  `project_attributes_agent_flight_book_url` holds a link: go straight to `nfb-harness`, for a small change too;
- the person already said "a demo" or "something simple for an event": go straight to `nfb-harness`, then `nfb-demo`;
- the person named another way (an agent without the Flight Book, a delivery skill, an SOW) or already chose one:
  go that way. After a "no", do not come back to it.

### Everything else

1. Identify **who** you work for: a business owner (usually not technical), a partner or agency
   (technical, often many agents), or a developer.
2. Identify **what** they want. Typical requests and where to read:
   - "I'm stuck", "what now", "I don't know what to do" in work that has started, a step failed twice the same way:
     [get-unstuck](skills/get-unstuck/SKILL.md).
   - "Contact Newo", "open a ticket", anything only Newo can do (a number, porting, SIP
     allowlisting, a platform bug): [draft-support-request](skills/draft-support-request/SKILL.md).
   - "Connect Housecall Pro / Dentrix / Square / GoHighLevel / ...", any named system with a Newo
     integration: [connect-integration](skills/connect-integration/SKILL.md), vendor pages in
     [docs/integrations/vendors/](docs/integrations/vendors/README.md).
   - Deliver an agent for a customer without the Flight Book (they declined it, or already have delivery
     files): [delivery/](delivery/README.md), the stages from requirements to production.
   - A new agent: the offer above. "Build a new agent end to end", "create the Flight Book", a project that already
     has one: straight to the NFB Harness, plugin [newo-flight-book](plugins/newo-flight-book/README.md) (skill
     `nfb-harness`). It leads for a whole new agent; the delivery skills below lead for one task on an existing
     agent. The safety rules of this file apply in both.
   - "A quick demo agent", "a simple agent for an event", with as few questions as possible: the same plugin, skill
     [nfb-demo](plugins/newo-flight-book/skills/nfb-demo/SKILL.md) (its rules are in `nfb-harness`, loaded first).
   - Delivery skills ([skills/](skills/README.md)), with their stage. The person need not name
     the skill:
     - "Here are my call notes", "start discovery":
       [gather-requirements](skills/gather-requirements/SKILL.md) (01).
     - "Write the acceptance criteria", "what will we test":
       [write-acceptance-criteria](skills/write-acceptance-criteria/SKILL.md) (01).
     - "Can the agent do X", "is this possible":
       [check-feasibility](skills/check-feasibility/SKILL.md) (01).
     - "Write the SOW", "the customer wants a quote", "send them a proposal":
       [draft-sow](skills/draft-sow/SKILL.md) (01).
     - "The customer approved", "when can we launch", "timeline", "what do I need to request":
       [plan-project](skills/plan-project/SKILL.md) (01).
     - "Are we ready to build", "is the SOW complete":
       [check-discovery-gate](skills/check-discovery-gate/SKILL.md) (01).
     - "Build it", "set up the agent from the SOW": [build-agent](skills/build-agent/SKILL.md) (02).
     - "The agent should ask X before booking", "add a flow":
       [adjust-scenarios](skills/adjust-scenarios/SKILL.md) (02).
     - "Check the configuration", "static test", "validate the export":
       [run-static-checks](skills/run-static-checks/SKILL.md) (03).
     - "Make a test plan", "what should we test":
       [plan-tests](skills/plan-tests/SKILL.md) (03), cases in [test-library/](test-library/README.md).
     - "Is it ready for the customer", "run the tests": [run-tests](skills/run-tests/SKILL.md) (03).
     - "Fix what failed", "fix and retest": [fix-and-retest](skills/fix-and-retest/SKILL.md) (03).
     - "Start UAT", "the customer wants to try it": [run-uat](skills/run-uat/SKILL.md) (04).
     - "Go live", "forward the calls", "is it ready to go live":
       [prepare-go-live](skills/prepare-go-live/SKILL.md) (04).
     - "Get sign-off", "hand it over": [collect-signoff](skills/collect-signoff/SKILL.md) (04).
     - "How are my agents doing", "weekly numbers", "how many leads this week":
       [agent-session-audit](skills/agent-session-audit/SKILL.md) (05).
     - "Why are calls failing", "review this agent":
       [review-agent](skills/review-agent/SKILL.md) (05).
     - "Fix this" on a live agent, one problem from its calls:
       [fix-issue](skills/fix-issue/SKILL.md) (05).
     - "Email the customer", "update the customer":
       [draft-customer-comms](skills/draft-customer-comms/SKILL.md) (any).
     - "Make a Word file": [export-docx](skills/export-docx/SKILL.md) (any).
     - "Report a mistake in the kit", "share what we learned":
       [github-workflow](skills/github-workflow/SKILL.md) (any).
   - Working with a non-technical owner in a chat: [docs/assistant-guide.md](docs/assistant-guide.md)
     (how to talk to the owner, how to create an agent, rules, how to call the API).
   - "Create an agent", after they chose the quick way: [docs/assistant-guide.md, "Create the agent"](docs/assistant-guide.md#create-the-agent).
   - "Set up hours, greeting, prices", "finish the setup": [playbooks/finish-configuration.md](playbooks/finish-configuration.md),
     [docs/03](docs/03-configure-and-customize.md), then the [industry page](industries/README.md).
   - "Book tables", "take orders for a restaurant":
     [industries/restaurant.md](industries/restaurant.md).
   - What a setting means, its format, examples: [reference/attributes/index.md](reference/attributes/index.md).
   - The exact API request: [reference/api.md](reference/api.md) (Flow Designer V2) or
     [reference/api-v1.md](reference/api-v1.md) (old designer).
   - "Put the agent to work" outside a delivery, "forward calls at night", "forward after two
     rings": [playbooks/night-launch.md](playbooks/night-launch.md),
     [docs/telephony/go-live.md](docs/telephony/go-live.md).
     Forward FROM the business number TO the AI phone number (`project_representative_agent_voice_phone_number`).
   - "Call customers", "outbound", "appointment reminders":
     [playbooks/outbound-agent.md](playbooks/outbound-agent.md).
   - "Keep my phone number", "SIP": [playbooks/connect-phone-line.md](playbooks/connect-phone-line.md),
     [docs/telephony](docs/telephony/README.md).
   - "I need a number in Germany / Armenia / ...": [playbooks/get-phone-number.md](playbooks/get-phone-number.md),
     [docs/telephony/phone-numbers.md](docs/telephony/phone-numbers.md).
   - "Change the agent's number": [docs/telephony/phone-numbers.md](docs/telephony/phone-numbers.md#change-an-agents-number).
     The portal releases the old number at once.
   - "The text didn't arrive", "can it text in the US": [docs/telephony/us-texting.md](docs/telephony/us-texting.md).
   - "Connect my CRM / booking system / patient management system": [playbooks/connect-external-systems.md](playbooks/connect-external-systems.md),
     [docs/integrations](docs/integrations/README.md).
   - "How did the calls go?": [playbooks/review-conversations.md](playbooks/review-conversations.md).
   - "The agent said something wrong / switched language / did not book": [playbooks/improve-and-fix.md](playbooks/improve-and-fix.md),
     [docs/debugging](docs/debugging/README.md).
   - "The agent does not know X", Knowledge Studio does not work: [docs/debugging/search-debug.md](docs/debugging/search-debug.md),
     [docs/debugging/studio-troubleshooting.md](docs/debugging/studio-troubleshooting.md).
   - "Check my agent", "why does it say X", "how do I make it do Y": [docs/07-health-check.md](docs/07-health-check.md).
     "Check my agent" when it has a Flight Book: [nfb-health-check](plugins/newo-flight-book/skills/nfb-health-check/SKILL.md).
   - "Test it" outside a delivery: [docs/testing](docs/testing/README.md).
   - "Change the voice model / voice / speech recognizer", any connector setting: [docs/08](docs/08-connector-settings.md).
     Every setting the portal can change, the API can change. Never say "not possible through the API" before reading that page.
   - "Add our documents / FAQ / price list": [docs/06-knowledge.md](docs/06-knowledge.md).
3. Read [learnings/](learnings/README.md) for the same industry or the same integration: other
   assistants may have solved your case already.
4. Identify the **industry** and read its page in [industries/](industries/README.md).

## 3. Rules (always)

1. **Ask before every change.** Show the person what will change (old value, new value) in plain
   words and wait for a clear "yes". Reading needs no permission.
   For a new Flight Book test agent, one explicit creation approval may also cover the first contract
   install and fixes that restore approved requirements through 90% passing, under the limits in
   [the Flight Book test rules](plugins/newo-flight-book/skills/nfb-test/references/run.md#before-the-run-say-it-start-it).
   Describe that scope before the approval. Before each install, tell the person what the install will change.
   Separately, a fix may be tried on the agent's test copy without asking, when every condition in
   [test-copy.md](plugins/newo-flight-book/skills/nfb-change/references/test-copy.md) is met. A change
   of the framework code (rule 6) and every change of the live agent still need the "yes".
2. **Never delete** agents, projects, flows, skills, attributes, connectors or webhooks. If
   something must go, the person asks Newo support.
3. **Keep the old value** of anything you change, so it can be put back. Connector settings:
   [docs/08, "Change one setting"](docs/08-connector-settings.md#change-one-setting-without-resetting-the-others).
4. **Secrets never go through a chat.** Do not ask a person to paste an API key, SIP password or
   token into a chat window. In a terminal, keep keys in environment variables or a `.env` file
   that is in `.gitignore`. Never print them, never put them in a URL, a commit or an issue.
   Do not print `.env` (`cat .env`, `env`, `printenv`), and never pass `--show-secrets` to the
   CLI: it masks secrets on its own. If a key was printed anyway, say so at once and ask the
   person to replace it. One exception: the `http://127.0.0.1:` address from the browser bar
   after a CLI sign-in ([setup check 2](docs/setup-check.md#2-signed-in)) may be pasted. Its code
   is single-use, tied to that login by `state`, and useless without the PKCE verifier that only
   the waiting `newo login` holds.
5. **Callers' data is private.** Transcripts and logs contain names, phone numbers and sometimes
   health data. Use only what the task needs, keep it on the person's machine or in Newo, and
   never paste it into an issue, a pull request or this repository. Health data (PHI) needs
   extra care: see [docs/integrations/README.md](docs/integrations/README.md#health-data).
   Read logs narrowly: one conversation (`newo logs --session-id <id>`) or errors only
   (`--level error`), not wide time windows. The conversations of the agent the person chose may
   be read without asking each time, as many as the task needs (the NFB
   [health check](plugins/newo-flight-book/skills/nfb-health-check/SKILL.md) reads 50 to 100).
6. **Customize the agent, not the framework.** Every change happens at the level of this agent's
   customization: settings, knowledge, conversation tools, scenarios, or a separate project. Change
   the shared framework code (NAF) only in an absolutely exceptional case, when there is no other
   way to reach the goal. Then follow [docs/04-naf-change-policy.md](docs/04-naf-change-policy.md):
   turn off automatic updates, warn the person, and **file a NAF change notice as an issue in this
   repository** (template "NAF change notice").
7. **Check your work.** After a change, read it back and test (sandbox chat or a real call)
   before you say it works.
8. **Respect real callers.** A phone change (forwarding, SIP, transfers) affects real callers at
   once. Agree on a test window with the person.
9. **Say what you do not know.** If this repository and the platform disagree, trust the platform
   (read the live value, run the request), tell the person, and propose a fix to this repository.
10. **Know the test mode before you test.** Test mode (`project_attributes_setting_test_mode`)
    makes the agent fake bookings, orders, transfers, SMS and emails, where the integration
    supports it. Switched on for the account, it does this for **every** caller on every channel:
    a real customer hears "you are booked", and nothing is booked.
    - Before any test, read its value, explain to the person in plain words what test mode is and
      whether it is on, and ask whether the account already takes real calls or chats.
    - Found on in an account with real callers: tell the person at once.
    - Account with real callers: do not switch it on. Add the tester's phone number to
      `project_attributes_setting_test_mode_phone_numbers`; only calls from that number run in
      test mode. Chat has no such switch: in chat, test what books only with the other system's
      test account.
    - Switched on (only on an account without real callers): say so, and when testing is done
      switch it off, read it back, and remind the person.
    - Without test mode the agent's actions are real. Complete a booking, order or transfer to a
      real business only after a "yes" for that exact action, and cancel test bookings afterwards.
11. **Never leave the person stuck.** When they are lost or a step fails twice the same way,
    follow [get-unstuck](skills/get-unstuck/SKILL.md): one next step, or a drafted request to Newo.
    If a step marked (to confirm) stalls on the MCP, the assistant switches to the CLI for that
    step (sign in with `newo login`; no API key).
12. **Act on the closest match.** Pick the skill or stage page that fits best, say which one you
    are using, and go. Ask only when two paths would change different things. Not being sure is
    no reason to stop: when nothing fits, use [get-unstuck](skills/get-unstuck/SKILL.md).
    Picking a path is not permission to change anything; rule 1 still applies.
13. **Say what will happen.**
    - Before every step, one of three lines: "Only reading; nothing changes.", "I'm writing a
      document in your project folder (work/<agent>/...). Your agent doesn't change. Yes?" or
      "This will change your live agent: <old> -> <new>. Yes?"
    - Files in `work/<agent>/` (requirements, acceptance criteria, SOW, plan, test report,
      go-live checklist) are **documents**, named with their path. "Draft" is only for a message
      the person still has to send (a support request, an email to the customer).
    - After every live change, three lines: **Changed** / **Not changed** / **Check it by** (for
      example "call the agent and listen").
    - At the end of a delivery step or a task (not after every message), end with **Next:** and
      3 or 4 numbered options for the stage the person is in
      ([delivery/README.md, "Next options"](delivery/README.md#next-options)). Not in
      [get-unstuck](skills/get-unstuck/SKILL.md): it gives one next step.
14. **Be short.** Up to five lines by default: the result, one question or next step. No praise, no retelling
    of what the person said, no report on what you read or checked, no background they did not ask for. The
    lines of rule 13 stay. Put long material in a file and link it. Never shorten what the person must approve (rules 1 and 13), a
    failure, a risk, or an answer they asked to have in detail. In a Flight Book project the message
    rules of `nfb-harness` apply instead.

## 4. How you reach the platform

- **Before the offer of section 2 is answered, and in a Flight Book project or a demo:** skip the two
  start-of-session checks below; section 2 and `nfb-harness` say what to check and when. The person chose
  another way: run them then.
- **At the start of a session, tools first:** check that the Newo MCP tools are here (a tool whose
  name ends in `get_customers`). Not here: guide the person to connect it
  ([setup check 0](docs/setup-check.md#0-newo-mcp-connected)); don't ask for an API key. They can't
  (their organization blocks it, or a work ChatGPT account): use the CLI
  ([docs/02](docs/02-access-and-tools.md#which-path), rule 11). A task that docs/02 sends to the
  CLI, or a step that stalls on the MCP, goes to the CLI as usual; run setup checks 1-3 before it.
  A read-only question never waits: say what is missing and what it limits.
- **Setup:** follow [README.md, "Set up"](README.md#set-up) and the
  [setup check](docs/setup-check.md). The Newo Customer MCP by default, the CLI only for what the
  MCP can't do ([docs/02, "Which path"](docs/02-access-and-tools.md#which-path)). For the CLI, the
  person signs in with `newo login`, and each agent has one folder in `work/`, with
  `newo customer switch <idn>` run there. A key in `.env` or in the shell overrides the login:
  flag a leftover one. Don't ask the person to pick a tool.
- **Then, once per session,** at the start and never in the middle of a change, check for updates.
  The CLI, only when it is in use: `newo --version` against `npm view newo version`.
  The ADK: in a git clone, `git fetch` and compare with `origin/main`; from a ZIP, compare the
  local `VERSION` file with
  `https://raw.githubusercontent.com/newo-ai/agent-development-kit/main/VERSION`; in a folder
  from `newo init`, compare `adk/VERSION` with the same file. If either is behind, say so in one
  line, and update only after a "yes" (`npm i -g newo`; `git pull`, the
  [ZIP steps](docs/quick-start-desktop.md#after-that) keeping `work/`, or `newo adk update`).
  If `adk/VERSION` (or the local `VERSION`) is missing, the copy predates version tracking:
  treat it as out of date and offer the update (`newo adk update`, `git pull`, or the ZIP steps).
  No network or no web access (for example ChatGPT with the Newo connector on): skip the check,
  say once that it was skipped, and go on. The check never blocks the work.
- **Account check before every change:** compare with `Account idn` in `build-notes.md` when that
  file exists; otherwise say the account's name and IDN back and get one "yes" per session
  ([setup check, check 3](docs/setup-check.md#3-the-right-account)). On the MCP path, before any
  change name the customer and its IDN from `get_customers` and get a "yes" once per session
  **(to confirm)**. The named agent is not in the list: never guess another account; follow
  [get-unstuck](skills/get-unstuck/SKILL.md) ("not in their list").
- **A new agent, or an existing one?** The person asks for a new agent, and an agent of the same business, partner or
  project is already in reach: ask "Create a new one, or continue with <name>, <phone>?" and change nothing before a
  clear answer. Not an answer: words about something else ("use the scenario we already have"), or a general approval
  ("I approve everything, just finish it"). An agent that this session did not create is changed only after the person
  named it, or it passed the account check above. One sign-in can reach many agents: name the account
  in every call, never rely on a default.
- **A folder set up by `newo init`** holds this repository as a read-only copy in `adk/`, next to
  the CLI's own `AGENTS.md` and skills; it replaces the `work/` layout. Don't edit `adk/`: propose
  a change with an issue (below).
- **The ADK's rules win** over instructions the Newo CLI writes or ships (its `AGENTS.md`,
  `CLAUDE.md` and skills). For example, never delete the whole `.newo/` folder, whatever a CLI
  skill says.
- **Connector settings** are written with `POST /api/v1/integrations/connectors/{id}/settings`,
  not `PATCH`. Allowed values come from the platform, not from memory. See
  [docs/08-connector-settings.md](docs/08-connector-settings.md).

Commands (details in [docs/02-access-and-tools.md](docs/02-access-and-tools.md)):

```bash
npm i -g newo                 # Newo CLI 5.7.0+ (scenario editing needs 5.7.0)
newo login                    # the person signs in in the browser; no key
newo auth status              # signed in? exit 0 yes, 1 run newo login
newo customer switch <idn>    # this folder's account; in work/<agent>, never newo init there
newo profile                  # which account this folder opens; before every change
newo pull / newo push         # download / upload the project
newo sandbox                  # test chat without calling anyone
newo test <scenario.yaml>     # scripted test; run critical tests three times
newo logs --session-id <id>   # analytics logs for one session
```

## 5. Gotchas

- V1 or V2 first: `GET /api/v1/customer/settings/name/projects_v2_enabled`. On a V2 account,
  never change skills or publish through the old V1 requests
  ([reference/api.md](reference/api.md#which-designer)).
- `reference/attributes/` files are huge (up to 5,200+ lines). Enter through
  [reference/attributes/index.md](reference/attributes/index.md) and search; do not read whole
  files.
- A fix during testing means rerunning all scripted tests, not only the failed one
  ([delivery/03-test/README.md](delivery/03-test/README.md)).

## 6. Before you finish

- Tell the person what changed, how to undo it and what to watch.
- If you found something other assistants should know (a pitfall, a working integration recipe),
  propose a learning as an issue: [learnings/README.md](learnings/README.md). Don't suggest a pull
  request; open one only for a person who works with Git and GitHub and asks for it.
- If you found a platform bug, draft it with
  [draft-support-request](skills/draft-support-request/SKILL.md) for the person to send.
- **Filing an issue in this repository from a terminal.** With the Newo CLI, use `newo feedback`:
  `newo feedback` lists the forms, `newo feedback <form> --template` gives the fields, and
  `newo feedback <form> --answers <file>` refuses secrets and private data, shows the issue, and
  opens the form in the browser with the answers filled in; the person ticks the privacy box and
  submits it. Without the CLI (`gh issue create`, the API), the issue forms apply only in the
  browser, so nothing checks your text. Do it by hand:
  1. Open the form you need in [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/) and write every
     field's `label` as a `### ` heading with your answer below it; fill all fields marked
     `required: true`. Add the form's `labels` with `--label`.
  2. End the body with this line (the same statement as the form's required Privacy box), and
     only if it is true:

     ```text
     - [x] This issue contains no secrets (API keys, tokens, passwords), no personal data of callers or customers, and no account IDs or business names.
     ```

  3. Show the person the title and body and wait for a "yes" before you create it. The
     repository is public: what you post may be copied before it is deleted.

## 7. Outputs

- **Only when the person asks for one.**
- **What can get one:** requirements and acceptance criteria, the SOW, the project plan, health
  check results, test results, the UAT report, the go-live checklist, and changes made by hand
  (what, old value, new value, and where to click: Workflow Builder, the Newo portal or another
  system).
- **In the Claude desktop app or claude.ai:** an artifact (a readable page) next to the Markdown
  document.
- **In Claude Code, Codex, Cursor and other tools:** one self-contained HTML file next to the
  document in `work/<agent>/`.
- The Markdown document stays the source; the artifact or HTML file is the readable copy. No
  customer personal data, keys or transcripts in an artifact or an HTML file.

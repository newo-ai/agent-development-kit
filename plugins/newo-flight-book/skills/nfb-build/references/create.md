# Create the agent and check it came up

## 6. Build the agent
Tell the user in one line what you are about to do. The "yes" on the notes and the creation "yes" (§6.1) cover
the first setup: everything on the list shown with the creation question ("Right after creation" and the knowledge,
§6.1) then runs without further questions. On this test agent it also covers the contract layer made from the approved dialogs, and the fixes of your own test runs, until 90% (`../../nfb-test/references/run.md`, "Before the run"): one "yes" for the whole cycle. Every other later change needs its own "yes".
### 6.1 Create
- **Only through Knowledge Studio (MCP)**: with the user's explicit "yes" to creating the agent (a new Newo account with its own phone number) and to Newo's [Terms of Service](https://newo.ai/terms-of-service) and [Privacy Policy](https://newo.ai/privacy-policy), call `create_agent` **once**.
  - _It was asked already._ The user chose one of the three ways (`../../nfb-discovery/references/first-question.md`): that choice is the "yes" to the account, its number, both documents, the setup, the tests within the free units and the fixes. Ask nothing again; tell the rest of the setup list as information. The next points are for an agent that came here another way.
  - _One question, not three._ Look whether the business already has an agent (`whoami`, the Agents tab, the user's Drive); it is not clear whether they want a new one or that one: `../../nfb-harness/references/which-agent.md` first. Then put everything the "yes" must cover into one message: a new account, the country of its phone number (say here when the business's own country has none), the terms, the setup list, **the tests by text and by automatic calls, and the fixes**. The message always names the first contract install, the tests, the fixes and the temporary timeouts as described below. Asking again because a part was missing is your mistake, not the user's work.
  - _Both documents as links._ Nobody can accept a text they cannot open. The message that asks for the "yes" holds **a working link to each document**, in the message itself, right before the question: "By saying yes you accept Newo's [Terms of Service](https://newo.ai/terms-of-service) and [Privacy Policy](https://newo.ai/privacy-policy)." Buttons and question windows often show no links, so a mention only there is not enough; in a client that shows no links at all, write the two addresses in full. Open both addresses before you send the message; one does not open: find the current one at the bottom of https://newo.ai, never ask for the "yes" without it. This holds for every "yes" to a new account: the agent, a demo agent.
  - _The tests go into the same "yes"._ Say it in the user's language: "Then I install the first contract from your approved dialogs and test the agent myself: first by text, then with automatic calls, in which Knowledge Studio plays your customers, several at the same time. You do not have to test by hand. I fix it on this test agent until at least 90% of the agreed conversations are good, without asking you at each step, and I list every fix for you (while I test, an unfinished chat closes after one to three minutes; I put that back afterwards). The first 50 units of the account are free. A build with voice usually needs 60 to 120 units until it is good (an estimate), and Knowledge Studio charges its automatic test calls by the minute (about $<sum> for this build, an estimate from its price page). So please add a card in both now, with a limit of <n> units and $<m> for the tests: then I work through to the end without stopping. Until it is there I go on with the free units. I come back with questions about your business, when something fails three times, at that limit, and before real callers reach it." The "yes" covers the units and the sum up to the limits it names, and nothing above them. No card or no limit named: the free units and the sign-up bonus only. Buttons: **"Yes, create it" (recommended)**, "Not yet". **One new account only: the agent.** No second agent and no second phone number are created for the test calls (`../../nfb-test/references/test-caller.md`).
  - _Cost._ Do not call the account "paid" or "free". If the user asks about cost, point them to Newo's current price list, or draft the question to Newo support. Do say once, after the creation: "The first 50 units (a call of up to 3 minutes is 1 unit, tests included) are free; after that the agent needs a payment card to keep answering" (`../../nfb-test/references/free-units.md`). A local number outside the five countries (§6.8) is paid: say so before the user chooses it.
  - _The call._ Call `create_agent`, WITHOUT the `organization` field (it creates a new Knowledge Studio organization for this business and the agent in it, in one call; the result carries `organization_id`), with
  a fixed `idempotency_key`, `technical_owner_emails` only when the user's Newo login e-mail differs from the e-mail they signed in to Knowledge Studio with (never repeat the sign-in e-mail: creation fails with "The owner cannot also be a technical owner"; with the same login the user is already the owner), the website (or `business_facts` when there is no site: facts only, no orders such as "collect name and phone") and the industry **Support** (`support_industry`; always, whatever the functions, booking-first included; a temporary rule, until Studio drops the industry choice or a unified pack exists; for booking switch the contract to the appointment pack after creation, §1;
  the functions are set up after creation). Follow
  `get_agent_creation` until it ends and tell the user what the creator is researching. Take the IDN from the result and write it
  into the notes and the sheet header.
  - _Template check._ Check that the agent was born on the Newo template: `newo_request` GET `/api/v3/designer/customer-links` shows project `naf` with registry `production_mul`.
  - _Path._ **All setup and checks after creation go through the Knowledge Studio connector; `get_agent_contract` there reads the installed contract** (`../../nfb-harness/references/platform-tools.md`): `newo_request` makes any v1/v3 Newo API request for this organization's own agent (settings, connectors, sessions, logs, project versions; no DELETE; the key stays in Studio), and `reinstall_agent` runs `cv2_install` through the `system`/`system` connector. API reference: https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md (`api-v1.md` when `projects_v2_enabled` is off). The Newo platform's own MCP is not needed: never ask for it.
  - _Rights._ Without "Full Newo access" the connector reads only a short list of non-secret settings; other reads and every change need it. It is ticked by default at the first sign-in and applies to the organization `create_agent` created too, so never ask for a second sign-in. Only if a call returns `forbidden_scope` (the user unticked it), ask the user once to reconnect, keep "All my organizations, including future ones" and leave "Full Newo access" ticked.
  - _No questions about access._ **Access to the new agent is never a question for the user.** Every change needs the user's confirmation. For a new test agent, show the full "Right after creation" list below in the creation question (§6 intro) and get one "yes" for it; after that, ask before each further change, except the fixes of your test runs. Never print a key or token, write it to a file or log, or show it in the chat. Tell the user one line: "I work on the new agent through Knowledge Studio."
**Name and number at once.** As soon as `get_agent_creation` ends, tell the user the agent's name, its ID and its phone number in one message, without being asked: "Your agent is here: Mia, C_NE_…, +1 …. It does not know your business yet. I am teaching it now and will tell you when it is worth a call."

**The payment methods come next, in the same turn** (step 5.1a): fill row 5.1a of the plan with the links to both accounts, the agent and Knowledge Studio, and ask the user in one short message to attach a payment method in both. Text, links and answers to questions: `payment-methods.md`. Then go on working.

**The user's test calls come last.** Do not ask for a call right after the creation: the agent is not ready, and an early call only confuses. Go on without asking for one:

(1) the settings of "Right after creation" below, the routing directory included when the agent routes calls;

(2) the knowledge into the AKB (§6.5);

(3) the contract layer (`../../nfb-design/references/method-checklist.md`, steps 4 and 5): show in a few lines what it changes, install it (the creation "yes" covers it on this test agent; no such "yes" named it: ask now), check R and the contract check (`../SKILL.md`, row 11b);

(4) two or three cases of your own through the sandbox chat connector (§8.2): the greeting, one knowledge question, one step of the main function;

(4a) the user's first call, one web call with a button, once, when its conditions are met (`../../nfb-test/references/run.md`, §8.4a), while you go on;

(5) the Test Cases tab filled, one row per sample dialog (step 5.2), and the test run (step 5.3).

_When to ask for the first test call._ When the automatic runs are at 80% Success A + B (§8.3), never before the contract is set up (check R and the contract check passed) and the Test Cases tab is filled. Then give the phone number (`agent_phone_number` of the `newo_voice` connector) and one case with a link to its row: "Call +1 ..., say «...». The agent should answer «...» and then ..."

**Right after creation, covered by the creation "yes".** A test agent must not keep these creator defaults; each is a check in §7.
(1) `project_attributes_setting_transfer_call_enabled` = `True` when the plan has transfers (check M). (2) The business's
own phone numbers out of every connector setting (`get_connectors`: bypass, emergency) and every other setting, replaced
by the testers' main number (check N). (3) No recording notice in the greeting (§6.3). (4) HIPAA mode for a medical or
dental practice, and `test_mode` = `True` (§6.6). (5) The voice standard (§6.7) and the languages on the voice connectors (§6.9). (6) The routing directory and the other
settings from the notes (§6.3–§6.5), and at level 3 the mock project, installed and connected but not tried in a chat yet (`../../nfb-data/references/mock-project.md`, steps 1 to 6). (7) The account setup, once, after the last of these writes (`../../nfb-harness/references/platform-tools.md`, "The account setup"; it installs the contract too), then read every value back (check O)
and run the checks that do not need the contract layer (A to Q, AL); R and the others follow after the layer (`../SKILL.md`, row 12). Then report once, in five lines. Changing a creator default on this list needs no second "yes" and is not
a template defect. Never create the agent with the Newo MCP `create_customer`: only the Knowledge Studio path is checked to give the Newo template. If the Knowledge Studio MCP cannot be connected, offer the Knowledge Studio web app (next point); never fall back to `create_customer` or ask for access to a creator account.
**Functions into the contract, after creation.** The Creator gives one support scenario; build the rest from the functions in the notes (§2.4), as an account layer, in their order. The starting function is the starting scenario (e.g. lead capture, its fields, no knowledge lookup, exiting through a gate that also passes on "declined", then help). Support with verification gets its tools: verify the caller and read their record (mock with fictional records in phase 1, §3.2). Sales gets lead capture and its target action. Every function must be visible in the contract as a scenario or a tool before the first test run (check R).
- **In Knowledge Studio (web app)**, when the MCP cannot be connected: the user creates the agent there and gives you the IDN. This also gives the Newo template; check it with `newo_request` GET `/api/v3/designer/customer-links` as above.
- **On an existing account.** It takes real calls: the live-agent rule applies (§0.1), stop. Otherwise there are two cases, and the user says which:
  - _The agent on it stays and changes:_ never empty or delete anything. Read the settings, the connectors and the knowledge topics,
    and save the old values in `build-notes.md`. Show the user one list, old value → new value, and change only what they
    say "yes" to (a fix tried on the test copy of a working agent needs no "yes": `../../nfb-change/references/test-copy.md`).
  - _The account is given for **another** agent:_ everything of the earlier agent goes, then everything is filled again. Conditions, the question to the user and the order: `clean-account.md`.

  In both cases what can only be removed by deleting it goes to Newo support, sent by the user; make no test call while an old
  phone number or e-mail is still active (check N).
### 6.2 Check it came up (5–10 minutes after creation)
| Setting | Expected |
|---|---|
| `project_business_industry` | the industry chosen |
| `project_attributes_private_dynamic_cv2_install_report` | JSON with `"installed": true` |
| `project_attributes_setting_cv2_mode` | `on` |
The install report is a hidden setting: `newo_request` shows it as `***`, `get_agent_contract` of Knowledge Studio with `part: "install_report"` shows it. Read also `installed` in the checks of `get_agent_creation`. Its `contract` and `scenario` can be `false` on an agent that works and has an account layer, so prove the scenario by one chat.
If not: send the global event `cv2_install` to the connector `system` / `system` (`reinstall_agent` of the Knowledge Studio connector, or `send_global_agent_event`; sent through a sandbox connector it does nothing and the log says "Subscriptions not found"), wait a minute, read again; if still wrong, stop and send Newo the IDN and
the report. Never fix the framework code.

---
Where the § references lead (open one only when the step needs it):
- §1: `../../nfb-harness/references/agent-anatomy.md`
- §2.4: `../../nfb-discovery/references/calls-and-scope.md`
- §3.2: `../../nfb-plan/references/phases-and-levels.md`
- §6: `../SKILL.md`
- §6.3, §6.4, §6.6: `settings.md`
- §6.5: `../../nfb-data/references/knowledge.md`
- §6.7, §6.9: `voice-and-languages.md`
- §6.8: `phone-number.md`
- §7: `checks-a-r.md`
- §8.2: `../../nfb-test/references/run.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AV: `checks-from-runs.md`

# Create the agent and check it came up

> **Pack note** (C7): §6.1 and §0.4 put the first call before the full contract, but the "Functions into the contract" paragraph and check R want every function in the contract before the first test call. Treat the first call as a smoke call. Pass check R before the first graded run.

> **Pack note** (C15): item (6) puts the routing directory before the first call; §0.4 puts it after. Do it before only if routing is the main function of phase 1.

## 6. Build the agent
Tell the user in one line what you are about to do. The "yes" on the notes and the creation "yes" (§6.1) cover
the first setup: everything on the list shown with the creation question ("Right after creation" and the knowledge,
§6.1) then runs without further questions. Every later change, the contract layer included, needs its own "yes".
### 6.1 Create
- **Only through Knowledge Studio (MCP)**: with the user's explicit "yes" to creating the agent (a new Newo account with its own phone number) and to Newo's Terms of Service and Privacy Policy, call `create_agent` **once**.
  - _Cost._ Do not call the account "paid" or "free". If the user asks about cost, point them to Newo's current price list, or draft the question to Newo support. A local number outside the five countries (§6.8) and the AI assessor (§8.2b) are paid: say so before the user chooses them.
  - _The call._ Call `create_agent`, WITHOUT the `organization` field (it creates a new Knowledge Studio organization for this business and the agent in it, in one call; the result carries `organization_id`), with
  a fixed `idempotency_key`, `technical_owner_emails` only when the user's Newo login e-mail differs from the e-mail they signed in to Knowledge Studio with (never repeat the sign-in e-mail: creation fails with "The owner cannot also be a technical owner"; with the same login the user is already the owner and the Newo MCP sees the agent), the website (or `business_facts` when there is no site) and the industry **Support** (`support_industry`; always, whatever the functions, booking-first included; a temporary rule, until Studio drops the industry choice or a unified pack exists; for booking switch the contract to the appointment pack after creation, §1;
  the functions are set up after creation). Follow
  `get_agent_creation` until it ends and tell the user what the creator is researching. Take the IDN from the result and write it
  into the notes and the sheet header.
  - _Template check._ Check that the agent was born on the Newo template: `newo_request` GET `/api/v3/designer/customer-links` shows project `naf` with registry `production_mul`.
  - _Path._ **All setup and checks after creation go through the Knowledge Studio connector; no separate Newo MCP connector is needed**: `newo_request` makes any v1/v3 Newo API request for this organization's own agent (settings, connectors, sessions, logs, project versions; no DELETE; the key stays in Studio), and `reinstall_agent` runs `cv2_install` through the `system`/`system` connector. API reference: https://github.com/newo-ai/agent-development-kit/blob/main/reference/api.md (`api-v1.md` when `projects_v2_enabled` is off). Use the Newo MCP only if the user already has it and it sees the agent.
  - _Rights._ Without "Full Newo access" the connector reads only a short list of non-secret settings; other reads and every change need it. With "New organization" it is ticked by default at the first sign-in and applies to the organization `create_agent` created, so never ask for a second sign-in. Only if a call returns `forbidden_scope` (the user unticked it), ask the user once to reconnect, choose the organization `create_agent` created (not "New organization": a new connection does not reach the organizations the old one created) and tick "Full Newo access".
  - _No questions about access._ **Access to the new agent is never a question for the user.** Every change needs the user's confirmation. For a new test agent, show the full "Right after creation" list below in the creation question (§6 intro) and get one "yes" for it; after that, ask before each further change. Never print a key or token, write it to a file or log, or show it in the chat. Tell the user one line: "I work on the new agent through Knowledge Studio."
**The first call comes first**. As soon as `get_agent_creation` ends, without asking:

(1) the settings of "Right after creation" below;

(2) the knowledge into the AKB (§6.5);

(3) two or three smoke cases through the sandbox chat connector (§8.2): the greeting, one knowledge question, one step of the main function;

(4) give the user the agent's phone number (`agent_phone_number` of the `newo_voice` connector) and one test case in the same message: "Call +1 ..., say «...». The agent should answer «...» and then ..." (the target behavior), with a link to that row of the Test cases tab if the sheet already exists;

(5) after the user's first call, continue by the plan (the project sheet, the contract, the other tests).

_Rule._ Never delay the first call to build the project sheet, the full contract or the test suite.

**Right after creation, covered by the creation "yes".** A test agent must not keep these creator defaults; each is a check in §7.
(1) `project_attributes_setting_transfer_call_enabled` = `True` when the plan has transfers (check M). (2) The business's
own phone numbers out of every connector setting (`get_connectors`: bypass, emergency) and every other setting, replaced
by the testers' main number (check N). (3) No recording notice in the greeting (§6.3). (4) HIPAA mode for a medical or
dental practice, and `test_mode` = `True` (§6.6). (5) The voice standard (§6.7) and the languages on the voice connectors (§6.9). (6) The routing directory and the other
settings from the notes (§6.3–§6.5), and at level 3 the mock project (`../../nfb-data/references/mock-project.md`). (7) `reinstall_agent` (`cv2_install` through `system`/`system`), then read every value back (check O)
and run checks A–R. Then report once, in five lines. Changing a creator default on this list needs no second "yes" and is not
a template defect. Never create the agent with the Newo MCP `create_customer`: only the Knowledge Studio path is checked to give the Newo template. If the Knowledge Studio MCP cannot be connected, offer the Knowledge Studio web app (next point); never fall back to `create_customer` or ask for access to a creator account.
**Functions into the contract, after creation.** The Creator gives one support scenario; build the rest from the functions in the notes (§2.4), as an account layer, in their order. The starting function is the starting scenario (e.g. lead capture, its fields, no knowledge lookup, exiting through a gate that also passes on "declined", then help). Support with verification gets its tools: verify the caller and read their record (mock with fictional records in phase 1, §3.2). Sales gets lead capture and its target action. Every function must be visible in the contract as a scenario or a tool before the first test call (check R).
- **In Knowledge Studio (web app)**, when the MCP cannot be connected: the user creates the agent there and gives you the IDN. This also gives the Newo template; check it with `newo_request` GET `/api/v3/designer/customer-links` as above.
- **On an existing account** (a bench or a re-build): **never wipe or delete anything.** If it takes real
  calls, the live-agent rule applies (§0.1): stop. Otherwise read the settings, the connectors and the knowledge topics,
  and save the old values in `build-notes.md`. Show the user one list, old value → new value, and change only what they
  say "yes" to. Search for what is left of the account's previous life (names, greetings, e-mails, phone numbers).
  What can only be removed by deleting it goes to Newo support, sent by the user; make no test call while an old
  phone number or e-mail is still active (check N).
### 6.2 Check it came up (5–10 minutes after creation)
| Setting | Expected |
|---|---|
| `project_business_industry` | the industry chosen |
| `project_attributes_private_dynamic_cv2_install_report` | JSON with `"installed": true` |
| `project_attributes_setting_cv2_mode` | `on` |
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
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AO: `checks-from-runs.md`

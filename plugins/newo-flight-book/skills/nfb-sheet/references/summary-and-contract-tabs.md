# Executive Summary and Contract Design tabs

Both tabs follow the look in `look.md` and are copied from the template, never built from scratch.

## Executive Summary (the first tab)

The one page a client, a manager or a new team member reads first: what this project is, where it stands, how reliable the agent is, and whom to call. Keep it short and current: update it in the same turn as a stage change, a test run, a go-live or a new agent.

_Layout._ A1 `Executive Summary · <Business name>`. A2 one grey line: "Read this tab first. Numbers in bold come from formulas or from the run named next to them." Then three columns, `Item | Value | Source, as of`, grouped in section rows (bone, 12 pt). Column C says where a value comes from (a formula, a tab and range, the platform on a date), so a reader can check it. A value not known yet is `N/A`, never a guess.

| Section | Items |
|---|---|
| Project | Client (the business). Vendor (who builds the agent: Newo or a partner). Agent type, in 3-4 words (`Primary IVR`, `Sales support`, `Medical booking`, `Outbound collection`; the first word `Demo` only for an agent of `nfb-demo`, because `tools/book_check.py` then skips tabs). Industry. Channels (phone, web chat, SMS). Languages. Phase 1 scope (the call reasons phase 1 covers, one line). |
| Dates | Project start. Requirements agreed. First test run. Planned go-live. Actual go-live. |
| Status | Current stage and step (formula from the Implementation Plan's current step). Overall progress (formula from the plan's overall percent). Next milestone and its date. Open decisions (formula: the count of OPEN requirements). Biggest risk, one line. |
| Reliability | Last test run: Success rate (A+B) and Fail rate, the run's date and a link to its column in Test Cases. Production: Success rate (A+B) over the last 7 days, or N/A before go-live. Live calls in the last 24 hours and in the last 7 days (the production agent's sessions on the platform, with the time you counted them). |
| Agents | Production agent: IDN and the public phone number to call it. Test or staging agents: IDN and phone. The assessor (the user's test agent): five rows, below. Each agent as on the Agents tab, which holds the full list. |
| Contacts | Main client contact (name, role, e-mail). Main vendor contact (name, role, e-mail). Others are on the Working Group tab. |
| Links | Website. Knowledge base. Harness version (formula from the plan's header). Last updated: date and who. |

_The assessor fields._ Five rows in the Agents section, right after the tested agent's. A program or an agent finds the value cell (column B) by its named range, or by the label in column A, never by the row number: rows move.

| Label (column A) | Named range | Value |
|---|---|---|
| `Assessor status` | `assessor_status` | `none`, `creating` or `ready` (drop-down; lower case) |
| `Assessor name` | `assessor_name` | its name in the Newo platform |
| `Assessor IDN` | `assessor_idn` | `C_NE_…` |
| `Assessor phone` | `assessor_phone` | E.164, from its voice connector |
| `Assessor Studio organization ID` | `assessor_studio_organization_id` | the UUID `start_assessor_run` takes as `assessor_organization_id` |

Status `none` with four empty cells is valid only before the agent exists, or with the line `No test caller: <reason>` in the Implementation Log (`tools/book_check.py` looks for it). In these five rows an unknown value is an empty cell, not `N/A`. One assessor serves all agents of a user, so the same values stand in each of their Flight Books. An older Flight Book without these rows gets them, with the named ranges, when you bring it up to date: put them in place of its one `Assessor` row and keep the IDN it holds. How they are filled and used: `../../nfb-test/references/ai-assessor.md`.

_Rules._ Formulas wherever another tab already holds the value (the plan's percent and current step, the count of OPEN requirements, the harness version); never type over them. A success rate is written with its run date and source; a production rate with its period. No secrets and no callers' personal data.

## Contract Design (one tab for the whole contract layer)

The contract layer of the agent in one tab, read from the contract installed on the agent (read it back after each apply), never from the plan. It replaces any separate "Contract" or "Contract design" tab: when you bring an older Flight Book up to date, merge them into this one without losing content. The texts the model really reads, per layout, stay in the Scenario Blocks tab (R3, `../../nfb-design/references/scenario-blocks.md`).

_When it is filled._ Right after the first install of step 5.1, also when only the template's contract is installed, and again after **every** later install (`reinstall_agent`, a publish, a change of the layer); in a test run with several installs once, at its end. Before the agent exists the tab stays as in the template. A project with an agent and an empty Contract Design is a defect of the Flight Book.

_How: `tools/contract_tab.py`, never by hand._
1. Read three attributes of the agent with `get_customer_attribute` of the Newo MCP, each into its own file (Knowledge Studio shows them as `***`: `../../nfb-harness/references/platform-tools.md`, "Reading the installed contract"): `project_attributes_private_dynamic_cv2_contract`, `project_attributes_private_dynamic_cv2_scenario_texts`, `project_attributes_private_dynamic_cv2_install_report`.
2. Run the tool; its first lines show the call. It writes sections 0 to 7 with the full scenario texts, and the install time in line 2. It copies names of settings, never their values.
3. Clear A3:H of the tab, then write its `parts` one by one with `update_values`, unchanged, and send its `requests` with `update_spreadsheet`. Keep what a person wrote in a Notes column: put it back into the row of the same item.
4. Section 8 is your own work: answer the three angles from the contract you just read (§5A.3c) and replace the `<...>` texts.
5. Agent texts not in English get the English translation in brackets where the tab is read by people: titles, commit phrases, questions. The full scenario text stays as installed.
6. Read the tab back; `tools/book_check.py` must say OK.

_Layout._ A1 `Contract Design · <Business name>`. A2 one grey line: "Read back on <date> from the contract installed on the agent at <install time> UTC." Then the sections below, each a section row (bone, 12 pt) followed by its own header row (oxblood) and one row per item. Every item's ID in column A starts with its section's prefix, so the Summary counts them with formulas (`=COUNTIF(A:A,"SC-*")`).

| # | Section (prefix) | Columns |
|---|---|---|
| 0 | Summary | `Section | Count | Notes`: scenarios, tools, fields (required / desired), gates, attributes, context blocks, layouts, each counted by formula. |
| 1 | Scenarios (`SC-`) | `ID | Scenario | Enters when (and leaves to) | Full text | Fields | Tools | Gates | Layout`. Full text is the scenario's whole text as written in the contract, never cut or summarised. Fields, Tools and Gates list the ones this scenario uses. |
| 2 | Tools (`TL-`) | `ID | Tool | What it does | Input fields | Output fields | Gates (required to run / opened by it) | Scenarios | Kind (native, platform, back end)`. One row per tool, commit phrases in What it does. |
| 3 | Fields (`FD-`) | `ID | Field | Description | Type, format, values (enum) | Required / desired | Scenarios | Tools that take it | Tools that produce it`. |
| 4 | Gates (`GT-`) | `ID | Gate | Kind (scenario gate, tool input gate, tool output gate) | Opens when | Holds back | Scenarios | Tools | Notes`. |
| 5 | Attributes (`AT-`) | `ID | Attribute | What it holds | Value or where it is set | Written by | Read by | Notes`. The account settings and data the contract depends on; never a secret or a key. |
| 6 | Context blocks (`BL-`) | `ID | Block | What it holds | Source in the contract | Chars | Layouts`. A block is one piece of the context the model receives (the persona, the business facts, the scenario text, the state of the fields, the tool list). |
| 7 | Layouts (`LY-`) | `ID | Layout | Scenarios | Blocks in order | Chars in all | Notes`. A layout is which blocks the model receives, in which order, while a scenario runs. |
| 8 | Self-check (`CK-`) | `ID | Angle | Answer | Findings | Date`: the three angles of §5A.3c (required fields, desired fields, rigidity), one row each, written before every deploy. |

_Colours come from rules, not from fixed rows._ The sections grow, so a fill copied from the template's example rows lands on item rows (dark and light bands in the middle of a list). The template colours this tab with two conditional formatting rules on A3:H: a row whose A is `ID` or `Section` is a header row (oxblood, bold cream text), a row whose A is a section number without a leading zero and ` · ` (`2 · Tools`, formula `=REGEXMATCH($A3,"^([0-9]|[1-9][0-9]) · ")`, so an item such as `01 · Identity` stays plain) is a section row (bone, bold). Keep both rules, never fill these rows by hand, and before you write the sections clear the static format of every row below row 2 (Manrope 9 pt, no fill, no border); then set 12 pt on the section rows you wrote. Read the tab back and check that no item row is coloured.

_Rules._ One row per item; a scenario's full text may make its row tall, that is expected. After every install write the tab again in place with the tool (never a second copy of the tab). A field, gate or tool named in one section and missing from its own section is a defect of the contract: fix the contract, then the tab.

---
Where the § references lead (open one only when the step needs it):
- §5A.3c: `../../nfb-design/references/contract.md`

# Find, create and share the Flight Book

**One Flight Book per agent: look for it first.** Every Newo agent keeps the link to its Flight Book in the attribute `project_attributes_agent_flight_book_url` (group 2. Agent, title "2-13. Flight Book (Google Sheet Link) [A]"). Never create a second Flight Book for an agent that has one.
- **Before you create one.** When the agent already exists (the user names its IDN, or `whoami` lists its organization), read that attribute first (Knowledge Studio `newo_request`; inside Newo, `get_customer_attribute`). Before the agent exists there is no attribute to read: ask the user once whether this business already has a Flight Book, and look for `<Business Name> - Newo Flight Book [NFB]` in their Drive.
- **Empty** (or a single space): create the Flight Book (next paragraph), share it (below) and fill its `Harness version` cell. Write its link into the attribute as soon as the agent exists: at once, or in step 5.1 right after `create_agent` (Knowledge Studio `update_attribute`; inside Newo, `set_customer_attribute_value`).
- **A link you can open:** work in that Flight Book. Compare its `Harness version` with the version at the top of this document. When it is older, bring the sheet up to the current standard (missing tabs, columns and header cells, the look below) without deleting or rewriting any content, set its `Harness version` to the current one, and log the update in the Implementation Log.
- **A link you cannot open:** do not create another one. Tell the user that the Flight Book exists, name the people who can open it (its owner and editors where Drive shows them, otherwise the agent's Owner, Technical Owner, Business Owner and Account Manager), and ask the user to request access from one of them (the link's "Request access" button). Go on with the interview meanwhile, and write nothing into a new sheet while you wait.
**Who can edit the Flight Book.** Everyone linked to the agent's Newo account with a role other than Observer gets edit access: the Owner, Technical Owner, Business Owner and Account Manager. Share the sheet with them when you create it; on every later run in which you have access, give edit access to anyone who has gained such a role since.

_Where the e-mails come from._ The Knowledge Studio connector cannot list the account's people and their roles yet (to confirm with Newo), so take the e-mails from the Working Group tab and from the user, and ask once: "Who else on your team and at Newo works on this agent?"

_Limits._ Never share with anyone outside that circle, and never open the sheet to anyone with the link. The Drive connector can share only a Flight Book it created itself; for one made by someone else, ask its owner to share it.

**The project sheet: the Newo Flight Book (NFB).** As soon as the Google Sheets connector works (§2.1) and the check above finds no Flight Book, create the project sheet without being asked: one Google Sheet per agent, named `<Business Name> - Newo Flight Book [NFB]` (the business name always comes first, so a file list cut short still shows whose Flight Book it is; never `Newo Flight Book · <Business Name>`), built from the template `Template - Newo Flight Book [NFB]` (https://docs.google.com/spreadsheets/d/1Dfk_0gy3WfCzgoCebN-Dzbx65bbWg25T1k7RJQfEibc/edit): copy its tabs into the new sheet as they are (layout, colours, formulas, drop-downs; the colours: Done #80D29E with dark green bold text, In progress #FCD9AE with dark text, every progress bar in one of these two colours by its value (100% = the Done colour), the overall percent in dark green #1E7B45), or rebuild them with the same layout when you cannot open the template.

_Header._ Fill the header (business, agent, agent IDN, agent phone) as soon as each is known, and the `Harness version` cell (I2:J2) with the version at the top of this document when you create the sheet and each time you bring it up to date.

_Tabs._ The tabs, in this order: **Executive Summary** (first), **Implementation Plan**, Working Group, Requirements, **Sample Dialogs**, **Test Cases**, Test Users, Agents, Defects, Contract Design, Scenario Blocks and **Implementation Log** (last) (§5.2, 5A). The template has every one of them, each with its A1 title, its header row, an example row and the standard look: copy them all when you create the sheet, never build a tab from scratch, and delete an example row once a real row replaces it. A tab the project does not need yet (Test Users without an SDA dialog, Scenario Blocks before step 4.3) stays in place with its header, so every Flight Book has the same tabs in the same order. Executive Summary and Contract Design: `summary-and-contract-tabs.md`.

_Link and state._ Send the user the link in one line. In the same message say that this project's messages, theirs and yours, are recorded in its Implementation Log, and that everyone with access to the sheet can read them. Do it before you move `session-log.md` into the sheet. The Implementation Plan tab is the project's state: in the same turn that a step changes, set its Status (Not started, In progress, Done, Not needed), its Progress (0% to 100%) and Updated (today's date); the progress of a stage and of the whole project is computed by the sheet.

_Language._ Labels stay in English. The content of **every** tab (plan, defects, log summaries and run notes too) is in the **client's** main language, with the English translation in brackets when that is not English. The language you speak with the user in the chat does not change this: an English-speaking client gets an English sheet, also when a colleague builds it in another language. One exception: a user's message in the log stays in the language it was written in.

- C7. One results sheet per agent from the start, with the tab layout R1, R2, R3, Test Cases, with the run header written when the run starts (§5.2).

- G16. Sheet rules hold for R1-R3 too: English labels, content in the client's language with English in brackets, the dialog title row not wrapped, critical required fields as separate items, and the client's newest feedback (Slack, Jira) entered into R1 and the cases.

---
Where the § references lead (open one only when the step needs it):
- §2.1: `../../nfb-discovery/references/website-and-connectors.md`
- §5.2: `requirements-and-test-cases-tabs.md`
- §5A: `../../nfb-design/SKILL.md`

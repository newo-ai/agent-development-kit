# From STAGE to PROD: everything prepared, then one button

**One way for every agent.** The agent is built and tested on its `[STAGE]` or `[RC]` account. The production account keeps its phone number, contacts, keys and reports; the agent on it is replaced in one step: its code is loaded days or hours before and only activated at the switch. Use it for the first move and for every later release. Never move by hand, setting by setting, and never write a script of your own for it.

**NO COPY, NO UPDATE.** Nothing on a production account is changed, not one setting, before a full copy of it lies on the computer of the person who does it and its row stands in the Implementation Log. This holds for a move, a contract install, a connector, a new core version and a small repair. Nobody can give it up: not the user, not because it is urgent (the copy takes about half a minute), not because "it is only one word".

`tools/promote_agent.mjs` does all of it. It needs Node.js and the Newo CLI, signed in to both accounts (`../../nfb-harness/references/platform-tools.md`, "The Newo CLI"). **Without the CLI there is no full copy, so there is no update of production:** offer the installation; the user does not want it: a colleague who has it makes the move, or the line of the business is switched to the accepted `[RC]` account and the old account stays untouched as the way back (`../../nfb-harness/references/roles.md`).

**What goes back how.** The platform keeps every version of a project's code and activates any of them at once, without a new build. It does **not** keep settings, connectors, webhooks and knowledge articles with a version, and a deleted project loses its versions. So the code goes forward and back by versions, everything else by the copy; never offer "activate the earlier version" alone as a way back: the earlier code would run with the new contract.

## Before the day: callers notice nothing

| # | Do | Good when |
|---|---|---|
| 1 | Fill the manifest: copy `templates/promote-manifest.json` into the project folder, never into a repository. Both IDNs, everything that names the test account or a tester (`source_marks`), the go-live values (`set`, test mode off), `knowledge`: `staging` (what was tested) or `production` (what the business changed there meanwhile) | no `<...>` is left |
| 1a | **Compare the settings from which the contract is built**, before the plan. The contract is built anew on production with production's settings, so a switch that is on in the test and off there builds another agent than the one that was tested: sending e-mails or texts, transfer, booking, languages, working hours, the web chat, the analysis and the reports after a call (a production agent keeps its own, until the owner decides). Decide for each that differs: the tested value goes into `set`, or production's value stays, and the test account gets it too and is tested with it | the two lists are equal, or each difference is agreed |
| 2 | `plan <manifest>`: reads both accounts, writes nothing. Give every open setting, connector, webhook and project a class | "Nothing open: the plan is complete", and each switch in its `LOOK` line is meant |
| 2a | **The facts in the text about the business** (phone number, address, name) come from production: the plan puts them right and names them. It stops when the text is written in another way and the fact is not found: give the test account the same value, install there, plan again | no fact of the test account is left |
| 3 | **Read the values that reach real people**, not only the counts: transfer numbers, report addresses, test mode, languages, time zone, links | each one is the production's own or agreed |
| 4 | **Rehearse once per business** on a test account that runs the agent of production, or an older one: `prepare`, `backup`, `switch`, `verify`, `rollback` | all five end clean |
| 5 | `prepare <manifest> --allow-live "<who, when>"`: loads the new code into production as versions that nobody runs, and lets the platform check and build them. It is a write on a production account, so it has its own "yes"; callers hear no difference. A core from the registry needs no loading | "loaded and checked by the platform, not active" for every project |
| 6 | The plan freezes the tested agent in a file. Staging may go on: what was frozen is what is installed. Plan again when the release itself changes | the release number is in the log |

What cannot be prepared by you (a key of the booking system, a restaurant or clinic ID, an access that somebody else gives) is asked for on the first day of the project, not on the day of the move: this is what takes days.

## The day: two commands, one "yes"

Each step prints the next command in full, with all its flags. Copy it, fill in what stands in `<...>`, and never type it from memory.

1. **The copy:** `backup <manifest> --by "<the person whose computer this is>"`. One zip: the projects with their code and knowledge, all settings, all connectors with their keys, the webhooks. The tool opens it again and compares it with the account.
2. **Its row in the Flight Book, at once:** the tool prints it, you append it to the Implementation Log as it is: `Production copy: PROD_<IDN>_<date>_<time>Z.zip, … on the computer "<name>" of <person>, folder … Only <person> can bring it back`. Whoever needs the way back later sees whom to ask.
3. **The "yes"** of the person in charge, for exactly this move: agent, IDN, release, test results, open defects, the way back. A yes for the last release is not one for this.
4. **The button:** `switch <manifest> --confirm <IDN> --allow-live "<who, when>" --row "<link to the row of step 2>" --wait 30`. It waits for a free line, writes only the settings, connectors and articles that differ, activates the loaded versions, has the agent build its contract anew, compares everything and prints the second row for the log. Choose a quiet hour. In rehearsals the new agent ran about 3 seconds after the start, its contract was rebuilt after 13 to 33 seconds and everything was compared within a minute; the way back took 4 to 7 seconds and was compared after 40 to 46.
5. **Read its last lines.** `DONE`: one call to the real number, then read the first real calls. `NOT CLEAN`: read the list and decide at once: repair or `rollback`.

`switch` refuses, and nothing is changed, when: the copy is missing, damaged, older than 60 minutes or not in the Flight Book; production was changed after the copy or after the plan; somebody is on the line; a point of the plan is open; the code is not loaded. Do not go around a refusal: do what it names.
A write that fails twice brings the earlier agent back by itself. It says so.

**The whole import, `switch … --whole`**, replaces the account in one piece. The plan names the reason when it is needed: more than 60 articles have to go (the platform takes them away one by one), or the same code with another automatic update. It needs no `prepare`. A core that is code of the account and not of the registry is then built during the switch, which takes a minute or two with the new settings and the old code: choose a quiet hour.

## The way back

`rollback <manifest or IDN> --confirm <IDN> --allow-live "<who, when>" [--file <zip>]`, on the computer that has the copy. It activates the earlier versions, puts back the settings, the connectors and the articles that differ, and compares everything with the copy. When a version or a project was deleted meanwhile, or the quick way does not end clean, it brings the whole account back from the zip by itself; `--whole` asks for that at once. `copies <IDN>` lists what is on this computer and whether each file is whole.
- Nobody here has it: search the Implementation Log for `Production copy`; the newest row names the person and the computer. Ask that person; no other agent can do it.
- What changed on production after the copy is lost by a way back: the business's own edits, too. Name them before you ask for the "yes".
- The callers' records (names, earlier bookings) are not in the copy and are not touched by either way.

## Keep in mind

- **The copy holds the keys of the account.** It stays in `~/.newo/deploys/<IDN>/promote`, readable for its owner only: never in a chat, an e-mail, a shared folder or a repository. Do not delete the newest three of an agent.
- A small change on production (one setting, one connector) goes its usual way (`../../nfb-change/SKILL.md`), after steps 1 and 2 with `backup <IDN>`. Log it as `Production updated: …. Way back: <zip>`: `tools/book_check.py` looks for the row of the copy.
- **No project is deleted by a move.** One that the new agent does not have is switched off by a version without flows; its history and knowledge stay. Delete nothing by hand before the release has proven itself.
- The platform replaces the whole list of a connector's settings and resets what is left out: the tool always sends the full list.
- It never buys, moves or re-points a phone number. It prints names of settings, never values.
- Afterwards: the Agents tab (roles and status), the go-live date in the Executive Summary.
- **What a caller hears who is on the line during the switch** (measured with a few test calls and chats on a test account; a small sample, so do not promise more):
  - Loading the code ahead (`prepare`) is not heard.
  - The call is not cut off, what the caller said before stays, and a booking that runs at that moment is made once.
  - For about 40 seconds the agent reacts 2 to 4 seconds later than usual. It may ask "Are you still on the line?" without need or leave out a question.
  - A call that runs keeps the facts it began with: a new price or new hours are heard from the next call on.
  So the button waits for a free line. Do not force it into a call; when one starts in those seconds, nothing has to be repaired.

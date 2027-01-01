# Move the tested agent to the production account in one step

Use it when the business already has an agent on a production account and the new one was built and tested on a second account. The phone number, the contacts, the keys and the reports of the production account stay; the agent itself is replaced.

`tools/promote_agent.mjs` does it. It needs Node.js, the Newo CLI (`newo login`, both accounts) and a manifest: copy `templates/promote-manifest.json` into a private folder, never into a repository.

| # | Do | Good when |
|---|---|---|
| 1 | Fill the manifest: both IDNs, everything that names the test account or a tester (`source_marks`), the fixed go-live values (`set`, test mode off) | no `<...>` is left |
| 2 | `plan <manifest>`: reads both accounts, writes nothing. Give every open setting, connector and project a class | "Nothing open: the plan is complete" |
| 3 | **Read the values that reach real people in the image**, not only the counts: transfer numbers, report addresses, test mode, languages, time zone, links | each one is the production's own or agreed |
| 4 | Rehearse on the test account: a manifest with the test account as source and target, and **one connector setting changed in `connectors.set`**. `apply`, `verify`, `rollback`. Without a difference the connectors are not rehearsed | both ends are clean, the setting changed and came back |
| 5 | Get the yes of the person in charge for exactly this move: open defects, risk, way back | it names the agent and the open points |
| 6 | `plan` again right before the move. The image or the target differs: read it again, and ask again when it matters | both fingerprints are the same |
| 7 | `apply <manifest> --confirm <TARGET> --allow-live "<who, when>"`. It refuses while somebody is on the line, saves a full copy, imports, removes leftovers, writes the connectors and compares everything | "DONE: the target carries the image" |
| 8 | Read the go-live values back from the target, look into its logs for errors, then listen to the first real calls | no value of the test account, no error |

- Not clean: `rollback <manifest> --confirm <TARGET> --allow-live "..."`. The import is done and only the connectors are missing: `resume`, with `--only <integration/connector>` for one of them; begin with the web connector, then the phone.
- **Connector settings:** the platform replaces the whole list and resets what is left out, so the script always sends the full list and reads it back. It names the old settings that the platform no longer takes; they keep their value.
- The start of the projects installs the contract anew. The script puts back what the install reset.
- It never buys, moves or re-points a phone number. It prints names of settings, never values. The folder `~/.newo/deploys/<TARGET>/promote` holds the copies with the keys of the account: it stays private.
- Afterwards: the Agents tab (roles and status), the go-live date in the Executive Summary, a row in the Implementation Log.

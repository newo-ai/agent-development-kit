# Known conflicts in the source (version 2.1)

Found when the Google Doc was split into these skills on 2026-12-22. Each row gives the rule to use until Newo decides. When Newo decides, change the rule text in the named file, then delete the row here and the Pack note there.

| # | Conflict | Rule for now |
|---|---|---|
| C1 | §10 example asks about call handling at once; §0.5 and §2.1 ask for the welcome message and the first missing connector. | Follow §2.1. |
| C4 | Defects: §5.2 says optional, six columns; §5A.9 needs it before each run, with six more columns. | Always create it, with both sets of columns. |
| C5 | Test case IDs: §3.5 and §4.3 still say `TA` / `TU`; §5.2 replaced them with `SDA-` / `SDU-`. §5A.2 uses `SD-xx` for the call-back dialog. `TU-xx` is also the test user ID. | `SDA-` / `SDU-` for cases and dialogs; `TU-xx` only for test users. |
| C7 | First call: §0.4 and §6.1 put it before the full contract; "Functions into the contract" (§6.1) and check R want every function in the contract before it. | The first call is a smoke call. Check R must pass before the first graded run. |
| C8 | §6.6: the user is told that their phone will ring on a transfer, but in test mode the agent does not transfer. | Say it only for a real transfer test. |
| C9 | Writing a setting: raw `PUT` in §6.3; `update_attribute` in §0.2. | `update_attribute`. |
| C10 | §7 says "the checks are A to R"; the set is A to AL. | Run all of them, in the two groups. |
| C11 | Pause between calls from one caller: 100 s (§5A.6, §8.2b) or 90 s (G9). | 100 s, with the target's timeout at 60 s. |
| C12 | Quality bar: 90% (§8.3) or 95% (plan, step 5.4). | 90% opens the user's testing; 95% closes step 5.4. |
| C13 | AKB limit: 30 pages (§3.4, §6.5) or 100 articles (template, row 3.1). Template row 5.1 also asks for the testers' phone numbers, which §6.6 forbids. | 30 pages. Do not ask for testers' numbers. Correct the two cells in each new sheet. |
| C14 | §0.1 forbids reading sessions and logs of a production account; steps 6.3-6.5 want the real calls analysed. | Anonymized transcripts, agreed with the user before step 6.3. |
| C15 | Routing directory: before the first call (§6.1, item 6) or after it (§0.4). | Before only if routing is the main function of phase 1; otherwise after. |
| C16 | A retest goes on top in the same cell (§5.2) or in the next run column (§5A.0 step 9, §5A.7). It changes the success rate. | Same cell while a run goes on; a new column for a new run on a new build. |
| C17 | Cell A1 of Test Cases: the business name (§5.2) or `<Tab> · <Business name>` (§0.5). | The business name. |
| C18 | §0.4: never ask the user to change something in the portal. In a run the connector refused the transcription languages through Knowledge Studio. | One exception: the languages of a non-English agent on gemini-3.8-live, as the last way (`nfb-build/references/voice-and-languages.md`). |
| C19 | §2.1 and §10: the first question is plain text and names only the website. §0.4: choices are clickable. | Buttons, with a "no website" option (`nfb-discovery/references/website-and-connectors.md`). |

If you find a new conflict: use the newer or the safer rule, add a row here with the user's "yes", and tell the user in one line.

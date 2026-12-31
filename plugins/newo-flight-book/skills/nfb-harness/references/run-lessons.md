# Feedback from runs: where its rule lives

An index for whoever changes the harness: feedback on a topic below belongs into the file next to it. The rule itself stands there, not here.

| Topic | Rule lives in |
|---|---|
| The greeting: every place that holds a copy of it | skill `nfb-change`; check AM |
| The languages of the voice connectors, and what to do when their write does not succeed | `nfb-build/references/voice-and-languages.md`; check AN |
| Which languages an agent has, who asked for them, the multilingual switch | `nfb-design/references/languages.md`; `tools/languages_check.py`; check AT |
| Which dialogs an agent needs; the template dialogs of each industry | skill `nfb-sample-dialogs`, `references/template-dialogs.md` |
| The caller cannot get a text; a second language; a rough day; a caller who calls again | `nfb-sample-dialogs/references/situations.md` |
| A day in a dialog, and the calendar in the contract; settings taken from the template | `nfb-contract-forge/references/known-steps.md`; `tools/contract_forge.py`; check AS |
| Placeholders that reach the model | check AR |
| Booking in a system: wanted area taken, a refusal, no answer, a yes to two times | `nfb-sample-dialogs/references/templates-restaurant-booking.md`; `nfb-contract-forge/references/known-steps.md`, "Book in a system" |
| An owner who wants to leave the standard | `nfb-design/references/standard-first.md` |
| How much one question may ask | `nfb-sample-dialogs/references/collecting-data.md`; check AO |
| The first question, with a choice for a business without a website; a demo or a real agent | `nfb-discovery/references/first-question.md`; skill `nfb-demo` |
| Buttons, links, the length and the last line of a message | `nfb-harness/SKILL.md`, "Use buttons", "Every message to the user", "Every turn" |
| The terms, and the diagrams for a business user | `nfb-plan/references/terms-and-diagrams.md`; `tools/call_diagrams.py` |
| The model and the permission mode of the user's client | `nfb-harness/references/your-client.md` |
| A large knowledge base, and when the agent can answer first | `nfb-data/references/studio-base.md`, part 0 |
| A tool that waits while the caller dictates | `nfb-contract-forge/references/worksheet.md`, section 3 |
| Speaking during long work | `nfb-harness/SKILL.md`, "Long work: speak first" |
| Where the harness runs, and whether it is up to date | `nfb-harness/SKILL.md`, "Preflight"; `README.md`, "Install" |
| Connecting Knowledge Studio and Google Sheets | `nfb-discovery/references/connectors.md`; for Antigravity `connect-antigravity.md` |
| The welcome message and the order of the first steps | `nfb-discovery/references/website-and-connectors.md` |
| What to load for a step: files, tools, answers | `nfb-harness/SKILL.md`, "Load only what the step needs"; `nfb-sheet/SKILL.md`, "Tools for the sheet" |
| Which agent is meant, and what counts as the user's choice | `nfb-harness/references/which-agent.md` |
| The business's live agent | `nfb-harness/SKILL.md`, "The business's live agent is production too" |
| One question for the whole creation, and the tests in the same "yes" | `nfb-build/references/create.md` |
| One "yes" for the fixes of a run | `nfb-test/references/run.md`, "Before the run" |
| Who tests first, and when the user calls | `nfb-harness/SKILL.md`, "YOU TEST THE AGENT"; `nfb-build/references/create.md`, "The user's test calls come last"; `nfb-test/references/run.md` §8.4 |
| The automatic test caller: several calls at once, its limits (it cannot press keys) | `nfb-test/references/test-caller.md` |
| Free units: count, tell in time, look here first when calls stop | `nfb-test/references/free-units.md` |
| The payment methods of the agent and of Knowledge Studio, asked for at the creation | `nfb-build/references/payment-methods.md`; step 5.1a |
| An agent built earlier: which known mistakes to look for | skill `nfb-health-check`, `references/checkpoints.md`; `tools/health_check.py` |
| Chats side by side in a text run | `nfb-test/references/run.md` §8.2, "All text cases side by side" |
| Session timeouts during a run | `nfb-test/references/run.md` §8.2 |
| Text and voice: different tools, two rates | `nfb-test/SKILL.md`, "Done when"; `nfb-test/references/run.md` §8.2 |
| How many retests a fix needs, and when to stop | `nfb-test/references/run.md` §8.2a |
| The order of a fix: requirement, dialog, contract, case | `nfb-debug/SKILL.md`, step 6 |
| Is it worth a fix? | `nfb-debug/references/what-went-wrong.md` |
| Before a change of the core | `nfb-debug/references/before-a-core-change.md` |
| Grades written case by case; the current step in the header | `nfb-sheet/SKILL.md`, "Sync check" |
| The look of a new row | `nfb-sheet/references/project-tabs.md`, "Adding a row" |
| Colours and translations of the dialog cells: text and colour in one write | `tools/dialog_cells.py`, `tools/book_check.py`; `nfb-sheet/references/requirements-and-test-cases-tabs.md`; `nfb-sample-dialogs/references/writing-dialogs.md` |
| The language of the plan, the defects and the log | `nfb-sheet/references/create-and-share.md`, "Language" |
| What a result cell holds | `nfb-sheet/references/requirements-and-test-cases-tabs.md`; `tools/result_cells.py` |
| The number of dialogs and cases in the titles | `nfb-sheet/references/requirements-and-test-cases-tabs.md`, "The number in the title" |
| The caller's values stand literally in the dialogs; pauses, interruptions, a second call | `nfb-sample-dialogs/references/writing-dialogs.md`; `nfb-sample-dialogs/references/caller-lines.md`; `tools/book_check.py` |
| Bringing an older book up to date: its content too | `nfb-sheet/references/bring-up-to-date.md`; `tools/book_check.py`, `tools/contract_tab.py` |
| From the dialogs to the contract, and the check after the install | skill `nfb-contract-forge`; `tools/contract_forge.py`; check AP |
| An action done twice in one call | `nfb-contract-forge/references/repeating-actions.md`; check AQ |
| The log: read before the first change, written in the same turn, and what checks it | `nfb-sheet/references/project-tabs.md`; `hooks/`; `tools/book_check.py` |
| Settings after an install; the live layer is the one to edit | `nfb-build/references/apply-rules.md`, G17, G18 |
| An account that had another agent before | `nfb-build/references/clean-account.md`; check AU |
| Was the text really sent? | check AV |
| Many settings in one write | `nfb-harness/references/platform-tools.md`, "Write settings in one go" |
| What works only after the account setup | `nfb-harness/references/platform-tools.md`, "The account setup"; `nfb-build/references/settings.md` §6.3 |
| The routing directory: what a calculation proves, no question twice | `nfb-build/references/routing-directory.md` |
| The knowledge base: whole documents, what costs money, the search tool only with something to search | `nfb-data/references/studio-base.md`; `nfb-data/references/knowledge.md` |
| The mock back end: what it is, where it runs, how its answer gets back | `nfb-data/references/mock-project.md` |
| Test numbers that are easy to say and to hear | `nfb-data/references/test-users-and-mock.md` |
| Texts that others can read | `nfb-harness/references/neutral-texts.md` |
| The Flight Book is behind the agent; a step is skipped with a reason | `tools/book_state.py`; `nfb-sheet/references/bring-up-to-date.md` |
| Percent and links are missing in the answers | `nfb-harness/SKILL.md`, "Every message to the user" |
| It takes too long; how long will it take? | `nfb-harness/references/how-long.md`; `how-to-ask.md`, "All questions at once" |
| Which folder, which session, and how the harness stays current | `nfb-harness/references/your-workspace.md`; `tools/stay_current.py` |
| Work that another session has to finish | `nfb-sheet/references/tasks.md` |
| The user never opened the Flight Book, or never heard the agent | `nfb-sample-dialogs/SKILL.md`, "The tour"; `nfb-test/references/run.md`, §8.4a |

To add feedback: find the cause first (why did the present rule not work?), change or add the rule in one file, add a check if the class can come back, then add the topic here if it is new. A topic is a few neutral words: no date, no story, no project (`neutral-texts.md`).

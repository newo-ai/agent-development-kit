# Lessons from runs

One row for each remark from a real run. The rule itself lives in the named file, not here. No client names or caller data.

| Date | What happened | Cause | Rule now in |
|---|---|---|---|
| 22.12.2026 | Sample dialogs changed, the scenario followed, but the phone said the old greeting. | The phone reads a ready copy of the greeting; `reinstall_agent` does not rebuild it. The change was tested in chat only. | skill `nfb-change`; check AM |
| 22.12.2026 | An agent for Spanish-speaking callers had no transcription languages; a card digit was lost. | §6.9 had the rule. Eight connector writes failed with `newo_exchange_failed`, and no check stopped the first call. | `nfb-build/references/voice-and-languages.md`; check AN |
| 22.12.2026 | The greeting asked for the card, the date and the amount at once. This usually makes the agent speak over the caller. | No rule on how much to ask in one question. | `nfb-design/references/collecting-data.md`; check AO |
| 22.12.2026 | The agent asked for a website link in plain text, with no "I have no website" choice and no buttons. | §2.1 gives a ready sentence; the buttons rule was only in `how-to-ask.md`. | `nfb-discovery/references/website-and-connectors.md`; "Use buttons" in `nfb-harness/SKILL.md` |
| 22.12.2026 | Users typed `/mcp` for the Knowledge Studio sign-in and waited: they did not press Enter. | The sign-in was one sentence with three actions; Enter was not named. | `nfb-discovery/references/website-and-connectors.md` ("New session") |
| 22.12.2026 | A session planned the build around internal repository scripts and asked the user for a base account, a key and a registry choice; Knowledge Studio was not connected. | The connector check was a step inside stage 1. When the user started with another task (the Flight Book), the check was skipped, and nothing stopped the workaround. | `nfb-harness/SKILL.md`, "Preflight" and "Ask only about the business" |
| 22.12.2026 | Test results reached the Test Cases tab only after the user asked why they were missing. | "Write each grade before the next call" sat in the middle of the run steps, with no check. | `nfb-test/SKILL.md`, step 5.3 item 6; `nfb-sheet/SKILL.md`, "Sync check" |
| 22.12.2026 | The plan header showed step 1.6 for the whole project while the work was at stage 5. | The header formula took the first In progress step, and step 1.6 stays open for the whole project. | `nfb-sheet/SKILL.md`, "Sync check"; the template's header formula |
| 22.12.2026 | All cases ran in text chat, and the rate was reported as the agent's. | No rule separated a text result from a voice result. | `nfb-test/SKILL.md`, "Done when" |
| 22.12.2026 | Comparison cases ran on the business's live agent: report e-mails went to its staff, and a platform log printed an integration token. | The production rule matched only names and IDNs, and the live agent had neither marker. | `nfb-harness/SKILL.md`, "The business's live agent is production too" and "Never print or ask for secrets" |
| 22.12.2026 | After the build, no test was offered. A user built a home-made WebRTC caller (a local page with a synthetic microphone): first refused, then the agent heard continuous noise and never answered. | The build ended with a summary; the harness did not offer the run, and nothing forbade a home-made caller. | `nfb-harness/SKILL.md`, "Offer the next step yourself"; `nfb-build/SKILL.md`, row 13; `nfb-test/SKILL.md`, items 0 and 7 |

To add a remark: find the cause first (why did the present rule not work?), change or add the rule in one file, add a check if the problem can come back, then add the row.

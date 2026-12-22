# Lessons from runs

One row for each remark from a real run. The rule itself lives in the named file, not here. No client names or caller data.

| Date | What happened | Cause | Rule now in |
|---|---|---|---|
| 22.12.2026 | Sample dialogs changed, the scenario followed, but the phone said the old greeting. | The phone reads a ready copy of the greeting; `reinstall_agent` does not rebuild it. The change was tested in chat only. | skill `nfb-change`; check AM |
| 22.12.2026 | An agent for Spanish-speaking callers had no transcription languages; a card digit was lost. | §6.9 had the rule. Eight connector writes failed with `newo_exchange_failed`, and no check stopped the first call. | `nfb-build/references/voice-and-languages.md`; check AN |
| 22.12.2026 | The greeting asked for the card, the date and the amount at once. This usually makes the agent speak over the caller. | No rule on how much to ask in one question. | `nfb-design/references/collecting-data.md`; check AO |
| 22.12.2026 | The agent asked for a website link in plain text, with no "I have no website" choice and no buttons. | §2.1 gives a ready sentence; the buttons rule was only in `how-to-ask.md`. | `nfb-discovery/references/website-and-connectors.md`; "Use buttons" in `nfb-harness/SKILL.md` |
| 22.12.2026 | Users typed `/mcp` for the Knowledge Studio sign-in and waited: they did not press Enter. | The sign-in was one sentence with three actions; Enter was not named. | `nfb-discovery/references/website-and-connectors.md` ("New session") |

To add a remark: find the cause first (why did the present rule not work?), change or add the rule in one file, add a check if the problem can come back, then add the row.

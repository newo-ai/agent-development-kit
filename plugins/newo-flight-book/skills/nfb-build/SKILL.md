---
name: nfb-build
description: Step 5.1 of the NFB Harness. Create one Newo agent through Knowledge Studio, write its settings, routing directory, knowledge, voice standard and languages, apply the contract layer, read everything back and run checks A to AL. Use when a Newo agent is created, configured, re-installed or checked before a call, or needs a local phone number. Only for a project run with a Flight Book.
---

# Step 5.1: build the agent

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break. Read `../nfb-harness/references/platform-tools.md` before the first platform call.

**Needs:** the user's "yes" to `build-notes.md`.

## Order

| # | Do | Read first |
|---|---|---|
| 1 | Get the explicit creation "yes" (agent, Terms of Service, Privacy Policy). Show the full setup list ("Right after creation" and the knowledge) in plain words and say that this "yes" covers it, and nothing later. If the country is outside the five with numbers, say so before creation. | `references/create.md`, `references/phone-number.md` |
| 2 | Call `create_agent` **once**, with a fixed `idempotency_key`. Follow `get_agent_creation`. Never create a second one. | `references/create.md` |
| 3 | Check the template and the install report. Write the IDN in the notes, the sheet header and the Agents tab. Write the Flight Book link into the agent. | `references/create.md` |
| 4 | Business form, persona, functions, test mode, test addresses. | `references/settings.md` |
| 5 | Voice standard. Languages on **both** voice connectors, read back at once; a failed write has its own steps. Dialect rules when they apply. | `references/voice-and-languages.md` |
| 6 | Primary language not English: set `project_attributes_setting_cv2_translate_directives` to `True` (check G). | `references/checks-a-r.md` |
| 7 | Routing directory now only if routing is the main function of phase 1; otherwise after the first call (row 13). | `references/routing-directory.md` |
| 8 | Knowledge. | `../nfb-data/references/knowledge.md` |
| 8a | A reason at level 3: install the mock project, check that its `urgent_message` has `cv2_passthrough="tool_result"`, connect the lookup tool, and prove found, not found and error: in the log **and** in what the agent says. | `../nfb-data/references/mock-project.md` |
| 9 | Booking is the main target action: switch to the appointment pack before you write any layer. It is **not yet tested on a Studio-created agent**: check the install report, and go back to the support pack if it fails. | `../nfb-harness/references/agent-anatomy.md` (last table) |
| 10 | `reinstall_agent`, then read every value back. | `references/apply-rules.md` |
| 11 | Checks A to R, AL, and AM to AO. Fix, then report in five lines. | `references/checks-a-r.md`, `references/checks-from-runs.md` |
| 12 | Two or three smoke cases in the sandbox chat. Give the user the number and one test case for a first call. | `references/create.md` |
| 13 | After the user's first call: the routing directory if it is still open, then show what the contract layer changes, get a "yes", and apply it. Run check R, and checks S to AK that you can see in the layer and the live texts. When they pass, offer the test run in the same message (`nfb-test`, step 5.3). | `../nfb-design/references/method-checklist.md`, `references/apply-rules.md`, `references/checks-s-ak.md` |
| 14 | Request the local number, if the user wants it. | `references/phone-number.md` |

## Before every write to the agent

- [ ] The user said "yes" to this change, or it is on the setup list of the creation "yes".
- [ ] No voice or web session is open.
- [ ] This is the agent of this project, not a production account.
- [ ] Before a layer change: the current layer value is in `build-notes.md`, for a roll-back.
- [ ] Before a deploy: a probe event was handled (check Z).

## After every write

Read the value back. Report the value you read, not the value you meant to write.

## Done when

- [ ] Both voice connectors show the transcription languages (check AN).
- [ ] No failed check is open, or it is recorded as a defect for Newo.
- [ ] Every phone number and e-mail in the settings and connectors is a tester's or the agent's own.
- [ ] Every function in the notes is a scenario or a tool in the installed contract (check R).
- [ ] At level 3: the log shows a request to the mock project and its answer; no test records are in the knowledge base.
- [ ] The user made a first call.

Next: `nfb-test`, offered in the same message, not on request.

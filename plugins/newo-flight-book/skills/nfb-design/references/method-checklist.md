# The sample-dialog method: checklist and lessons

## 5A. The contract from sample dialogs (the method)
Do this after the notes are agreed (§5) and before you change the agent's contract (§6.4). The contract is derived from conversations; you never write it first. Each step below has a tab in the project sheet, so that anyone (you, another Claude Code or Codex session, a person) can redo it from the same inputs.
### 5A.0 End-to-end checklist (do it in this order, each step reviewed before the next)
1. Inputs. Read the materials and the anonymized transcripts the user sent (§2.1a), the client's requirement documents, the legacy test plan and, when the business already runs a voice agent or a call center, 30-60 anonymized conversations the customer exports or approves for you (§2.1a). When the user asks you to look at the live calls themselves, follow "Live calls" in §0.1. Never write to a production org.
2. R1 requirements tab (5A.1). Mark every conflict OPEN and ask the user; the newest source wins otherwise.
3. At level 3, the Test Users tab and the mock back end first (5A.2a, §3.5). Then R2 sample dialogs (5A.2), in four reviewed iterations: (a) lines and estimated times; (b) tool calls, tool results (seen by the model: column E; not seen: column F; both on grey rows) and fields with required / optional; (c) gates, written `gate_x OPEN` where they open; (d) layouts and scenarios: the fewest short scenarios that produce every dialog, a scenario-change row carries only the scenario name and its layout.
4. Contract layer from R2 (5A.3): fields, gates, platform tools, native tools (routing tool with routes and no_confirm, commit phrases, `_merge: true` for a core tool the account narrows), scenarios (applies_when, phases with every question written out, outcomes, exit gate), layouts and scenario_layouts. Start from what is already in the agent (§0.2): read `project_attributes_setting_cv2_industry_declaration` with `newo_request`; its fields, gates, tools, scenarios and layouts are your sample of every element. Write the account layer as one JSON object that changes only what this business needs: a key the layer sets replaces the industry's, `_merge: true` keeps the rest of an object, `null` removes a scenario or a tool. Before you change it, keep the agent's current layer value in build-notes.md, to roll back. Then reconcile the dialogs with the fields and gates and run the contract self-check (5A.3a-5A.3c); the three answers of the self-check go into build-notes.md and the Contract design tab.
5. Apply the layer through Knowledge Studio, only when no call is in progress (no open session of the agent in `newo_request`): write the JSON into `project_attributes_setting_cv2_contract_org_layer` in one write (§0.2, "Write settings in one go"), then `reinstall_agent` (`cv2_install` through `system`/`system`). Then read back the live attributes (the report and the texts through the Newo MCP, `../../nfb-harness/references/platform-tools.md`): the install report's `ran` (`project_attributes_private_dynamic_cv2_install_report`) is newer than your write, `installed: true`, `scenario_texts.conflicts == []`, no "no such slot in the template", and one phrase of each change is in the live texts. If `ran` did not move, look in the agent's logs for "Subscriptions not found" (G5 in 5A.8) before blaming the layer.
6. R3 scenario blocks tab (5A.4) from the first call that goes through every scenario on that build.
7. Test cases tab (5A.5): one row per sample dialog, IDs SDU-NN / SDA-NN, the whole dialog in column C, and column B "Before you call" filled (`../../nfb-sheet/references/before-you-call.md`).
8. Probe the test data (every address or listing ID in the dialogs answers) and run the scripted calls (5A.6), writing every grade as soon as its call ends (§5.2): the grade, the link to the recording and the reason in each graded cell, RETEST when the script, the test data or the platform failed, never a guess.
9. For every Fail or B, read the model's context at that moment (5A.7), name the layer (core / industry / account), fix an account defect as a class in the layer and apply it again when quiet (step 5), send a core or industry defect to Newo with the session ID (§8.5), update R2/R3 in the same cells, and retest the case in the same cell. The next run column opens only for a full regression run (§8.2a).
10. The bars (§8.3): 80% Success A + B opens the user's own calls, 95% and the keypad cases played by a live tester close step 5.4; every dialog run at least once. Send Newo the list of open core and industry defects.

Read this before you apply 5A to a new agent. Gaps first (the method as written would fail or mislead), then shortcuts (what to do faster without losing evidence).

- G1. A new agent has no production calls. Step 1 assumes 30-60 anonymized conversations of an existing agent or call center. For a new business (every agent created in Studio) the inputs are the client's specification, the interview notes and any recordings the client gives; every dialog is marked `Synthetic - covers R-xx`, and the order is by the share of calls the client's specification states, else happy path first.

- G2. Order with §6. Deploying needs an IDN, so for a new agent the order is: §6.1 create (Support) → §6.2-6.9 settings → 5A steps 2-4 (R1, R2, layer) → the account layer written into the agent through Knowledge Studio (5A step 5).

- G8. Regulated businesses (banks, medical). Every name, account number, amount and date in R2, the test cases and the mock backend is synthetic; no real customer record enters the sheet, a prompt or a test call. The synthetic values are written in full, never masked (5A.2, "What the caller says stands there literally").

- C2. R2 review rounds. The user reviews twice, after (b) tools and fields and after (d) scenarios; (a) and (c) are checked by you, (c) follows mechanically from (b).

- C3. R3 first from the live scenario texts the install writes into the agent after each apply; rebuild it from a real call once, after the first voice run. A difference between those texts and the call is itself a finding.

- C4. Start from the contract the agent already has, never from an empty file: the Support industry contract and the creator's layer (5A step 4). Change only what this business needs; keep the gates and exit gates.

- G13. A step the client requires keeps its fields and a gate. A required step (for example a qualification questionnaire) has its own fields and a gate that blocks the close until it is offered or declined. `collects: []` with no exit gate leaves the step out.

- G17. The reference layer is not a template for every rule. A reference layer may hold a rule that is right only for its own business (for example, never asking for the caller's phone number, while §4.3 says the agent confirms the caller-ID number); for C4, take the structure of the reference layer, not its account-specific rules, and resolve each against the new agent's R1.

---
Where the § references lead (open one only when the step needs it):
- §0.1: `../../nfb-harness/SKILL.md`
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §2.1a: `../../nfb-discovery/references/materials-and-secrets.md`
- §3.5, §5A.2a: `../../nfb-data/references/test-users-and-mock.md`
- §4.3: `interview.md`
- §5: `build-notes.md`
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A: `../SKILL.md`
- §5A.1: `requirements.md`
- §5A.2: `../../nfb-sample-dialogs/references/writing-dialogs.md`
- §5A.3, §5A.3a, §5A.3b, §5A.3c: `contract.md`
- §5A.4: `scenario-blocks.md`
- §5A.5: `../../nfb-test/references/cases.md`
- §5A.6: `../../nfb-test/references/scripted-voice-runs.md`
- §5A.7, §8.5: `../../nfb-debug/references/grade-and-fix.md`
- §5A.8: `../../nfb-harness/references/section-map.md`
- §6: `../../nfb-build/SKILL.md`
- §6.1, §6.2: `../../nfb-build/references/create.md`
- §6.3, §6.4, §6.6: `../../nfb-build/references/settings.md`
- §6.5: `../../nfb-data/references/knowledge.md`
- §6.7, §6.9: `../../nfb-build/references/voice-and-languages.md`
- §6.8: `../../nfb-build/references/phone-number.md`
- §8.3: `../../nfb-test/references/run.md`

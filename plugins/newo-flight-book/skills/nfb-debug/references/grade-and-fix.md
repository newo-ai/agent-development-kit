# Grade, find the layer, fix the class

### 5A.7 Grade, find the layer, fix the class
1. The grade comes from the separate helper (`../../nfb-test/references/run.md`, §8.2, step 4). For the cause of a Fail or a Success B read, with `newo_request`: the dialogue, the tool calls and their answers, the mock CRM report, the sequence of `update_session` (which scenario the model had), the caller persona's `cv2_log`.
2. Any misbehaviour: read the model's context at that moment before naming a cause (the session's events and logs: turn messages, orders, tool answers with their `scheduling`). Some causes are visible only there: a continue order after the agent's own question, a route answer without `SILENT`, a slot filled with the wrong kind of value.
3. Say the layer before changing anything: core (every agent), industry pack, or this account. You fix only the account: the layer or the account settings, applied as soon as no call is open, then a retest in the same cell. A core or industry defect goes to Newo in the Defects tab with the session ID and the model's context at that turn (§8.5); Newo fixes it and publishes a new template version, and you do not work around it in the layer (G6).
4. Update R2 in the same cells, regenerate R3 from a new call. The next run column opens only for a full regression run (§8.2a, `../../nfb-test/references/run.md`).

### 8.5 When a case fails
Find the layer first: read the call's record before you name a cause. Then walk the context chain of 5A.9 before you pick a layer.
| Layer | What you do |
|---|---|
| **Business data** (hours, services, fields, knowledge) | fix the setting from the notes, re-run the case |
| **The client's own integration** (a separate project in the account: a search, a CRM flow, a webhook) | it is code, neither the template nor business data. Look here when the tool's answer is wrong, cut off or late. Change it only with a "yes" for this one change, with the old version saved, and retest every dialog that uses it. Keep its answers short: a list of a few items, the best match first. A long answer can reach the model cut off |
| **Template** (the agent behaves wrongly with correct data) | record it in **Defects** as a template defect and send it to Newo with the session ID; do not patch the account (the one exception: `before-a-core-change.md`) |
| **Platform** (telephony, speech recognition, model) | record it and send it to Newo |

- G6. A defect of the core that Newo already has is graded, not worked around. A case that fails only on it is graded with that defect's ID in the Defects tab; no account text works around a core defect (§7 intro).

- C6. When a run depends on a core fix, wait for Newo's new template version and check that the agent runs it (`newo_request` GET `/api/v3/designer/customer-links`) before the next run.

- G12. When most cases fail, stop patching. Build an as-is / to-be view of the live contract (scenarios, gates, fields, tools), think every failing and passing case and every R1 requirement through it, stop the run, rebuild, and run all cases again in the same column, each new result on top in its cell; the new column opens when the Fail rate is below 15% (§8.2a).

---
Where the § references lead (open one only when the step needs it):
- §5A.9: `debugging-algorithm.md`
- §7: `../../nfb-build/references/checks-a-r.md`

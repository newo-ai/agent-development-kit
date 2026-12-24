# The routing directory (IVR)

### 6.4a The routing directory (IVR)
Use it when calls go to several departments, lines or people, or when where a call goes depends on the hours or on an answer of the caller. With one transfer number (the simple track, §4.4) you do not need it: the transfer settings are enough, and without a directory the agent transfers by `project_attributes_setting_transfer_call_phone_numbers`.
The routing matrix becomes one setting, `project_attributes_setting_routing_directory`: a JSON object written as a string. The model never sees it whole: the template derives the routing tool, the questions and the transfers from it. A shortened, fictional example (every number is a test number):
```json
{
  "version": 1,
  "mode": "hybrid",
  "timezone": "America/Los_Angeles",
  "dial_format": "number",
  "intent_question": "In a few words, what is the call about?",
  "schedule": {
    "modes": [{"id": "bh", "days": ["mon","tue","wed","thu","fri"], "from": "08:00", "to": "16:59"}],
    "default": "ah",
    "dates": {"2026-12-25": "ah"}
  },
  "slots": [
    {"id": "urgency", "ask": "Is work stopped for several people right now?",
     "values": {"critical": "work is stopped for several people", "normal": "one person or a request"}}
  ],
  "intents": [
    {"id": "tech_support", "policy": "route_now", "title": "Something is not working",
     "examples": ["my VPN won't connect", "the printer is offline", "I'm locked out"]},
    {"id": "billing", "policy": "route_now", "title": "Invoices and payments",
     "examples": ["question about our invoice", "update our card on file"]},
    {"id": "general_question", "policy": "resolve_only", "title": "A question the knowledge base answers",
     "examples": ["what are your hours", "what does the plan include"],
     "resolve": "answer from the business information and the knowledge base; if the caller then needs a person, route with the matching intent"}
  ],
  "destinations": [
    {"id": "helpdesk", "label": "the help desk", "dial": "+16505550101", "on_no_answer": "oncall"},
    {"id": "oncall", "label": "the on-call engineer", "dial": "+16505550102",
     "announce": "I'm transferring you to the on-call engineer now."},
    {"id": "billing", "label": "billing", "dial": "+16505550103"},
    {"id": "billing_closed", "label": "billing after hours",
     "announce": "Billing is open Monday to Friday, 8 AM to 5 PM. Please call back then."}
  ],
  "rules": [
    {"when": {"intent": "tech_support", "urgency": "critical"}, "to": "oncall"},
    {"when": {"intent": "tech_support", "urgency": "normal"}, "to": "helpdesk"},
    {"when": {"intent": "billing", "schedule": "bh"}, "to": "billing"},
    {"when": {"intent": "billing", "schedule": "ah"}, "to": "billing_closed"},
    {"when": {"intent": "*"}, "to": "helpdesk"}
  ]
}
```
- `intents`: why people call; `examples` are short caller phrasings in the account's language. `policy`: `route_now` routes as soon as the intent and the slots its rules need are known; `resolve_only` is answered by the agent as `resolve` says and is routed only when the caller then needs a person; `resolve_first` tries `resolve` once and routes if that did not help or the caller asks for a person.
- `slots`: a question (`ask`) asked only when a rule needs its answer; `values` maps each value id to its meaning.
- `destinations`: `dial` in E.164 (`+1…`); `label` is how the agent names it; `announce` is said before the transfer; a destination without `dial` only says its `announce` (after-hours messages); `on_no_answer` names the destination to try when the line does not answer.
- `schedule`: `modes` with days and hours in `timezone`; `default` is the mode outside them; `dates` overrides single days (holidays).
- `rules`: `{"when": {"intent": …, <slot id>: <value id>, "schedule": <mode id>}, "to": <destination id>}`; a value may be a list (any of them). The first rule that matches wins, so the catch-all `{"intent": "*"}` goes last; every intent needs a rule or the catch-all.
- `mode`: `routing` (pure IVR), `support` or `hybrid` (answers what it can, routes the rest). `dial_format` stays `number`.
- In test mode every `dial` is a tester's number (§0.1, check N); the business's real lines go in only when the agent is approved for real calls.
Apply it, only when no call is in progress (§0.1):
1. Write the JSON as one string: `update_attribute` when the account has the setting, else create it with `newo_request` `POST /api/v1/customer/attributes` (§0.2).
2. `project_attributes_setting_transfer_call_phone_numbers` is empty (the old transfer map conflicts with the directory) and `project_attributes_setting_transfer_call_enabled` is `True`.
3. `reinstall_agent`, then read back the install report (`project_attributes_private_dynamic_cv2_install_report`, 5A.0 step 5): `installed` is true and no warning names the directory (`routing_without_platform_transfer` among them).
4. Test every destination at least once (§8.1). To change the matrix later, edit the JSON and repeat steps 1-4.

**What a check by calculation proves.** Comparing the rules with the client's table finds a wrong line in the rules. It does not show what the agent asks, hears and chooses. In a real project about 1,000 comparisons had no difference, and the first calls still went wrong: a bare department name was sent to the general line, and an unclear doctor's name was guessed. Say "checked by calculation, not yet by a call", and play these by voice for every time window: only the department; only a person's name; a name that two people share; "I don't know".

**No question twice.** Each clarifying question is asked once. After "I don't know", or an answer that does not help, the call goes to the default line for that time. Two people with the same name: ask which one, never choose. Check it after every change of the rules: a fix that adds a question can make a loop.

---
Where the § references lead (open one only when the step needs it):
- §0.1: `../../nfb-harness/SKILL.md`
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §4.4: `../../nfb-design/references/interview.md`
- §5A.0: `../../nfb-design/references/method-checklist.md`
- §8.1: `../../nfb-test/references/cases.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AQ: `checks-from-runs.md`

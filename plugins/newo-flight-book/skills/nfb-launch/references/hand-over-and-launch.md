# Hand-over, telephony, go-live and next phases

> **Pack note** (C14): §0.1 forbids reading sessions and logs of a production account, but steps 6.3-6.5 want the real calls analysed. Agree with the user before step 6.3 how the calls reach you. Default: anonymized transcripts that the customer gives or approves.

## 9. Hand-over and the next phases
Give the user: the account IDN, the phone number, `build-notes.md`, the sheet (requirements, cases, runs), the list of
open defects.
Then:
- **Phase 2** starts with its own short interview (§4 for the phase-2 reasons), the integrations (real booking system
  or CRM replacing the mock, with the business's API documentation), and **connecting the real line** to the agent:
  call forwarding from the business's number, or SIP, per the ADK. New rows go into the same sheet with phase 2.
- **Telephony (step 6.2), before the first trial launch**: ask who manages the business's phone line, then either (a) call forwarding from the current number to the agent's number (the carrier or the phone system sets it; a soft start forwards only unanswered or after-hours calls), or (b) a SIP connection from the business's phone system or contact center, per the ADK. Check it with a test call through the real number before any real caller reaches the agent.
- **Going live** needs the user's and the business owner's approval, real numbers and addresses, test mode off, and
  call transfer enabled on the account by Newo (ask with the ADK skill `draft-support-request`). Follow the ADK skills
  `prepare-go-live`, `run-uat` and `collect-signoff`.

---
Where the § references lead (open one only when the step needs it):
- §4: `../../nfb-design/references/interview.md`

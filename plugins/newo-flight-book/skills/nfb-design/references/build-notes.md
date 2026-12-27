# build-notes.md

## 5. The written result: `build-notes.md` and the sheet
### 5.1 `build-notes.md`
Write it in the user's working folder, show it, change it until the user says "yes". Template:
```markdown
# Build notes: <business name>, phase <n>
Account IDN: <after creation>          Agent phone: <after creation>
Track: <simple | standard | extended>  Monthly calls: <range>
Today: <from scratch | reception | call center | IVR>
AI position: <first | second (overflow/after hours) | behind IVR (options …)>
Primary scenario: <…>  Secondary: <…>
Test or live: <test | approved for live by …>
## Business card
- Name / country / languages (only one, or which others and how often) / time zone
- Short web address for bookings that can be said aloud (or: none, recommended)
- Locations (and how the caller's location is decided)
- Hours, holidays
- Owner e-mail and mobile (the test transfer number and the test report e-mail, §6.6); other testers only if the user named them
## Persona
- Name, voice, tone; greeting: "<sentence>"
## Call reasons (all, ranked) and phases
| # | Reason | Share | Phase | Handled how (self / hand over / transfer / not handled) |
## Phase-1 details per reason
- Booking / requests / leads: mode, services and durations, the field table (field | Required / Desirable | why), must / must not say
- Knowledge: tool (AKB / Studio / API later), sources, top questions
- Account-specific: hand over or mock; identification used today
- Routing (if any): destinations (test numbers), hours, rules
- Sales (if any): offer, qualification, hot lead, target action
## Hand-over and results
- Transfer (test number, hours) / messages and reports (addresses, fields) / after hours / urgent
## Never
## Sample dialogs
| Situation | From the business | Template | Decision (added / theirs / left out, why) |
## Systems (for phase 2): <names, API yes/no>
## Open questions
```

---
Where the § references lead (open one only when the step needs it):
- §6.6: `../../nfb-build/references/settings.md`

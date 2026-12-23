# Test users and the mock back end

> **Pack note** (C5): "TA tests" are now the SDA dialogs. `TU-xx` here is a test user ID, not a test case.

### 3.5 Authenticated support (level 3): test users, the mock back end and the TA tests
When a reason needs the caller's own data (balances, documents, bookings, an application's status), ask which systems hold that data (booking system, CRM, core banking, student or patient records) and whether they have an API, then explain the plan: "We recommend building a mock first: a stand-in that imitates your back end and gives the agent the same kind of answers. When everything is tested, you connect your real system (step 6.1)."
Propose the test users yourself (do not wait to be asked): about 10 synthetic people, each with a name, gender, age, a fake phone number, a fake e-mail address, the identifiers the agent will ask for, and a made-up situation that matches the requirements: for a student, whether the application and the transcripts were submitted, the grades, the degree; for a patient, the medical conditions that matter (a child, maternity), insured or not; for a bank customer, the balances, an overdue payment, a blocked card. Cover the happy path, a caller who fails authentication, a caller not found, and the situations the requirements single out. They go into the Test Users tab of the sheet (5A.2a); the user looks through them and corrects them.
The mock back end takes what the agent sends, authenticates the caller against the test users or refuses, and for an authenticated caller returns that user's data (history, balances, documents, whatever is being tested). Its records come from the Test Users tab, and nothing else. It is a separate Newo project, never an article in the knowledge base: `mock-project.md`.
The authenticated tests (SDA dialogs, §5.2) are sample dialogs built on the test users (5A.5): each names its test user, the identifiers the caller gives and the data the agent must say, plus the failed authentication dialogs. When the real system is connected (step 6.1), the SDA dialogs run again on it with test records the business creates for the same users.

### 5A.2a Test Users tab (authenticated support)
Mandatory as soon as there is one SDA dialog (an identified caller), for level 3 (§3.3, §3.5), and whenever a sample dialog names a person (§5A.2): every person named in the dialogs and test cases is a test user. One row per synthetic test user, about 10 rows: `User ID (TU-xx) | Name | Gender | Age | Phone (fake) | E-mail (fake) | Identifiers the agent asks for (date of birth, member, account or student number, ...) | Situation (the industry's fields: application and transcripts submitted, grades, degree; conditions, maternity, insurance; balances, overdue, card blocked) | Data the mock returns | Used in (SDA IDs)`.
- Synthetic only: never a real customer, patient or guest, never a real phone number or address. Phone numbers come from a reserved fictional range (in North America +1 555 01xx) and are written with a leading apostrophe; this tab is the one place in the sheet where such fake numbers appear.
- **Test card and account numbers look like real ones and are easy to say:** mixed digits in groups of four, like `4321 0123 5670 1234`. No long runs of one digit and no rows of zeros (not `4000 0000 0000 0102`): a tester loses count, and the speech recognition drops repeated digits. Every test user gets a different number with different last 4 digits. Make them up; never take a number from a real card. When the agent or the API does not check the card's checksum, choose a last digit that fails it, so that the number cannot be a real card. The full made-up number stands only in this tab and in the message that asks for a test call; everywhere else the last 4 digits.
- The tab is the source of the mock back end's records (§3.5): a change here is a change of the mock, made the same day.
- Sample dialogs at level 3 name their test user in the source row (`Test user TU-03`), and the caller's lines use that user's identifiers.

---
Where the § references lead (open one only when the step needs it):
- §3.3: `../../nfb-plan/references/phases-and-levels.md`
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A.2: `../../nfb-design/references/requirements-and-dialogs.md`
- §5A.5: `../../nfb-test/references/cases.md`

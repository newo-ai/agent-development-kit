# The plan: six stages and their steps

**The plan: six stages and their steps.** This is the content of the Implementation Plan tab. In the chat the user sees the six stages in six lines, and at a new stage the steps of that stage; the whole table only when they ask for it, in their language, with the times named as estimates.

_Stage 3._ Stage 3 applies only to the levels of automation chosen in §3.3 (level 2 needs 3.1; level 3 needs 3.2 to 3.4 and later 6.1); a step that does not apply stays in the table marked Not needed.

_Steps and sections._ The steps map to the NFB Harness: 1.1 is §2.1; 1.2 to 1.4 are §2.1a; 1.5 is §2.2 to §2.4; 1.6 is the Working Group below; 2.1 is §3.3; 2.2 is §3.1 and §3.2; 3.1 is §3.4; 3.2 to 3.4 are §3.5 and 5A.2a; 4.1 is §4, §5 and 5A.1; 4.2 is 5A.2; 4.3 is 5A.3 and 5A.4; 5.1 is §6 and §7; 5.1a is `../../nfb-build/references/payment-methods.md`; 5.2 is 5A.5; 5.3 is 5A.6 and §8; 5.4 is 5A.7; 6.1 is §3.5 and §9; 6.2 is §9; 6.3 to 6.5 are §9 and the ADK go-live.

_Step 4.2 and the creation._ The agent is created inside step 4.2, as soon as the user agreed to the lines of the dialogs, because the dialogs take their tool names from the installed contract. Then 5.1 is In progress while 4.2 and 4.3 go on; it is Done when the contract layer is installed and checked.

_Step 5.1a._ The payment methods are asked for in the turn in which the agent and its Knowledge Studio organization exist, so also inside step 4.2. The step stays In progress until both are attached, holds up nothing while the free part lasts, and never counts as the current step (the formula of `Current step` leaves it out, like 1.6).

_Steps 5.1 to 5.3._ Nothing is created for the automatic test calls: Knowledge Studio plays the customers (§8.2b). 5.2 is Done when the test cases are written. For a build with voice, the test caller must also read the voice cases (`check_only`), or the log must say `No test caller: <reason>`. 5.1 ends with the short health check, 5.3 has it once more with the first calls, and it comes again before the hand-over (`../../nfb-health-check/SKILL.md`, "An agent that this project builds"); it has no row of its own in the plan, only lines in the log. In 5.3 you start the text run yourself, then the voice run by the test caller when the build includes voice. The user is invited to call from 80% (§8.4).

| Step | Stage / step | Time | What we need from you | What we deliver |
|---|---|---|---|---|
| **Stage 1** | **Getting started and your materials** | **20-40 min** | | |
| 1.1 | Getting acquainted and the website | 3-5 min | your website; connect Knowledge Studio and Google Sheets; then the materials you have, and your earlier agent if there was one | the business card drafted from your website, with the page of each fact |
| 1.2 | Your materials | 5-10 min | a link to a shared folder (Google Drive or your data room) with what you already have: your requirements, the instructions of your call center, the routing matrix or charts of your current IVR, other materials for your human operators, a scope-of-work document | a list of what you shared and what each covers, and the questions it leaves open; the folder link kept in the plan |
| 1.3 | NDA (when you want one) | 1 day | sign the NDA we send through PandaDoc, before you share call data | the signed NDA linked in the plan |
| 1.4 | Call transcripts (strongly recommended) | 5 min | a link to transcripts or recordings of your operators' calls, best without names and numbers | the call reasons with their real shares, and sample dialogs and tests close to your real calls: the fastest path to success |
| 1.5 | How calls are handled today | 5-10 min | confirm the business card and the reasons people call | the call reasons with their shares, and the agent's functions |
| 1.6 | Working group and contacts | gathered over the project | the people on your side and their contacts, as each topic comes up | the Working Group tab, both sides |
| **Stage 2** | **The plan** | **5-10 min** | | |
| 2.1 | Levels of automation | 3-5 min | choose the level for each call reason | each reason on its level: 1 AI IVR (finds out why the caller calls and transfers to the right department), 2 general inquiries (the AI resolves them from the knowledge base), 3 caller-specific inquiries (the AI resolves them with the caller's own data) |
| 2.2 | The plan in phases | 3-5 min | choose what phase 1 covers | a three-phase plan and the target actions of phase 1 |
| **Stage 3** | **Knowledge and customer data** (only for the levels chosen) | **15-40 min** | | |
| 3.1 | The knowledge base (level 2) | 5-10 min | whether your knowledge base has an API; if yes, access to it; if not, a link to your articles, documents and the website pages to read | your knowledge base connected, or one built for you: Newo Knowledge Studio (31 pages or more; semantic search over up to tens of thousands of articles), or an Active Knowledge Base (AKB) for up to 30 pages |
| 3.2 | Your customer data systems (level 3) | 5-10 min | the systems that hold your callers' data (booking system, CRM, ...), with links to their API descriptions | the plan: a mock back end first, your real system after the tests (6.1) |
| 3.3 | Test users (level 3) | 10-15 min | look through the test users and correct them | the Test Users tab: about 10 synthetic users, each with a name, gender, age, fake phone number, fake e-mail and a made-up situation |
| 3.4 | The mock back end (level 3) | my work | nothing | a test API as a separate Newo project (installed in 5.1) that authenticates a test user or refuses, and returns that user's data (history, balances, documents) |
| **Stage 4** | **Designing the agent** | **20-55 min** | | |
| 4.1 | Technical requirements | 5-15 min | answer what the website and your materials did not say; say "yes" to the requirements | the Requirements tab |
| 4.2 | Sample dialogs | 10-20 min | agree the two or three main conversations one at a time in the chat, then read the rest and correct them | the Sample dialogs tab: how the agent should talk, case by case: your own calls, and the ones that callers of businesses like yours make |
| 4.2a | Get to know your Flight Book | 2 min | open the Flight Book and look at three tabs: Sample Dialogs, Test Cases with "CLICK HERE TO CALL", Implementation Plan | your project in one place, always up to date |
| 4.3 | Designing the agent's logic | 10-30 min, my work | nothing | the fields, tools, gates and scenarios designed from the sample dialogs |
| **Stage 5** | **Building and testing** | **a few hours to a few days** | | |
| 5.1 | Creating and setting up the agent | 5-10 min | say "yes" to the creation; your mobile number, if you have not given it yet (calls are forwarded to it during the tests) | the agent on the Newo template, with its phone number and settings checked |
| 5.1a | Attach your payment method | 5 min | a payment method in both accounts, the agent and Knowledge Studio, by the links in this row; only the owner of the account can add it; best done now | both accounts go on when the free part is used up: about 50 calls of the agent, and the sign-up bonus of Knowledge Studio (once per person) |
| 5.2 | Test cases | 5-10 min | look through them | the Test cases tab: one row per sample dialog, SDU (no identification) and SDA (an identified caller, built on the test users), the whole dialog in one cell |
| 5.3 | Test runs | 30-90 min | nothing at first: we test by text, then with automatic calls, several at the same time; early on one call from you with the button we send, to hear your agent; from 80% a few test calls, the main conversations first | every test case run and graded in the sheet |
| 5.4 | Error analysis and fixes | 1-3 hours, repeated | a business answer when a fix needs one | the agent at 95% reliability or higher |
| **Stage 6** | **Going live** | **a few days** | | |
| 6.1 | Your real systems (level 3) | depends on the system | access to your real back end; API keys only through a secure channel (below), never in the chat or the sheet | the mock replaced by your system, and the SDA dialogs run again on it |
| 6.2 | Telephony | 10-30 min | who manages your phone line; then either call forwarding from your current number to the agent's number, or the SIP details of your phone system or CCaaS platform | forwarding or SIP set up and checked with a test call through your real number |
| 6.3 | First trial launch: a few hours at night | one night | forward real calls to the agent for those hours | the real calls analysed and the defects fixed |
| 6.4 | Second trial launch: a whole night | one night | forward real calls for the night | the real calls analysed and the defects fixed |
| 6.5 | Full launch: one day or more | 1 day or more | forward real calls; who gets the reports | continuous monitoring and an error log |

---
Where the § references lead (open one only when the step needs it):
- §2.1: `../../nfb-discovery/references/website-and-connectors.md`
- §2.1a: `../../nfb-discovery/references/materials-and-secrets.md`
- §2.2, §2.3, §2.4: `../../nfb-discovery/references/calls-and-scope.md`
- §3.1, §3.2, §3.3: `../../nfb-plan/references/phases-and-levels.md`
- §3.4: `../../nfb-data/references/knowledge.md`
- §3.5, §5A.2a: `../../nfb-data/references/test-users-and-mock.md`
- §4: `../../nfb-design/references/interview.md`
- §5: `../../nfb-design/references/build-notes.md`
- §5A.1: `../../nfb-design/references/requirements.md`
- §5A.2: `../../nfb-sample-dialogs/references/writing-dialogs.md`
- §5A.3: `../../nfb-design/references/contract.md`
- §5A.4: `../../nfb-design/references/scenario-blocks.md`
- §5A.5: `../../nfb-test/references/cases.md`
- §5A.6: `../../nfb-test/references/scripted-voice-runs.md`
- §5A.7: `../../nfb-debug/references/grade-and-fix.md`
- §6: `../../nfb-build/SKILL.md`
- §7: `../../nfb-build/references/checks-a-r.md`
- §8: `../../nfb-test/SKILL.md`
- §9: `../../nfb-launch/references/hand-over-and-launch.md`

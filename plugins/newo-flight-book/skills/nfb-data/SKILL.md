---
name: nfb-data
description: Stage 3 of the NFB Harness (steps 3.1-3.4). Choose and fill the knowledge base of a Newo agent (AKB up to 30 pages, Knowledge Studio search from 31), upload files and publish them, list the customer data systems, and create synthetic test users and the mock back end. Use when a phase-1 call reason needs knowledge-base answers or the caller's own data.
---

# Stage 3: knowledge and customer data

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Needs:** the level of each call reason (`nfb-plan`). Do only the rows that apply.

| Step | Level | Do | Read first |
|---|---|---|---|
| 3.1 | 2 | Ask if a knowledge base with an API exists. If not, collect the articles, documents and pages, and count the pages. | `references/knowledge.md`; for files to upload or 31 pages and more also `references/studio-base.md` |
| 3.2 | 3 | Ask which systems hold the callers' data and if they have an API. Explain "mock first, real system in step 6.1". | `references/test-users-and-mock.md` |
| 3.3 | 3 | Propose about 10 synthetic test users yourself. Write the Test Users tab. Ask the user to correct it. | `references/test-users-and-mock.md` |
| 3.4 | 3 | Prepare the mock integration: a separate Newo project that imitates the API, with its contract and the records of the Test Users tab. It is installed in step 5.1. | `references/mock-project.md` |

The agent does not exist yet for a new project. Collect and prepare the knowledge now; write it into the agent in step 5.1 (`nfb-build` sends you back to `references/knowledge.md`).

## Easy to get wrong

- Up to 30 pages: always the AKB. Do not build a Studio search for it. You upload and publish yourself, after a yes in the chat; never send the user to a Studio page for it.
- 31 pages or more: a small base of the 30 most important pages first, the large one in the background (`references/studio-base.md`, part 0).
- The whole document goes in, not your digest of it.
- The user enters API keys in the settings or through the secure channel, never in the chat or the sheet.
- The mock is a project that gets a request and answers it. Test records in the knowledge base are not a mock.
- The mock returns its answer with `urgent_message` and `cv2_passthrough="tool_result"`. Without this mark the platform silences the answer, and the agent never says it.
- Test users are synthetic: reserved fictional phone numbers, no real person. Test cards have mixed digits, like `4321 0123 5678 1234`, never rows of zeros. Their values stand in full in the dialogs, the test cases and the text for the test caller, always the same, never as `[card number]` or `***`.
- Include a caller who fails authentication and a caller who is not found.

## Done when

- [ ] The knowledge source is chosen, and its link is in the row of step 3.1.
- [ ] At level 3: the user corrected the Test Users tab, and the mock project in `mock/` holds exactly its data, with found, not found, error and no answer.

Next: `nfb-design`.

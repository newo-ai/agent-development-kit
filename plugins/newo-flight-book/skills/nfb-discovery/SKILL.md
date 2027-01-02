---
name: nfb-discovery
description: Stage 1 of the NFB Harness (steps 1.1-1.6). Study the business website, welcome the user, offer the three ways (demo, automatic, together), connect Knowledge Studio and Google Sheets, collect materials, NDA and call transcripts, and agree how calls are handled today, why people call, the first stage and where the AI stands. Use when a new Newo agent project starts or its stage 1 is not finished.
---

# Stage 1: discovery, for a full agent built together with the user

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Result:** a business card drafted from the site, ranked call reasons with shares, the functions and the starting one, the AI position and the primary scenario, all confirmed by the user.

## Steps

| Step | Do | Read first |
|---|---|---|
| 1.1 | **The three ways, before this skill:** the website, then one question: a demo, a full agent automatically, a full agent together. Way 1: `nfb-demo`. Way 2: `nfb-auto`. **Way 3: this skill.** The user has answered it: never again. | `references/first-question.md` |
| 1.1 | The housekeeping: both connectors, one per message, then "now I read your site, my first question comes in about ten minutes". The crawl runs in a background subagent meanwhile. | `../nfb-harness/references/housekeeping.md` |
| 1.1 | The short welcome message of this way: **the six stages in six lines, no steps and no table**, and the request for the materials. | `../nfb-harness/references/how-to-ask.md`, `references/website-and-connectors.md` |
| 1.1 | Create the Flight Book as soon as Google Sheets works. In the same message ask for the materials, and for the instructions of and access to an earlier agent, if there was one. | skill `nfb-sheet` |
| 1.2 | Take the materials, as a folder link. Read the earlier agent, if there was one: ideas, not a contract to copy. | `references/materials-and-secrets.md` |
| 1.3 | Offer the NDA before any call data is shared. | `references/materials-and-secrets.md` |
| 1.4 | Recommend call transcripts, in a message of its own. An agent of this business exists already: read its calls yourself. | `references/materials-and-secrets.md` |
| 1.5 | Ask how calls are handled today and the monthly volume. Propose the call reasons. **Show the diagrams of this kind of business, with its own examples and benefits**, then let the user choose the stage. Name the functions. Set the AI position. | `references/calls-and-scope.md`, `../nfb-plan/references/terms-and-diagrams.md` |
| 1.5 | **A restaurant or a bar:** look for the button "Reserve a table" on its Google Maps page, then ask which booking system it uses. | `references/restaurant-booking.md` |
| 1.5 | **Is there a sample agent for this industry?** `python3 tools/samples.py questions <industry>` (restaurant, ivr-support) names the few facts that decide which one becomes the base. Take them from the website and the talk, ask only what is left, and write them into `contract/requirements.json`. **Never show the user the samples to choose from: you choose.** | `../nfb-harness/references/samples.md` |
| 1.5 | **An interview with a fixed list of questions:** there is a template card **(planned)**. Read it now for its questions; the call reasons, the stage and the AI position are agreed as always. Promise no short design: that comes only when the card's template is in the installed contract. | `references/template-cards.md` |
| 1.6 | Add people to the Working Group as topics come up. Never ask for the full list. | `../nfb-sheet/references/project-tabs.md` |

`references/example-opening.md` shows the tone of a first dialog; open it only if the tone is not clear.

## Easy to get wrong

- No website is a normal start, not a problem. Never ask for the website a second time.
- Do not make the user wait for the crawl.
- Do not name connectors in the message with the three ways, or two connectors in one message. If the user opens with the website, your first message is the greeting with the three ways.
- Do not load the user with details at the start: three ways, then one connector per message, nothing more.
- **This way takes about three hours with the user's answers.** They lose patience or time: offer once to finish it alone, by `nfb-auto`, with everything they have decided so far.
- After you add a connector, the user quits the coding program completely and opens it again; only then it is in the list and can be signed in. Save the state first (`nfb-harness`, "Every turn"). The steps for each program: `references/connectors.md`, "Restart the app after adding a server".
- Do not leave out the transcripts because they are "private": read what the user sent and what the agent's own calls say ("Live calls" in `../nfb-harness/SKILL.md`). Only for health data they must be anonymized.
- The user often gives details of later stages at once (an API, a transfer number, the data to collect). Write them in the session log and go on with step 1.1. Do not open the files of stages 2 to 5 for them.
- Do not plan the integration now. Record only system names and whether they have an API.
- Call the callers what the industry calls them (patients, guests, customers).

## Done when

- [ ] The user confirmed the call reasons, their order, the stage and the AI position.
- [ ] The functions and their order are in `build-notes.md`; an industry with samples: `contract/requirements.json` is filled and `samples.py pick` named the base.
- [ ] Steps 1.1-1.5 are Done or Not needed in the plan. Step 1.6 stays open during the project.

Next: `nfb-plan`.

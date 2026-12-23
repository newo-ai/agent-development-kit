---
name: nfb-discovery
description: Stage 1 of the NFB Harness (steps 1.1-1.6). Study the business website, welcome the user, connect Knowledge Studio and Google Sheets one at a time, collect materials, NDA and anonymized transcripts, and agree how calls are handled today, why people call, the first stage and where the AI stands. Use when a new Newo agent project starts or its stage 1 is not finished.
---

# Stage 1: discovery

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**Result:** a business card drafted from the site, ranked call reasons with shares, the functions and the starting one, the AI position and the primary scenario, all confirmed by the user.

## Steps

| Step | Do | Read first |
|---|---|---|
| 1.1 | Ask the first question with buttons, "no website" included, and nothing else. Skip it if the user already gave a website, a document or a description. | `references/first-question.md` |
| 1.1 | When you have the website or another source: start the crawl in the background and send the short welcome message in the same turn. | `../nfb-harness/references/how-to-ask.md`, `references/website-and-connectors.md` |
| 1.1 | Only if a connector is missing: ask for it, one per message, Knowledge Studio, then Google Sheets. | `references/connectors.md` |
| 1.1 | Create the Flight Book as soon as Google Sheets works. | skill `nfb-sheet` |
| 1.2 | Ask for existing materials as a folder link. | `references/materials-and-secrets.md` |
| 1.3 | Offer the NDA before any call data is shared. | `references/materials-and-secrets.md` |
| 1.4 | Recommend anonymized transcripts, in a message of its own. | `references/materials-and-secrets.md` |
| 1.5 | Ask how calls are handled today and the monthly volume. Propose the call reasons. Let the user choose the stage. Name the functions. Set the AI position. | `references/calls-and-scope.md` |
| 1.6 | Add people to the Working Group as topics come up. Never ask for the full list. | `../nfb-sheet/references/project-tabs.md` |

`references/example-opening.md` shows the tone of a first dialog; open it only if the tone is not clear.

## Easy to get wrong

- No website is a normal start, not a problem. Never ask for the website a second time.
- Do not make the user wait for the crawl.
- Do not name connectors in the message that asks for the website, or two connectors in one message. If the user opens with the website, your first message is the welcome message, and it ends with the first missing connector.
- A new connector works only in a new session. Save the state first (`nfb-harness`, "Every turn"), then ask the user to start a new session in this folder.
- Do not read transcripts before the NDA is signed or declined, or when they are not anonymized.
- The user often gives details of later stages at once (an API, a transfer number, the data to collect). Write them in the session log and go on with step 1.1. Do not open the files of stages 2 to 5 for them.
- Do not plan the integration now. Record only system names and whether they have an API.
- Call the callers what the industry calls them (patients, guests, customers).

## Done when

- [ ] The user confirmed the call reasons, their order, the stage and the AI position.
- [ ] The functions and their order are in `build-notes.md`.
- [ ] Steps 1.1-1.5 are Done or Not needed in the plan. Step 1.6 stays open during the project.

Next: `nfb-plan`.

# Knowledge base: AKB or Knowledge Studio

> **Pack note** (C13): the template's plan row 3.1 says "AKB under 100 articles". The rule here is newer: up to 30 pages the AKB, 31 or more Knowledge Studio.

### 3.4 The knowledge base (level 2)
Ask one question first: "Do you already have a knowledge base for your support, with an API we can query?"
- **Yes**: ask for access to it. It is wired in phase 1 as a read-only source (§3.2, the exception for a knowledge or search API): `project_attributes_setting_knowledge_source` and the external knowledge base settings. The user enters its keys in the settings themselves, never in the chat.
- **No**: we build it. With up to 30 pages the platform's simpler method, the Active Knowledge Base (AKB), is always used; with 31 pages or more, Newo Knowledge Studio gives semantic search over up to tens of thousands of articles. Ask for what fills it: the articles, the documents and the links to the pages of the website the system should read.
- **Building it in Knowledge Studio** (31 pages or more only; up to 30 pages the knowledge goes into the AKB through `newo_request`, §6.5, and none of the steps below are used), in this order (your work; the user only says yes to the estimate): `add_web_sources` for pages, `add_text_source` for documents and texts → `estimate_build` → show the user the price and get a yes (below) → `start_rebuild` approved at no less than the estimate (never set a lower cap of your own: it stops the build half-way) → publish the version → `get_connection_snippet` (platform newo) → connect it to the agent (to confirm with Newo: which setting) → one test question. A build runs in the background: go on with other steps meanwhile.
- **Texts go in through `add_text_source`**, one call per document, up to 200,000 characters each: read the document yourself and pass its text. It needs no key and nothing from the user. Do not use an upload session: its command needs a Knowledge Studio key that a user signed in through the browser does not have.
- **Never spend without a "yes".** The tool says that a build within the budget needs no approval; this harness does. Before `start_rebuild`, one message: what will be built, how many articles or pages, and the price in dollars ("Building the search over 180 articles costs about $4.40. Shall I start?"). When the estimate gives only tokens, say that the price is not known in dollars and give the tokens; never invent a price. Say articles as the user counts them, not files.

### 6.5 Knowledge
**Up to 30 pages: the AKB, always**. Count the pages that hold what callers ask (website pages, documents).

_How._ Up to 30: put each page or article into the agent's AKB with `newo_request` `POST /api/v1/akb/append-manual` (the persona of `GeneralManagerAgent`; ADK api.md, AKB): `topic_name` a clear title, `topic_summary` the answer, `topic_facts` the facts and the ways callers ask, `labels` copied from the existing topics. First read the existing topics (`GET /api/v1/akb/topics`), because the creator may already have added some, and add only what is missing. Check that `project_attributes_setting_knowledge_source` is not `akb_studio`.

_Never._ For such an agent never call `add_web_sources`, `estimate_build`, `start_rebuild`, `publish_to_staging`, `promote_to_production` or Autopublish: they build a Knowledge Studio search index, spend Studio tokens and are not needed.

_After the articles are in._ When no call is open, call `reinstall_agent` (the "yes" to the articles covers it; name it in that list). The contract offers the search tool only when there is something to search, and it looks at that when it is installed. Then read `knowledge_search` in the install report:
- `available: true`, and `why` names the articles or the source: done.
- `available: false`: read the topics back. They are missing: add them and install again. They are there: write it under "For Newo" in `build-notes.md` and go on.
- No such key: an older template, which always offers the tool. Go on.

Do the same after a base is emptied (then `available: false` is right), and after an external source or Knowledge Studio is connected or switched off.

_Check._ Check one knowledge question in the sandbox chat.

**Two different publications; never mix them.** (a) Publishing a search index in Knowledge Studio: only on the Knowledge Studio path below. (b) The agent itself has no publish step: an attribute takes effect when it is written, the contract after `reinstall_agent`. With the AKB there is nothing to publish: never ask the user to publish anything, never send them to a Knowledge Studio page for it.
31 pages or more, and only then: Knowledge Studio (sources, build, the top questions as tests, connection to the agent
).

---
Where the § references lead (open one only when the step needs it):
- §3.2: `../../nfb-plan/references/phases-and-levels.md`

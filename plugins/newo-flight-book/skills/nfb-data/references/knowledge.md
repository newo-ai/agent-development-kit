# Knowledge base: AKB or Knowledge Studio

### 3.4 The knowledge base (level 2)
Ask one question first: "Do you already have a knowledge base for your support, with an API we can query?"
- **Yes**: ask for access to it. It is wired in phase 1 as a read-only source (§3.2, the exception for a knowledge or search API): `project_attributes_setting_knowledge_source` and the external knowledge base settings. The user enters its keys in the settings themselves, never in the chat.
- **No**: we build it. With up to 30 pages the platform's simpler method, the Active Knowledge Base (AKB), is always used; with 31 pages or more, Newo Knowledge Studio gives semantic search over up to tens of thousands of articles. Ask for what fills it: the articles, the documents and the links to the pages of the website the system should read.
- **Building it in Knowledge Studio** (31 pages or more): your work from the first file to the publication, without the Studio page; the user only says yes. The steps: `studio-base.md`, parts 1, 3 and 4. A build runs in the background: go on with other steps meanwhile, on the small base of `studio-base.md`, part 0.
- **Files are uploaded, not retyped.** A document on the user's computer goes in through an upload session (`studio-base.md`, part 1): no key, and the text does not pass through the conversation. Never load a digest in place of the document.
- **Never spend without a "yes".** The tool says that a build within the budget needs no approval; this harness does. Before `start_autopublish` or `start_rebuild`, one message: what will be built, how many articles or pages, and the price in dollars ("Building the search over 180 articles costs about $4.40. Shall I start?"). When the estimate gives only tokens, say that the price is not known in dollars and give the tokens; never invent a price. Files that Studio has not read yet make the price too low: read `warnings` (`studio-base.md`, part 3). Say articles as the user counts them, not files.

### 6.5 Knowledge
**Up to 30 pages: the AKB, always**. Count the pages that hold what callers ask (website pages, documents).

_How._ By default, put each page or article into the agent's AKB with `newo_request` `POST /api/v1/akb/append-manual` (the persona of `GeneralManagerAgent`; ADK api.md, AKB): `topic_name` a clear title, `topic_summary` the answer, `topic_facts` the facts and the ways callers ask, `labels` copied from the existing topics. First read the existing topics (`GET /api/v1/akb/topics`), because the creator may already have added some, and add only what is missing. Check that `project_attributes_setting_knowledge_source` is not `akb_studio`.

_Long documents._ A document that you would have to shorten to write it as topics is uploaded instead, and Studio publishes it into the same AKB: `studio-base.md`, parts 1 and 2. The top questions stay topics of your own, with the ways callers ask. Do not keep one fact in both.

_Never._ For such an agent never call `estimate_build`, `start_rebuild`, `publish_to_staging`, `promote_to_production` or Autopublish, and never pass `use_search_index`: they build a Knowledge Studio search index, spend Studio tokens and are not needed.

_After the articles are in._ When no call is open, call `reinstall_agent` (the "yes" to the articles covers it; name it in that list). The contract offers the search tool only when there is something to search, and it looks at that when it is installed. Then read `knowledge_search` in the install report:
- `available: true`, and `why` names the articles or the source: done.
- `available: false`: read the topics back. They are missing: add them and install again. They are there: write it under "For Newo" in `build-notes.md` and go on.
- No such key: an older template, which always offers the tool. Go on.

Do the same after a base is emptied (then `available: false` is right), and after an external source or Knowledge Studio is connected or switched off.

_Check._ Check one knowledge question in the sandbox chat.

**Two different publications; never mix them.** (a) Publishing knowledge from Knowledge Studio, into the AKB (`method: "akb"`) or as a search index: you do it with the tools, after a yes in the chat (`studio-base.md`). (b) The agent itself has no publish step: an attribute takes effect when it is written, except the hours, the greeting and the names (`../../nfb-harness/references/platform-tools.md`, "The account setup"); the contract after `reinstall_agent`. Topics you wrote yourself with `append-manual` need no publication. Never send the user to a Knowledge Studio page to publish; the one case in which its owner must act there is in `studio-base.md`, part 3, point 5.

**31 pages or more, and only then: Studio search**, `studio-base.md`, parts 1, 3 and 4. **Always in two stages** (part 0 there): a small base first, so that the agent can answer within minutes, and the large one in the background.

---
Where the § references lead (open one only when the step needs it):
- §3.2: `../../nfb-plan/references/phases-and-levels.md`

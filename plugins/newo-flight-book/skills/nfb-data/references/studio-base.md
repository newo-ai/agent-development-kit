# Files and a large base through the Knowledge Studio tools

You do all of this yourself with the tools of the Knowledge Studio connector; the user only answers questions in the chat. Open this file when files must be uploaded, or when the base has 31 pages or more.

**What still needs the person** (say it when it comes up, not before): the sign-in and the consent, once; the permission to publish, which ends after 30 days (`grant_expired`: sign in to the connector again and allow it); a card or a top-up; connecting Newo again when it was disconnected; recordings or transcripts of calls, which go in only on the Studio page, where consent and anonymisation run.

## 1. Bring the sources in

**The whole document goes in, never your digest of it.** In one project a catalog of 1.3 million characters was "loaded" as a summary of 4,000: the agent knew almost nothing of it, and the plan said Done. Compare what went in with the size of the original before you write Done.

| What you have | Tool |
|---|---|
| Public pages of the website | `add_web_sources`. Files linked from a page do not come with it: upload them |
| A file on the user's computer (PDF, Word, Markdown, text, spreadsheet, JSON, HTML; up to 40 MB each; a PDF up to 300 pages, so split a longer one) | the upload below |
| A short text you wrote or the user pasted | `add_text_source`, up to 200,000 characters |

First `list_versions`: `version_id` is the open version. The version in Production is read-only: `make_copy` first.

_The upload._ The file goes straight from the disk to Studio, not through the conversation.
1. Compute the size and the SHA-256 of each file locally (`shasum -a 256`, `sha256sum` or `Get-FileHash`). Do not print the file into the chat.
2. `create_upload_session` with `version_id`, `files` (`name`, `size`, `sha256`; up to 500) and an `idempotency_key`.
3. Run the returned `shell.posix` or `shell.powershell` lines exactly as they are, in the folder of the files. They carry a code for this one session, so no key is needed. Do not copy them into the notes, the sheet or the chat.
4. `complete_upload_session`. Read the whole answer: `missing` was not received, `failed` has a reason, `duplicates` are there already.
5. `needs_confirmation`: a file of more than 20 pages has scanned pages that must be read as pictures, and that costs money. Tell the user the file and the number of pages and ask; then the same call with `confirm_page_reading: true` (or `false` to leave it out) and a new `idempotency_key`.

A session lives 24 hours, and at most three can be open. `upload_expired`: start a new one.

Then `list_sources`: each source is there, selected, and none has failed. A source that nobody should hear about (prices for partners, internal rules) is left out with `exclude_source`.

## 2. Up to 30 pages, with uploaded files: publish into the AKB

This is for documents that are too long to write as topics by hand (§6.5 has the choice). Nothing is indexed, and no search is built.
1. `publish_version` with `version_id`, `method: "akb"` and an `idempotency_key`. It changes nothing yet: it returns `summary` and `confirmation_code`.
2. Show the summary in plain words and ask. It replaces the topics that Studio published before; the topics you wrote by hand stay, so do not keep the same facts in both places.
3. After a clear yes, the same call with the same arguments plus `confirmation_code`. Never send the code without a yes to this very summary.
4. `workspace_busy`: a file is still being read. Repeat the same call with the same `idempotency_key` after the time it names.
5. `state` is `completed`: go to part 4.

Studio puts the text in as it stands, cut into pieces of up to 8,000 characters. It adds no questions the way callers ask them. For the top questions write topics by hand.

## 3. 31 pages or more: Studio search

One run builds, tests and publishes.
1. **The questions.** `import_test_cases`: at least 10 of the top questions, each with `question`, `expected_answer` and `key_facts` (1 to 3 short texts that the answer must contain). Take the answers from the sources, not from what the agent says. The first set you import is the official one.
2. **The price.** `estimate_autopublish` with `version` (the open version) and `publish: "production"`. `billing_estimate.total_micros` is the price in millionths of a dollar (4,400,000 is $4.40); `tokens_high` is a reserve, not a price. `indexing_unknown: true` means that the building of new articles is not in the price yet: say so. The estimate is valid for 30 minutes.
3. **One message, one yes**, for the money and for the publication: "Reading and building 180 pages costs about $4.40. I test it on 12 questions and publish it to your agent. Shall I start?" No price in dollars in the answer: say so and give the tokens; never invent one.
4. `start_autopublish` with the `estimate_id` and an `idempotency_key`. Then `get_autopublish` from time to time, and other work meanwhile. While it runs, other changes in Studio return `autopublish_running`.
5. **Did it publish?** Read `get_publish_status`; a finished job alone is no proof.
   - The first publication creates Production, prepares Staging and connects the agent.
   - Production was there before: the new version is only in Staging. Show the result of its test next to the one in Production, then `promote_to_production`: the first call returns a summary and a code valid for 10 minutes, and the second one, after a yes, sends the code. When Staging scored lower, do not force it: say which questions got worse.
   - The job ended `awaiting_approval`: nothing is published. `get_publish_status` lists the request; after a yes, `publish_version` with its id as `confirmation_code`.

_Studio refuses because the base is small._ Studio counts for itself: one for a website page, the pages for a PDF, and only one for a Word, Markdown or text file, however long. You counted 31 or more and it counted fewer: pass `use_search_index: true` to `start_autopublish`, and note both counts in `build-notes.md`. Never use it to build a search for a small base.

_It went wrong after publishing._ `rollback`, in the same two steps, brings the previous Production back.

_A build without publishing_ (only to look at the articles): `estimate_build`, a yes, `start_rebuild` approved at no less than the estimate (a lower cap of your own stops the build half-way), `get_job`.

## 4. Before anyone calls: does the agent search?

Published does not mean that the agent uses it. The contract offers the search tool only when there was something to search at the moment it was installed. An agent created with an empty base does not have it yet.
1. After part 3: `get_publish_status`, field `agent`. `studio_search_connected` is `true`; otherwise do what `next_action` says.
2. No call or chat is open: `reinstall_agent`, then `knowledge_search` in the install report (§6.5, "After the articles are in").
3. Ask one question in the sandbox chat whose answer stands only in the new sources. No answer from the base: end this chat, wait a minute, open a new one and ask again. Still none: "For Newo" in `build-notes.md`, and no invitation to call.
4. The same question by voice is the first case of the voice run. The chat does not prove the phone.

(The way without the Studio page ran from upload to Production once, on 26.12.2026, with answers checked in the chat only: treat the voice part as **to confirm**.)

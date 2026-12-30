# Files and a large base through the Knowledge Studio tools

You do all of this yourself with the tools of the Knowledge Studio connector; the user only answers questions in the chat. Open this file when files must be uploaded, or when the base has 31 pages or more.

**What still needs the person** (say it when it comes up, not before): the sign-in and the consent, once; the permission to publish, which ends after 30 days (`grant_expired`: sign in to the connector again and allow it); a card or a top-up; connecting Newo again when it was disconnected; sometimes, an agent that lost its connection to a published base (part 3, point 5); recordings or transcripts of calls, which go in only on the Studio page, where consent and anonymisation run.

## 0. A large base comes in two stages

The user should hear their agent answer today, not after the last document was read. With 31 pages or more:

1. **The small base first.** Choose the pages that answer most calls: hours, prices, services, policies, the FAQ, contacts; **30 at most** (Studio counts, part 3, "Studio refuses"). Bring only these in (part 1) and publish them into the AKB (part 2). No search is built.
2. Check that the agent finds them (part 4) and ask one question in a new chat. Go on with the contract, the test cases and the text run on this base. After it the user may hear the agent once (`../../nfb-test/references/run.md`, §8.4a).
3. **The large base in the background.** Add the other pages and files to the same open version (part 1). **Topics that you wrote by hand go in too**, with `add_text_source`: once the search is connected, the agent looks only there, and a topic that stands only in the AKB is no longer found. Then the price, the one yes and `start_autopublish` (part 3).
4. **The switch.** The publication connects the agent to the large base. Not in the middle of a run or a call: finish the current case first. Then part 4 again, with two questions: one that the small base already answered, and one whose answer stands only in the large one. Both must be right.
5. The knowledge cases that ran on the small base run again, in the same cells.

Do not do it the other way round, and do not build both at once. The large build fails or waits for a "yes": the agent goes on with the small base; say in one line which topics it does not know yet.

(The parts are checked one by one, below. **To confirm:** the whole way from the small to the large base on one agent.)

## 1. Bring the sources in

**The whole document goes in, never your digest of it.** An agent that gets a summary of a catalog cannot answer from the catalog. Compare what went in with the size of the original before you write Done.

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
4. `workspace_busy`: repeat the same call with the same `idempotency_key`; with "Saving" after a few seconds, while a file is still being read after the time it names. This holds for every Studio call.
5. `state` is `completed`: go to part 4, point 2.
6. Studio refuses because it counted more than 30 pages (it knows the pages of a PDF only after reading it): go to part 3.

Studio puts the text in as it stands, cut into pieces of up to 8,000 characters. It adds no questions the way callers ask them. For the top questions write topics by hand.

## 3. 31 pages or more: Studio search

One run builds, tests and publishes.
1. **The questions.** `import_test_cases`: at least 10 of the top questions, each with `question`, `expected_answer` and `key_facts` (1 to 3 short texts that the answer must contain). Take the answers from the sources, not from what the agent says. The first set you import is the official one.
2. **The price.** `estimate_autopublish` with `version: "new_copy"`, `source: "open"` and `publish: "production"`. `billing_estimate.total_micros` is the price in millionths of a dollar (4,400,000 is $4.40); `tokens_high` is a reserve, not a price. The estimate is valid for 30 minutes.
   - **Read `warnings` every time.** A file that Studio has not read yet counts as about two articles, however long it is, so the price comes out far too low. Only a warning says it ("… not been read yet … the cost can be higher than shown"); no other field does.
   - `indexing_unknown: true`: Studio has no forecast of the new articles, or no price for them. Say that this part is not in the price.
3. **One message, one yes**, for the money and for the publication: "Building the search costs about $4.40. I test it on 12 questions and publish it to your agent. Shall I start?" With unread files, never promise the sum: "Studio shows $0.30 now, but it has not read your 180-page file yet, so the real price will be higher; how much, it cannot say. Shall I start?" No price in dollars in the answer: say so and give the tokens; never invent one.
4. `start_autopublish` with the `estimate_id` and an `idempotency_key`; leave out the arguments of the estimate (repeated ones must be the same). It may start right after the upload and reads the files itself: no `start_rebuild` before it. `workspace_busy`: part 2, point 4. Then `get_autopublish` from time to time, and other work meanwhile. While it runs, other changes in Studio return `autopublish_running`.
5. **Did it publish?** Read `get_publish_status`; a finished job alone is no proof.
   - The first publication creates Production, prepares Staging and connects the agent.
   - Production was there before: the new version is only in Staging. Show the result of its test next to the one in Production, then `promote_to_production`: the first call returns a summary and a code valid for 10 minutes, and the second one, after a yes, sends the code. When Staging scored lower, do not force it: say which questions got worse.
   - Production is there, but the agent does not use it (`project_attributes_setting_knowledge_source` is not `akb_studio`): call `publish_version` and do the next step that its answer names. Almost always it is one more call of yours. When it says that the owner must act in **Connections** on the Studio page (a lost key, or a Production that was not published for this agent), ask the user for exactly that and say why. This is the only case in which you send them there.
   - The job ended `awaiting_approval`: nothing is published. `get_publish_status` lists the request; after a yes, `publish_version` with its id as `confirmation_code`.

_Studio refuses because the base is small._ Studio counts for itself: one for a website page, one for a Word, Markdown or text file, however long, and the pages for a PDF, but only one until it has read that PDF. So a big PDF is "small" right after the upload. You counted 31 or more and it counted fewer: pass `use_search_index: true` to `start_autopublish`, and note both counts in `build-notes.md`. Never use it to build a search for a small base.

_It went wrong after publishing._ `rollback`, in the same two steps, brings the previous Production back.

_A build without publishing_ (only to look at the articles): `estimate_build`, a yes, `start_rebuild` approved at no less than the estimate (a lower cap of your own stops the build half-way), `get_job`.

## 4. Before anyone calls: does the agent search?

Published does not mean that the agent uses it. The contract offers the search tool only when there was something to search at the moment it was installed. An agent created with an empty base does not have it yet.
1. `get_publish_status`, field `agent`, read from the agent itself. After part 3 `studio_search_connected` is `true`; otherwise do what `next_action` says. After `method: "akb"` it stays `false`, and that is right: the agent answers from its own AKB; do not follow a `next_action` that offers to publish the search.
2. After `publish_version` the contract installs itself again, within seconds when nobody talks to the agent, otherwise when the open conversation has ended (a silent chat closes after about 10 minutes). So do not call `reinstall_agent` yourself right away. Call `get_publish_status` every half a minute until `agent.search_state` is `available`.
   - `empty`: the agent was installed with nothing to search. Still `empty` a minute after the last conversation ended: `reinstall_agent` once, never while a call or chat is open: an install in the middle of a conversation mixes old and new settings.
   - `off`: the search is switched off in the agent's settings. Ask before you switch it on.
   - `own`: the agent searches with a function list of its own. Go to point 3.
   - `null`: the agent did not report it, or did not answer in time. Read once more; still `null`: go to point 3, the new chat is the proof.
3. Ask one question whose answer stands only in the new sources, in a **new** sandbox chat: one that began before the install does not get the search. No answer from the base: write nothing in this chat for 11 minutes (it closes about 10 minutes after the last message; do other work meanwhile), then open another new chat and ask again. Still none: "For Newo" in `build-notes.md`, and no invitation to call.
4. The same question by voice is the first case of the voice run. The chat does not prove the phone.

(Checked: one file uploaded and built with a separate `start_rebuild`; the same base through `estimate_autopublish` and `start_autopublish` to Production, with 10 questions and `use_search_index: true`; one `reinstall_agent` on an agent with an empty base, after which the first new chat found the answer; the contract that installs itself after `publish_version`, with nobody talking and with an open chat; `search_state` `available` on an agent with a published search. **To confirm:** the same after Autopublish and `promote_to_production`; a large base; the search by voice.)

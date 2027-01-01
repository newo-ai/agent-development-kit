# The checkpoints

**How** says who looks: _tool_ = `tools/health_check.py`; _read_ = you, in the texts or the calls. The rule itself stands in the file of the last column; read it only for a hit.

## A. Is the agent complete?

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H0 | **The agent was built on the Flight Book harness:** a Flight Book with approved sample dialogs, and a contract made from them | the same mistakes come back after each fix | tool (no link, no contract); read (whose texts are in the layer) | `after-the-check.md`: migrate |
| H1 | The contract is installed, without conflicts, warnings or keys that nobody reads | a rule that was "added" does not work | tool | check AP |
| H2 | You know the version of the template, and which improvements are switched off and why | it lacks what newer agents have | tool, then read | `../../nfb-change/references/old-agent-update.md` |
| H3 | The timer connector `notification_timer` is there, events arrive ("Subscriptions not found" is not in the log) | late answers, no check when the line goes quiet | tool, log | check Z |

## B. The conversation

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H4 | **On a call the agent says what it heard before every tool**, and never the same words each time. In the last calls nobody waits more than about 6 seconds without a word. **The text of the contract proves nothing here, the calls do:** the tool counts them from the events of the voice calls (`--events`); below 90% it is a RED | silence, "hello?", hanging up | tool | `../../nfb-contract-forge/references/step-text.md` |
| H44 | **The contract itself gives the agent words before EVERY tool:** the routing tool, the searches, the message, and a tool that only notes a value as well. Words are a commit phrase, or "FIRST say ..., THEN call it" in the tool's description or its step. Checked apart from H4: H4 counts what happened in the calls, H44 finds the tool that was never played. A noting tool without words costs seconds of silence by voice: take its value as an argument of the action and switch it off | silence before an answer, "hello?" | tool | `../../nfb-contract-forge/references/step-text.md`, "Words before every tool" |
| H46 | **Danger comes first:** the rule for an emergency stands in the scenario that takes the FIRST request, and the message to the team about an emergency does not wait for a name or a number. The emergency number comes from the setting of the account, not from the text of an industry | in danger the agent asks for a name first | read: the first scenario, the gate of the message; then one text case | `../../nfb-contract-forge/references/known-steps.md` |
| H5 | No text orders silence, and no call has "..." or markup as a line | the agent says "silence" aloud, or stops | tool | check H |
| H6 | No `[[bracket]]` is left in what the model reads. Only `[[setting]]` is filled in: `[[setting\|other text]]` stays as it is | the bracket, or no value | tool | check AR |
| H7 | What the caller must hear stands in the step, word for word; every question is written out | it is left out | tool, read | `../../nfb-contract-forge/references/step-text.md`; check V |
| H8 | Every action with an effect (booking, message, transfer, cancellation) has a gate, and the gate holds every must-ask item | it acts too early, or without the name | tool, read | pitfalls G1 to G5 |
| H9 | A finished action does not run twice with the same data | two messages, two bookings | tool | pitfalls T11, T15 |
| H10 | The dialogs speak of days: the calendar is on, and a weekday is enough | "which date is that?" | tool | check AS |
| H20 | **A phone number** counts only after it was read back and confirmed; that question stands alone; the number the caller rings from is not asked for again. **The last four digits it says are the caller's own**, compared with the session, and never the words "the last four digits"; no number arrived (a web call, a hidden number): it asks for one | wrong call-back number; the caller hears a stranger's digits | tool (the words, in English and Spanish), read the calls (the digits, other languages) | pitfalls F13, G9, G12 |
| H41 | **Letters are read with one table** (being tested): all 26 letters, each with one word, the same everywhere, when the agent reads an e-mail address or a spelled name back by voice. A table with fewer letters, two words for one letter, or a word that does not begin with it is a RED | a letter with an invented word, a wrong address | tool, for tables in English: the contract, and the calls (one letter, two words); other languages: read | `../../nfb-contract-forge/references/voice-and-chat.md`, part 1 |
| H42 | **A chat has its own words**, when the agent has a chat for customers: the chat version is on, or each read-back says what happens in a chat: what is typed is exact and is not asked about again; consent, booking and cancellation still are. A step of the layer without a word about the chat is a RED, one of the template a LOOK | "Is that right?" after a number the person typed | tool (steps in English; "is that right?" after a typed number or address); **read in the chats: was a check, a transfer or a message to the team announced, and never started?** | `../../nfb-contract-forge/references/voice-and-chat.md`, part 2 |
| H21 | Every answer of a tool has a way on: found, nothing found, refused, no answer | "I'm sorry, I can't", and the end | read | pitfalls T4, T14, T15; check AB |
| H22 | **The agent promises only what happens.** "I'm passing it on" is said together with the action; "sent" only after the result; nothing is said about what the team will do | a message that nobody got | read the calls: each promise has its tool | pitfalls T5, T7, T12 |
| H23 | A link by text: the agent knows that the first text to a new number comes later, and waits with the goodbye | the caller waits for a text, or hangs up before it | read | `../../nfb-contract-forge/references/known-steps.md`, "After the link" |
| H36 | **Every send is in its right place:** what the caller asked for goes out inside the call, and they hear the result; a silent record for the business (a lead, a CRM entry) goes out after the conversation. **It goes out in the middle of the call: a finding, with a strong recommendation to move it to the end,** because callers correct their number or e-mail later and may take their consent back at the end; the words for the owner are in the rule file. The owner heard this and decided otherwise (a row in Requirements): no finding. No silent record depends on the model in the middle of the call; where the core has no other way yet, the user knows it, and the share that arrived was counted | a booking without an answer; nobody hears that a lead was lost | read: a list of all sends with their kind, then the last ten calls | `../../nfb-contract-forge/references/two-kinds-of-sends.md` |
| H37 | **No information goes out twice** without the business's own "yes" in the Requirements | two records, two people call back | read: the receivers of each send, and the Requirements | the same |
| H38 | The gate of each silent record asks: does it apply, was it sent already, was it refused? "Do not call me" and "do not pass on my data" are two fields | data goes out although the caller said no | read the contract, then one call with a refusal | the same |
| H26 | A second person or a second request in one call gets its own record | the second replaces the first | read | `../../nfb-contract-forge/references/repeating-actions.md` |
| H27 | Only the last scenario says goodbye; the agent hangs up; a caller who declines or changes the topic gets out | two goodbyes, a loop | read | checks U, AF; pitfall G6 |

## C. Time

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H11 | **The session closes soon after the call: 10 seconds after a goodbye, 60 after a call that broke off.** These values are for real life, in production, and not only for tests. Empty settings mean these values. Older agents waited 300 seconds | whoever calls again lands in the old conversation; reports come late | tool: the settings, and the time from "The call ended" to "Session ended" in the calls | below |
| H12 | No value of a test run is left: an unfinished chat closes after 580 seconds, not 60 | a chat visitor who thinks for a minute starts anew | tool | `../../nfb-test/references/run.md` §8.2 |
| H40 | **People who talk to the agent at the same time do not wait for each other:** `project_attributes_setting_contract_queue_per_caller_enabled` is `True`. Newer support and sales agents get it at their first contract installation; older ones, and agents of other industries (dental, restaurant), do not | with several conversations at once the agent works late with what a person said: it asks again, or an action comes late | tool | below |

**The settings of H11:** `project_attributes_setting_voice_session_close_after_goodbye_s` (10) and `project_attributes_setting_voice_session_close_after_call_s` (60). `0` is right for a line on which every call is a new conversation. An agent without them: an older template, or the account setup has not run since the update. There `project_attributes_setting_conversation_session_timeout_unfinished_voice` decides (new agents 90, older ones 300). With the two settings present this older one is not used, whatever it says. One exception to 60 seconds is right: a text that still waits to go out keeps the session open until it is sent, 300 seconds at most.

**The setting of H40** works from core 2.1.25 on and needs no new contract installation. On a test agent switch it on by yourself, best before a run with several calls at once. On an agent that real people call it is a recommendation: only with the owner's "yes" for this agent. **First try it on a test agent:** a round with several calls at once, with a booking among them when the agent books. Outside support and sales it has not been tried yet, so there this round is a must. An older core: update it first, by the same rule.

**A tool that runs at the end of the conversation (planned)** needs a longer pause than 10 seconds: at least 15, and more for a slow one (`../../nfb-contract-forge/references/two-kinds-of-sends.md`, last part). It counts from the core version that brings this function; until then 10 and 60 are right.

## D. Voice, language, facts

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H13 | **The languages stand in every place**, primary first: the requirement, the two account settings, the transcription codes and the speech code of **both** voice connectors; multilingual is off. Codes that name another language are worse than none. Empty after an install: look at `followup_enabled` first (H14). After a change of the codes make one call in each language and look for long silences | misheard words and numbers, an accent | tool, `tools/languages_check.py` | checks AN, AT; `../../nfb-design/references/languages.md` |
| H29 | **What the agent reads and says is in its language** (below) | English words in the middle of a call; the agent forgets the tool | tool; the account's own texts: read | check G |
| H30 | **The speaking style** names the languages the agent speaks. Where "I" has a gender (Spanish, French, Italian, Portuguese, Russian, Ukrainian, Polish, Hebrew, Arabic, Hindi and others) it also says: "You are a woman; speak of yourself in the feminine", or the same for a man, and the gender setting is not empty | a woman's voice says "estoy seguro" | tool, then listen | `../../nfb-build/references/voice-and-languages.md` |
| H31 | **Name, gender and voice fit together:** most owners expect a female voice for Maria and a male one for Gregory. A mismatch is shown with a proposal (another voice, or another name); the owner decides, some want it so | "who am I talking to?" | tool shows the three, you ask, with your recommendation | `../../nfb-build/references/settings.md` |
| H14 | The voice standard, the same on phone and web; the calls hold the words of the caller. `followup_enabled` only with `followup_phrase` and `followup_final_phrase`: without them the platform refuses every write to this connector as a whole, and the languages of H13 stay empty | the phone behaves differently from the web test | tool | `../../nfb-build/references/voice-and-languages.md` §6.7 |
| H47 | **A quiet sound behind the voice that fits the place,** on the phone and on the web: a restaurant, a reception, or an office with phones. None is a RED, and so is one of another industry; the only exception is the owner's own wish, in Requirements | a pause sounds like a lost call, and people hang up; a restaurant that sounds like a call center | tool (`--industry` when the settings do not name it, `--no-sound <requirement>`) | `python3 tools/sound.py`, `../../nfb-build/references/voice-and-languages.md` |
| H15 | The greeting on the phone is the one in the settings; name, hours, country say the same everywhere | an old greeting, wrong hours | tool; hours: read | checks AM, B |
| H39 | **The web chat looks like the business:** its brand colour, readable under white letters, and the business's own website, agent name and greeting. Often empty, or left from another agent on a copied account | a blue chat on a red website, or a stranger's name in it | tool; the shade: look at the page | `../../nfb-build/references/settings.md` §6.5 |
| H43 | **A chat does what it promises:** an agent with a chat for customers has `project_attributes_setting_promised_action_check_enabled` = `True`; `project_attributes_setting_chat_native_tools_enabled` = `True` never stands without it. Older accounts often have neither | the chat says "I'm passing your message on", and nothing is sent | tool, then one text case with a message to the team | `../../nfb-contract-forge/references/voice-and-chat.md` part 2, and below |
| H16 | The texts are small enough, and the layer adds to the template instead of replacing its steps | rules are followed now and then | tool | `../../nfb-debug/SKILL.md`, step 6b |
| H24 | The questions and answers hold facts only, no orders ("collect the name") | it asks out of turn | read | pitfall X7 |
| H17 | Transfers are switched on when there is a directory, and lead to the right number at every hour. A transfer is required and no number is set: a question to the user, not a finding | "I cannot transfer you" | tool; hours: read | check M, `../../nfb-build/references/routing-directory.md` |
| H18 | Test mode is what it should be now; every e-mail and number belongs to the right receiver | texts that never arrive, or a stranger who gets them | tool lists, you decide | checks N, AV |

**The setting of H43,** `project_attributes_setting_promised_action_check_enabled`, works from core 2.1.26 on and needs no new contract installation; an older core ignores it. **Read the commit phrases of the installed contract before you switch it on or recommend it:** from then on an action starts in a chat as soon as the agent writes its phrase and its gate is open. A phrase that does not name its action ("One moment.") would start it at any pause. An older agent may have one: first give the action a phrase of its own (`../../nfb-contract-forge/references/step-text.md`) and install, then switch the setting on. Who may switch it on, and where it is tried first: as for H40. The trial here is the text case with the message to the team, and one chat in which the agent asks for a moment: nothing starts that was not announced.

**H29 in detail.** Three kinds of text, three rules:

| Text | Languages | How to see it |
|---|---|---|
| the template's instructions, the waiting phrases, reminders and messages that go to the agent during a call | the **primary** language: `project_attributes_setting_cv2_translate_directives` = `True`, and the translation report says `complete`, with nothing failed or left. In a second language the agent puts them into the caller's words itself | tool |
| the phrases before a tool ("Saturday at seven, let me look") | **every** language of the agent, second ones too: an install fills in what is missing | tool: a tool without a phrase in one of them. The fix is `reinstall_agent` |
| the account's own texts: greeting, disclaimer, speaking style, steps and blocks of its layer, ready sentences | the primary language | read: any English left in an agent that does not speak English first? |

The callers are transcribed by the voice model itself (H14), so the codes of H13 are the only place where it learns what to listen for.

## E. Proof

A conversation from before the last install shows the agent of that day: it is no proof for a finding of today.

| # | Must be true | How | Rule |
|---|---|---|---|
| H19 | In the last ten conversations: no line twice, no "are you still there?" twice, no request left open | tool, then read the worst two in full | `../../nfb-debug/references/debugging-algorithm.md` |
| H25 | **The agent has a Flight Book, and it is up to date**: the link in `project_attributes_agent_flight_book_url` opens **this agent's** book (`--book`), and `book_check.py --report` has nothing to fix. Without `--report` the check cannot see an old Contract Design. The number in `Harness version` proves nothing. Often missing in an older book: the column "Before you call", the line `CLICK HERE TO CALL` in every case, the English in brackets, Contract Design after the last install, the newest run in the Executive Summary | tool (the link), `book_check.py` | `../../nfb-sheet/references/bring-up-to-date.md` |
| H32 | The last 50 to 100 conversations are read: the reasons with their shares, the grades | `call_reasons.py` | `conversations.md` |
| H33 | The sample dialogs are well made and cover the frequent reasons | read | `dialogs-and-contract.md` |
| H34 | The installed contract does what the dialogs say; every difference is named, none is repaired without the owner | `contract_forge.py check`, then read | `dialogs-and-contract.md` |
| H45 | **You know which sample the agent was made from, and its version.** A newer version is an offer, never an automatic change: recommend it when it repairs what the calls showed. An agent from before the library has no sample; for a migration one is the base | tool (the installed contract names its sample), `samples.py update` | `../../nfb-harness/references/samples.md` |
| H48 | **Everybody sees who is who:** the name of the account ends with `[PROD]`, `[RC]` or `[STAGE]` (outside the line `[DEMO]`, `[RETIRED]`), the column `Role` of the Agents tab says the same word, and so does every list of agents the team keeps. Look at **all** accounts of the family, not only at this one. "Test", "bench", "preprod", "staging" or no word: **recommend strongly to rename**, one list with the old and the new names, one "yes" | somebody changes or calls the wrong agent, and it is the one with real callers | tool (`--name`, `--role`), then `tools/roles.py` for the other accounts | `../../nfb-harness/references/roles.md` |
| H35 | **Every connection works:** for each action (booking, message, transfer, text, report, search) you know where it ends, that it is the real system or knowingly a mock, when it last succeeded, and what the agent says when it fails. The search finds an article for the five most frequent questions | read: the connectors' state, the log of the last ten actions, the knowledge base | `../../nfb-launch/SKILL.md`; `../../nfb-data/SKILL.md` |
| H28 | After a fix, on the test copy: the touched cases side by side and one phone call | `../../nfb-test/references/run.md`, "All text cases side by side" | |

**In this order when time is short:** H0, H4, H44, H46, H47, H22, H36, H13, H29, H20, H11, H8, H35, H19. These are what callers notice first.

The letters are the checks of `nfb-build` (`../../nfb-build/references/checks-a-r.md`, `checks-s-ak.md`, `checks-from-runs.md`), the pitfalls stand in `../../nfb-contract-forge/references/pitfalls.md`.

**To add a point:** a class of mistakes that was found on one agent and can be on others, in neutral words, with what the caller notices and how to see it. Can a script see it, it goes into the tool with a test.

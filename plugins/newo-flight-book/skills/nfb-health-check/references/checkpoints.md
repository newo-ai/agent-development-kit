# The checkpoints

**How** says who looks: _tool_ = `tools/health_check.py`; _read_ = you, in the texts or the calls. The rule itself stands in the file of the last column; read it only for a hit.

## A. Is the agent complete?

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H1 | The contract is installed, without conflicts, warnings or keys that nobody reads | a rule that was "added" does not work | tool | check AP |
| H2 | You know the version of the template, and which improvements are switched off and why | it lacks what newer agents have | tool, then read | `../../nfb-change/references/old-agent-update.md` |
| H3 | The timer connector `notification_timer` is there, events arrive ("Subscriptions not found" is not in the log) | late answers, no check when the line goes quiet | tool, log | check Z |

## B. The conversation

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H4 | **Before every tool the agent says what it heard**, and never the same words each time. In the last calls nobody waits more than about 6 seconds without a word | silence, "hello?", hanging up | tool | `../../nfb-contract-forge/references/step-text.md` |
| H5 | No text orders silence, and no call has "..." or markup as a line | the agent says "silence" aloud, or stops | tool | check H |
| H6 | No `[[bracket]]` is left in what the model reads | the bracket, or no value | tool | check AR |
| H7 | What the caller must hear stands in the step, word for word; every question is written out | it is left out | tool, read | `../../nfb-contract-forge/references/step-text.md`; check V |
| H8 | Every action with an effect (booking, message, transfer, cancellation) has a gate, and the gate holds every must-ask item | it acts too early, or without the name | tool, read | pitfalls G1 to G5 |
| H9 | A finished action does not run twice with the same data | two messages, two bookings | tool | pitfalls T11, T15 |
| H10 | The dialogs speak of days: the calendar is on, and a weekday is enough | "which date is that?" | tool | check AS |
| H20 | **A phone number** counts only after it was read back and confirmed; that question stands alone; the number the caller rings from is not asked for again | wrong call-back number | read | pitfalls F13, G9, G12 |
| H21 | Every answer of a tool has a way on: found, nothing found, refused, no answer | "I'm sorry, I can't", and the end | read | pitfalls T4, T14, T15; check AB |
| H22 | **The agent promises only what happens.** "I'm passing it on" is said together with the action; "sent" only after the result; nothing is said about what the team will do | a message that nobody got | read the calls: each promise has its tool | pitfalls T5, T7, T12 |
| H23 | A link by text: the agent knows that the first text to a new number comes later, and waits with the goodbye | the caller waits for a text, or hangs up before it | read | `../../nfb-contract-forge/references/known-steps.md`, "After the link" |
| H26 | A second person or a second request in one call gets its own record | the second replaces the first | read | `../../nfb-contract-forge/references/repeating-actions.md` |
| H27 | Only the last scenario says goodbye; the agent hangs up; a caller who declines or changes the topic gets out | two goodbyes, a loop | read | checks U, AF; pitfall G6 |

## C. Time

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H11 | **The session closes soon after the call: 10 seconds after a goodbye, 60 after a call that broke off.** Empty settings mean these values. Older agents waited 300 seconds | whoever calls again lands in the old conversation; reports come late | tool: the settings, and the time from "The call ended" to "Session ended" in the calls | below |
| H12 | No value of a test run is left: an unfinished chat closes after 580 seconds, not 60 | a chat visitor who thinks for a minute starts anew | tool | `../../nfb-test/references/run.md` §8.2 |

**The settings of H11:** `project_attributes_setting_voice_session_close_after_goodbye_s` (10) and `project_attributes_setting_voice_session_close_after_call_s` (60). `0` is right for a line on which every call is a new conversation. An agent without them: an older template, or the account setup has not run since the update. There `project_attributes_setting_conversation_session_timeout_unfinished_voice` decides (new agents 90, older ones 300). With the two settings present this older one is not used, whatever it says.

## D. Voice, language, facts

| # | Must be true | What callers notice otherwise | How | Rule |
|---|---|---|---|---|
| H13 | The languages are the agreed ones, on both voice connectors; multilingual is off; the instructions are translated when the agent does not speak English | misheard words and numbers, an accent | tool, `tools/languages_check.py` | checks AN, AT, G |
| H14 | The voice standard, the same on phone and web; the calls hold the words of the caller | the phone behaves differently from the web test | tool | `../../nfb-build/references/voice-and-languages.md` §6.7 |
| H15 | The greeting on the phone is the one in the settings; name, hours, country say the same everywhere | an old greeting, wrong hours | tool; hours: read | checks AM, B |
| H16 | The texts are small enough, and the layer adds to the template instead of replacing its steps | rules are followed now and then | tool | `../../nfb-debug/SKILL.md`, step 6b |
| H24 | The questions and answers hold facts only, no orders ("collect the name") | it asks out of turn | read | pitfall X7 |
| H17 | Transfers are switched on when there is a directory, and lead to the right number at every hour | "I cannot transfer you" | tool; hours: read | check M, `../../nfb-build/references/routing-directory.md` |
| H18 | Test mode is what it should be now; every e-mail and number belongs to the right receiver | texts that never arrive, or a stranger who gets them | tool lists, you decide | checks N, AV |

## E. Proof

| # | Must be true | How | Rule |
|---|---|---|---|
| H19 | In the last ten conversations: no line twice, no "are you still there?" twice, no request left open | tool, then read the worst two in full | `../../nfb-debug/references/debugging-algorithm.md` |
| H25 | With a Flight Book: the dialogs fit the installed contract, and Contract Design shows the last install | `contract_forge.py check`, `book_check.py --report` | `../../nfb-sheet/references/bring-up-to-date.md` |
| H28 | After a fix, on the test copy: five chats at the same time and one phone call | `../../nfb-test/references/run.md`, "All chats at the same time" | |

**In this order when time is short:** H4, H22, H20, H11, H8, H13, H19. These are what callers notice first.

The letters are the checks of `nfb-build` (`../../nfb-build/references/checks-a-r.md`, `checks-s-ak.md`, `checks-from-runs.md`), the pitfalls stand in `../../nfb-contract-forge/references/pitfalls.md`.

**To add a point:** a class of mistakes that was found on one agent and can be on others, in neutral words, with what the caller notices and how to see it. Can a script see it, it goes into the tool with a test.

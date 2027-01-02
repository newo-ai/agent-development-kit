# The questions of an interview, the pauses and the report

A project of its own for the Newo platform. The sample `interview/fixed-questions` works only together with it: the project holds the questions and hands them out one at a time, measures the silence of the person, ends the call after the closing and keeps the report. The contract holds the words and the rules; it never sees a question ahead.

| The agent asks | What the project does |
|---|---|
| `next_interview_line` | the next line to say: a question word for word, permission for a follow-up, the question to move on, or the closing |
| `check_pause` | waits while the person is silent, then gives one short word, the question to move on, or nothing when they speak again |

Proven by calls: one list for everybody, a list by the caller's number, a list that comes late, a wrong list. **No system of a business is connected yet:** the questions come from a setting, and the report stays in the account. Say so to the user.

## Install it (the steps of `mock-project.md`, "Step 5.1", with these names)

1. `python3 samples.py connect interview-plan --dir <project folder>` writes `contract/project_settings.json` and `connection/interview-plan.zip`. Fill in what stands in `<...>` and the questions ("The plan" below). **Then the same command once more:** the values travel inside the ZIP, and an import brings the project's settings back to what the ZIP holds.
2. `samples.py check` with 0 RED, `build.py layer`. The sample brings a contract of its own: it goes into `project_attributes_setting_cv2_industry_declaration`, and the layer stays empty. Both stand in `contract/install.json`.
3. Look that the connector `message_followup` of the integration `program_timer` is there: the time limit needs it. A new agent has it. No other connector is needed.
4. The empty project `interview_plan`, the import of the ZIP, the publication and the link. **Never into `naf`.**
5. Write the settings, run the contract install, then **the account setup**: without it the phone keeps the old greeting. Write `contract/voice.json` into both voice connectors after it, and read them back: the pauses were tested with exactly these values.
6. Prove it with one voice call: two questions, one long pause, "can we move on?" left without an answer, the closing. The call ends by itself, and the report is there ("The report").

**There is no text run.** The interview lives from the silence on a line, so a sandbox chat shows nothing. `build.py` knows it from the sample and asks for calls only: one or two by the automatic test caller, then the full voice run.

## The plan

`project_attributes_setting_interview_test_plan` holds one list for everybody:

```
{"candidateName": "", "programName": "", "durationMinutes": 30,
 "aiFollowUpsEnabled": true, "maxAiFollowUps": 2, "maxAiFollowUpsPerAnswer": 1, "totalQuestions": 2,
 "questions": [{"questionNumber": 1, "questionText": "...", "questionType": "standard"},
               {"questionNumber": 2, "questionText": "...", "questionType": "program_specific"}]}
```

or one for each tester: `{"default": {"plan": {...}, "delaySeconds": 0}, "byCaller": {"16505550141": {"plan": {...}, "delaySeconds": 6}}}`. `delaySeconds` plays a system that answers late. `"action": "end_interview"` in a plan leads to the technical closing.

- **The questions are read out as they are written.** `questionText` holds the sentence and nothing else, no number and no heading.
- **A follow-up** is possible only for the types in `..._interview_followup_types` (`all`: for every question), and only up to the two limits of the plan. No follow-ups: `aiFollowUpsEnabled` `false`.
- `durationMinutes` is the time limit. When it is over, the person finishes the answer, and the interview closes.
- `totalQuestions` is the number of questions. A wrong number, a question without text or without a number ends every interview with the technical closing.

`python3 interview_plan.py contract/project_settings.json` finds such mistakes; `samples.py check` runs it too.

**A change of the questions later:** change `contract/project_settings.json`, then either `connect` and the import again, or the one value: `GET /api/v1/bff/projects/{project_id}/attributes?include_hidden=true` for its id, `PUT /api/v1/designer/projects/{project_id}/attributes/{attribute_id}`, read it back. Never during a call. Keep the file and the account the same: the next import writes the file.

## The pauses

| Setting `..._interview_pause_seconds_` | Value | The silence |
|---|---|---|
| `done` | 2 | after an answer that sounds finished, before "Can we move on?" |
| `word` | 4 | after an answer that may go on, before one short word ("Uh-huh.") |
| `ask` | 4 | after the short word, before "Can we move on?" |
| `move` | 4 | after "Can we move on?", before the next question comes by itself |

`..._interview_end_seconds` (3): the silence after the closing, before the agent ends the call. These values were found in calls with people. Change one only after a call that shows why, one at a time.

## The report

After the call the persona of the caller has the attribute `iv_report`: `callId`, `endReason` (`completed`, `candidate_stopped`, `time_limit`, `technical`, `disconnected`), every question with `answer` and `remarks`, the steps, the whole transcript. What the person adds after "Can we move on?" belongs to the answer. "Yes", "how many are left?" and the wish to stop stand in `remarks`.

- **Only the last report of a person is kept.** Who calls again begins a new interview.
- The answers are personal data: read the report for the check, name it by its session ID, and copy no answer into the Flight Book or the chat.

## A system of the business

Lists for each person and the delivery of the report need a part written for that system; it is not in this project. `..._interview_plan_source` names the source: any other value than `test` ends the interview with the technical closing. Until the part exists, tell the user what works: the same questions for everybody, and the answers in the account.

## Known limits

- Tested in English, by calls over the web. Not tested: a phone line, a noisy room, another language.
- An answer that is finished is sometimes taken for one that goes on: a short word and about five seconds more. Between "Yes" and the next question pass two to three seconds.
- A person who asks in the middle of a question how many are left may hear that question again.
- No closing of its own for insults or for somebody who never says a word: the usual silence rules of the agent end that call.
- **Another language:** the lines and closings in the settings, the greeting and the phrases of the contract are written in it, and the language of the voice connectors is changed. Then all dialogs are played again.

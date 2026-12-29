# The school file: what to ask, and what is already decided

Read the school's materials first (its admissions page, an interview guide, the partner's specification) and fill in what they answer. Then ask, one question per message, each with your recommendation.

## First of all: does this path fit?

Two questions, before you ask for a single text:
1. **Which programme is it?** Business, nursing, medicine, a school for younger people: it decides the clinical option and the question about age.
2. **How is the interview held today?** One talk with a fixed list of questions fits. **Not supported:** several short stations with a clock (MMI), time to read a scenario first, role-play, two interviewers, a next question that depends on the answer, another language than English. Say so at once: "This template cannot do that yet. I can note it for Newo, or we plan it as an agent of its own." Do not build half of it.

## Ask the school

| Key in `school.json` | Question | Recommendation |
|---|---|---|
| `questions[].text` | The questions, in their order and exact words | one question, at most two parts, up to 35 words; read each one aloud once |
| `greeting` | The first words | up to 40 words: the name of the school, "I'm an AI interviewer", "this interview is recorded", who reviews the answers, "Are you ready to begin?" |
| `time_limit_minutes` | Is there a time limit? | about four minutes for a question and two for a follow-up; `null` for none. `check` names a tight limit |
| `follow_ups` | May the agent ask one question more about an answer? After which questions, how many in all? | `marked`, two in all. The program allows one for a question, never two |
| `contact_promise` | What happens afterwards, and by which way? | empty, until the school confirms it. `"by email"` puts it into the normal closing |
| `interviewer_name`, `team` | Does the interviewer have a name? What do you call the people who read the answers? | no name; "admissions team". The name must stand in the greeting too |
| `clinical` | Do candidates tell about patients? | `true` for nursing, medicine and the like: the greeting then asks to leave out names of patients |
| `closings`, `lines` | Other words for a closing or a fixed line | the standard ones; change only what the school insists on |
| `sources` | Who confirmed it, in which document or call, on which day | without it the requirement stays OPEN. `sources.template` is for the lines of the template, after the school has read them in the dialogs |
| `approved` | An OPEN requirement that has no key of its own: `"R-36": "report by e-mail to the office; <role>, call, <date>"` | the numbers stand in the Requirements tab. A text changed later needs a new approval |

`about: "all"` lets every question have a follow-up. With `marked`, a question is marked with `"follow_up": true`; the plan calls such a question `program_specific`, and every other one `standard`.

**Ask in the same talk, because the answers take longest:** who sends the plan and who receives the report, which fields they accept, when silence ends the interview, and what happens to a candidate whose call dropped. Until then these requirements are OPEN and the agent runs on the test plan.

## Candidate protection: the school decides, before a real candidate

A test agent with a made-up candidate may run without these answers. A real candidate may not: `interview_kit.py ready` stops there. Ask a person who may decide it, write the answer into `protection`, and their role with the day into `sources.protection`. You give no legal advice: the school asks its own lawyers which rules apply to it.

| Key in `protection` | Question | The line the agent says |
|---|---|---|
| `consent` | What do you offer a candidate who does not want the recording or an AI? | `lines.recording` |
| `other_way` | What do you offer a candidate who needs another way because of a disability, or asks for a person? | `lines.other_way` |
| `minors` | May candidates be under age? What do you need for them? | none |
| `recordings` | Who may see recordings and reports, for how long, and how does a candidate have them deleted? | none |
| `urgent` | A candidate says that they or somebody else may be in danger: who learns of it, how and how fast? | `lines.urgent` |

**The three lines have no standard text**, because each one is a promise of the school. Each line that is given gets its own case (SDU-27 to SDU-29). After it the candidate may go on or stop; the agent does not end the call by itself, and **it alerts nobody**: the school sees the words in the report. If that is too slow for the school, this agent is not enough. Read the early-stop closing with SDU-27 in mind: it says that "what was captured" is reviewed, also to somebody who has just refused the recording.

## What the program cannot do

**Rules the program does not have:** a follow-up that is always asked (the model may decide that there is nothing to ask), another number of follow-ups for one question, "never after question 1 but after every other one" when all questions have the same type, another language than English, going on after a dropped call where it stopped. Say so at once; do not write it into the instructions.

## You write, for the tests

For every question the made-up candidate needs an `answer`. The kit uses it in all dialogs, cut in half for a pause or a dropped call, so write whole sentences that fit this programme. A question that may get a follow-up also needs:

| Key | What it is |
|---|---|
| `ask` | an example of a good follow-up to `answer` |
| `more` | what the candidate says to it |
| `vague` | a vague answer |
| `ask_vague` | an example of a good follow-up to that |

The answers are invented and belong to no real person. Write them as people talk: 15 to 30 words. The words of a follow-up are an example; the agent finds its own.

## The standard of the template: do not ask one by one

Each of these is a line or a rule of the template. The owner reads them in the dialogs and may object there; until then they are OPEN.

- "Got it." after an answer and nothing else; "I don't know" and a skip are accepted at once.
- "Take your time." at a pause; "Yes, I'm here. Take your time." to "Are you still there?".
- No explanation of a question, no score, no facts about admissions, no message, no transfer.
- "Can you hear me?" is not a yes; a yes with a remark about an earlier call is one.
- Criticism never ends the interview; the first insult gets one warning, the next one the closing for abuse.
- The question that is over stays closed.
- A late addition belongs to the previous answer, and the new question is said again.
- The candidate finishes the answer when the time is up.

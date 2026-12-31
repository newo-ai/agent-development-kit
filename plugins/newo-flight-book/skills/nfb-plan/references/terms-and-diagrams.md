# One set of terms, and the diagrams for a business user

A business user decides from a picture, not from a definition. Show the pictures below **before** the user chooses a stage or a level, with examples from their own business.

## 1. The terms

Use the word in the first column everywhere: in the chat, the sheet, the diagrams and the reports. Name a synonym once, in brackets, when the word first appears; after that only the term. In another language translate the term once and keep that translation.

| Term | What it is | Synonyms, once in brackets |
|---|---|---|
| **AI IVR** | answers the call, understands open speech, finds out why the person calls and routes the call | IVA, intelligent virtual agent |
| **AI Support Agent** | resolves the inquiry itself, in the same call | |
| **Human team** | the people of the business who take calls: front desk, operators, departments | |
| **Inquiry** | what a person calls about | request, call reason |
| **General inquiry** | the answer is the same for every caller | knowledge-base, unauthenticated |
| **Caller-specific inquiry** | the agent must open or write the data of this caller | authenticated |
| **Complex inquiry** | only a person can resolve it: a dispute, an exception, a long history | |
| **Resolution rate** | the share of all inquiries that the AI resolves without a person | containment rate |
| **Transfer** | the call goes to the human team | handoff, escalation |

- **General or caller-specific?** Two different callers get the same answer: general. The agent opens or writes something about this one person: caller-specific. A new booking is therefore caller-specific, although nobody has to prove who they are. In the pictures of a business that lives from bookings it has a box of its own, because it is the first thing the AI takes over.
- **The case IDs stay as they are.** `SDA-` means that the caller is identified first, `SDU-` that no identification is needed. A new booking is a caller-specific inquiry with an `SDU-` dialog.
- **Resolution or containment?** Contact centers know both words. Containment counts every call that ended without a person, also the caller who gave up and hung up. Resolution counts only the inquiries that were really resolved, and that is what the business wants to know. So the number is the **resolution rate**, with "also called containment rate" once. When the user's own reports use containment, say the difference in one sentence before you compare numbers.

## 2. The diagrams before the choice: AS-IS and the TO-BEs

**Your task: the user sees their own business in the picture and says "yes, that is us".** You bring the content: who calls, who picks up today, what people ask on a Friday evening, what it costs when nobody answers. The script brings the drawing, the same way every time. A picture with the words of another industry, or with bare terms, has failed even when it is correct.

**When:** once, right before the user chooses the stage (§2.3.1). The user skipped that choice: before the levels (§3.3). Later show only the one that was chosen, when the plan is agreed (step 2.2).

### Which picture

| Business | `picture` | Who calls, who answers | TO-BEs |
|---|---|---|---|
| a call center, a bank, a school, a clinic group with about 20 locations or more, anyone with an IVR or several departments | `support` | Caller, AI IVR | **three**: AI IVR; + general; + caller-specific |
| restaurant, bar | `restaurant` | Guest, AI Host | **two**: questions and new bookings; also changes and cancellations |
| medical or dental practice with fewer locations | `medical` | Patient, AI Patient Coordinator | **two**: questions and new patients; also existing patients |
| plumber, electrician, appliance repair, cleaning | `home_services` | Customer, AI Service Coordinator | **two**: questions and new jobs; also existing jobs |
| beauty, fitness, lawyer, any business that sells visits or meetings | `appointments` | Client, AI Receptionist | **two**: questions and new bookings; also changes and cancellations |

- **Why two:** such a business has nothing to route, so "AI IVR only" is no choice for it. Its first step is what brings new customers; the people who already have a booking go to the team until the second step.
- **For you, not for the user:** TO-BE 1 and TO-BE 2 of a picture with two steps are levels 2 and 3 of the harness (`phases-and-levels.md`), and TO-BE 1 already holds the new bookings of level 3.
- **Nothing fits, or you know this business better:** `python3 tools/call_diagrams.py picture <the nearest one>` prints a ready picture. Change the names, the boxes, the shares and the benefits, and put the object into `picture`. A hotel has a "Guest", a "Front desk" and a box "Room service"; a veterinary clinic has a "Pet owner". Two to six boxes, one to three TO-BEs.

### How

**One under the other. Never a switch, tabs or an animation:** people do not find them. Never draw them by hand.

1. Write `projects/<business name>/diagrams.json`: `picture`, then two or three examples for each box in **the words of this business**, as a caller would say them. Take them from the call reasons just agreed, then from the website, then from the table below.
2. `today` is what answers now: "Your IVR" / "Press 1, press 2"; "Your front desk" / "Answers, or voicemail"; "Your mobile" / "You answer when you can".
3. **The benefits** stand under the title of each TO-BE. The ready text is a start: when you know something real about this business, write your own (`benefits`, up to 330 characters). Say what changes for its callers and its money: calls lost at the peak, requests at night, a freed table sold again. No number that you did not get from the user or from the ready text; an estimate is called an estimate. Never promise ratings or revenue, and never say that callers will not notice that it is an AI.
4. `python3 tools/call_diagrams.py levels projects/<business name>/diagrams.json projects/<business name>/diagrams`. The form of the file is at the top of the script. The user does not speak English: put the translation of the fixed texts into `labels` and write `benefits` in their language.
5. Show them. Your client can draw an SVG in the chat: AS-IS, then the TO-BEs in order. It cannot: open `levels.html` for the user, or give a link to it. Neither works, or Python is missing: the table that `call_diagrams.py text` prints, or the same table by hand.
6. Two or three sentences with them, about this business and not about the terms: "Today a guest who calls at 7 pm on Friday hears a busy line. In TO-BE 1 the AI Host takes that table. Gray stays with your team, blue is AI." Then the question with buttons.

**The percentages** are Newo's estimates for a start, not a measurement and not a promise: say "estimate". The blue part of the bar is the careful number, the hatched part goes up to the upper one. In brackets behind a box: its share of all calls. **The business's own numbers replace them** (`parts`, `shares`): the AI can never resolve more than the share of the boxes it takes; the script lowers a ready estimate to them and refuses your own number above them. General inquiries are 25% of the calls: TO-BE 2 of a call center cannot say 40%. An AI IVR alone routes and resolves nothing: 0%. After the launch the measured resolution rate replaces the estimate.

Published studies differ a lot, because each counts other businesses: table bookings are 38% of the calls in [one study of restaurant calls](https://www.maple.inc/blog/the-state-of-restaurant-phone-communication-insights-from-1-million-calls) and 57% in [another](https://slang.ai/state-of-the-restaurant-phone). So ask the user about their own calls whenever they can tell.

**Examples by industry**, to start from; then use the words of this business:

| Industry | General | Caller-specific | Complex |
|---|---|---|---|
| Bank | rates and fees, branches and hours, how to use the app | activate or block my card, a charge I do not recognize, my balance and transactions | a fraud case, a disputed loan |
| Dental or medical practice, a large one | hours, which insurance you take, how to prepare for a visit | book or move my appointment, my test results, my balance and payments | a complaint about treatment, a disputed bill |
| Restaurant | hours, menu and allergens, parking | book or change my table, my order, a table for a group | a large event, a complaint |
| Home services | areas you serve, prices, which jobs you take | book a visit, when does the technician come, my invoice | damage after a job, a special quote |
| Online shop | delivery times, returns policy, product questions | where is my order, change my address, my refund | a lost parcel in dispute, a bulk order |
| School or university | programs, tuition, deadlines | the status of my application, my documents, my schedule | an appeal, an exception to a rule |
| Insurance | what a plan covers, how to file a claim | the status of my claim, my policy, my payment | a denied claim, a large loss |

A complex inquiry is one where a person must judge. Do not list there what the agent simply cannot do yet.

## 3. Where the AI stands: AI first, AI second, AI behind the IVR

A question of its own (§2.4), never mixed with the levels: any level can stand in any of the three places. `python3 tools/call_diagrams.py position <the same file> <the same folder>` draws three pictures. Show them right before that question, in the same way as above.

## 4. While you build: the map of the scenarios

The user waits for the agent and wants to see it grow. After the contract is installed, and again when the state of a scenario changes noticeably, show one picture of what the agent can do: `python3 tools/call_diagrams.py map <the same file> <the same folder>`. `map` in the file: one line for each scenario, in the user's words ("Book a table", never a scenario's internal name), `ready` / `in work` / `next`, and a short note ("3 of 3 tests", "goes to your team"). `ready` means that its tests passed on the build that is installed now. At most one picture with a progress message, never one for each small step.

## 5. After the first full run: before and after

Once, with the result of the first full run on one build: `python3 tools/call_diagrams.py result <the same file> <the same folder>`. `run` in the file holds the name of the run, the TO-BE that was built (`level`) and, for each box, passed and all cases, counted from the Test Cases tab. A case that ends with a person is a correct hand-over, not an inquiry the AI resolved. The script counts by box: count such a case in a box that stays with the team (`complex`), never in one the AI takes. Say what the picture says: a test run, not live calls. After a month of live calls the same picture gets the measured numbers, with `"live": true` and a `name` that says so.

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

- **General or caller-specific?** Two different callers get the same answer: general. The agent opens or writes something about this one person: caller-specific. A new booking is therefore caller-specific, although nobody has to prove who they are.
- **The case IDs stay as they are.** `SDA-` means that the caller is identified first, `SDU-` that no identification is needed. A new booking is a caller-specific inquiry with an `SDU-` dialog.
- **Resolution or containment?** Contact centers know both words. Containment counts every call that ended without a person, also the caller who gave up and hung up. Resolution counts only the inquiries that were really resolved, and that is what the business wants to know. So the number is the **resolution rate**, with "also called containment rate" once. When the user's own reports use containment, say the difference in one sentence before you compare numbers.

## 2. The four diagrams: AS-IS, TO-BE 1, TO-BE 2, TO-BE 3

**When:** once, right before the user chooses the stage (§2.3.1). The user skipped that choice: before the levels (§3.3). Later show only the one that was chosen, when the plan is agreed (step 2.2).

**Four pictures, one under the other. Never a switch, tabs or an animation:** people do not find them. Never draw them yourself: the script draws them the same way every time.

1. Write `projects/<business name>/diagrams.json` with **the words of this business**, two or three examples for each kind of inquiry. Take them from the call reasons just agreed, then from the website, then from the table below. An example of another industry loses the user's attention.
2. `today` is what answers now: "Your IVR" / "Press 1, press 2"; "Your front desk" / "Answers and routes"; "Your mobile" / "You answer when you can".
3. `python3 tools/call_diagrams.py levels projects/<business name>/diagrams.json projects/<business name>/diagrams`. The form of the file is at the top of the script. The user does not speak English: put the translation of the fixed texts into `labels`.
4. Show them. Your client can draw an SVG in the chat: AS-IS, TO-BE 1, TO-BE 2, TO-BE 3 in this order. It cannot: open `levels.html` for the user, or give a link to it. Neither works, or Python is missing: the table that `call_diagrams.py text` prints, or the same table by hand.
5. One sentence with them: "Gray is what you have today, blue is AI. The way of a call stays the same, only the share that the AI resolves grows." Then the question with buttons.

**The percentages** stand in every picture: 0% in AS-IS and in TO-BE 1 (an AI IVR routes, it resolves nothing), about 20-40% in TO-BE 2, about 40-70% in TO-BE 3. They are Newo's estimates for a start, not a measurement and not a promise: say "estimate". **The business's own numbers replace them** (`shares`): the AI can never resolve more than the share of that kind of inquiry. General inquiries are 25% of the calls: TO-BE 2 cannot say 40%. After the launch the measured resolution rate replaces the estimate.

**Examples by industry**, to start from; then use the words of this business:

| Industry | General | Caller-specific | Complex |
|---|---|---|---|
| Bank | rates and fees, branches and hours, how to use the app | activate or block my card, a charge I do not recognize, my balance and transactions | a fraud case, a disputed loan |
| Dental or medical practice | hours, which insurance you take, how to prepare for a visit | book or move my appointment, my test results, my balance and payments | a complaint about treatment, a disputed bill |
| Restaurant | hours, menu and allergens, parking | book or change my table, my order, a table for a group | a large event, a complaint |
| Home services | areas you serve, prices, which jobs you take | book a visit, when does the technician come, my invoice | damage after a job, a special quote |
| Online shop | delivery times, returns policy, product questions | where is my order, change my address, my refund | a lost parcel in dispute, a bulk order |
| School or university | programs, tuition, deadlines | the status of my application, my documents, my schedule | an appeal, an exception to a rule |
| Insurance | what a plan covers, how to file a claim | the status of my claim, my policy, my payment | a denied claim, a large loss |

A complex inquiry is one where a person must judge. Do not list there what the agent simply cannot do yet.

## 3. Where the AI stands: AI first, AI second, AI behind the IVR

A question of its own (§2.4), never mixed with the levels: any level can stand in any of the three places. `python3 tools/call_diagrams.py position <the same file> <the same folder>` draws three pictures. Show them right before that question, in the same way as above.

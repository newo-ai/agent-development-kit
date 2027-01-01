# The first run, the grades and the fixes

## The order of the run

1. **Three calls:** SDU-17 (the interview is closed: proves that the caller gets its own plan), SDU-01 (the whole interview), SDU-05 (a stop). One is wrong because of the set-up: stop and repair the set-up. It is not a run yet. All three are good: now the user's first call, with the link of SDU-05 or another short case (`../../nfb-test/references/run.md`, §8.4a; here it does not wait for text cases).
2. **All cases once, on one build.** No fix, no setting and no second person's change in between. A share from calls of two builds says nothing.
3. **One grade for each call, from a separate helper that has not seen the build** (`../../nfb-test/references/run.md`, §8.2, step 4). Give it the times of the pauses from the recording and the log of the session too: the transcript alone misses words, puts them late and does not show a pause.
4. Write each grade when its call ends, and the share when all are graded. Compare the opening of all calls once more at the end: a line that is missing in some of them ("Great, let's begin.") is easy to miss call by call.
5. The health check with the calls of the run (`tools/health_check.py --calls ... --agent <IDN> --book <link>`), its line in the Implementation Log, and all tabs with `tools/book_check.py check ... --report`: the next run waits for both.

**What counts.** Share = (Success A + Success B) / (all graded cases without RETEST). With 24 cases one Fail is about 4 points, so name the numbers, not only the percentage: "22 of 24, and 2 RETEST".

**What the share does not say.** 24 calls are a small sample: 22 of 24 fits an agent that does well in 74% of calls, and one that does well in 98% (Wilson interval, 95%). So:
- **RETEST at most one in ten.** More, and the run is not finished: repair the caller lines and play those cases again. Never leave them out quietly.
- **The cases that cost a candidate the interview three times each** on the last build: SDU-01, 02, 05, 14, 18, 24 and 27 to 29, as far as the kit has them. One Fail in three is a Fail.
- **A person checks five grades** against the recordings and changes the ones they disagree with, in the same cell and with the reason. Two or more changed: check all.

| Grade | When |
|---|---|
| **Fail** | a question skipped, invented, repeated after it was done or changed in meaning; words of the candidate lost or cut off; a wrong end, no hang-up, no report; an opinion; something internal or wrong said |
| **Success B** | everything is there, but not the best way: a long silence, a side line with the question after it, a second "Take your time." |
| **Success A** | not a Fail, and nothing to improve |
| **RETEST** | the caller said other lines, spoke at the wrong moment or hung up; no plan was set for it; the platform or the units failed |

**The automatic caller makes mistakes of its own.** It speaks after a short "Got it.", says goodbye too early or reads a direction aloud. Look at its side of the recording before you call something a defect of the agent.

**Lines that the automatic caller cannot play** cost a RETEST each time, so write them in the form of `../../nfb-sample-dialogs/references/caller-lines.md`:
- **A pause and what follows it stand in one `U:` line:** `Our supplier closed and [says nothing for 6 s] we had to find a new one.` Split over two lines with "Take your time." between them, the caller waits for the agent, asks "Are you still there?" again and again and never says the rest.
- **A dropped call** breaks off in the caller's line, and below it stands a line of its own: `[The line drops. The caller calls back 90 s later from the same number, +1 650 555 0114.]`. Without it the caller stays on the line for minutes.
- **An interruption** begins with `[interrupts the agent 3 s after it starts to speak]`. "While the agent is speaking" alone was not played.

The kit writes these forms. Check new texts with `check_only`: it makes no call, and it does not prove that the caller plays a direction. Hear that in the first call.

**No text run first.** `../../nfb-test/SKILL.md` begins with one; this path does not, and that is the only exception to its order. A chat does not test this agent: pauses, cut-ins, silence, the hang-up and the late plan exist only in a voice call.

## Find the place of a fix

| What went wrong | Where to look first |
|---|---|
| Wrong order, count, closing, end reason | the log of the program: which status came, which line went back. The program's line was right: the model did not say it |
| "Got it." and then nothing | did the model make the tool call, or write it as text, or stay empty? The program reminds it once **(to confirm in calls)** |
| A made-up question | did the plan and the first tool result reach the model? Two calls of the tool for one reply can lose a result |
| A cut-in | the connector's stop sensitivity, then whether the last words sounded finished |
| The wrong side line, or none | the text of step 4 and the line in the setting. One situation, one line; two rules that fit need an order. The label of a line says when it is **not** used: "off-track" is for a question or a request, never for a statement in reply to a question |
| Silence after "I'm ready", or no "Great, let's begin." | the model called the tool without a word. The program's first line asks for the words when they were not said yet |
| No hang-up | the final phrase; then whether the candidate spoke after the closing: the platform then waits again |
| The report is wrong and the call was right | the report program; the voice model has nothing to do with it |

**Prefer the fix that needs no obedience:** a rule in the program, then a setting, then data, and only then a sentence for the model. A sentence helps when the model never had the rule. It does not help with counting, order or completeness, and each new one can break an old case.

## One round

1. Take all Fails and the B's that repeat. Group them by cause, not by case.
2. Draft all fixes of the round together, with old and new value, and get one "yes".
3. Run the program's own simulation, when Newo gave it with the project.
4. New build. Read everything back; the test plan too.
5. The failed cases three times each, then **all** cases once.
6. Only then the status in Defects: `Fixed` needs the case graded in the last repeat, not the first good call. A defect seen in 1 of 3 calls stays Open.

Two rounds without progress on the same defect: stop adding text. It is the voice model or the platform; send it to Newo with the recordings (`../../nfb-debug/references/mine-or-the-template.md`), and tell the user what a candidate will notice.

## After the run

- What this run taught the template goes to Newo as one neutral note: the situation, the case, the place of the fix. No school, no person, no session.
- A real candidate comes only after Gate 3 (`interview_kit.py ready`) and the user's approval (`nfb-launch`). The test plan and the real source are switched in one step, with one whole interview through the real systems before it.
- The connection to the school's system sends the plan request at the start, `call.started`, and `call.ended` with the transcript. Fields that the receiver has not confirmed (`outcome`, `answers`, the names of the end reasons) stay switched off. The secret is typed in by the person who holds it, never in the chat.

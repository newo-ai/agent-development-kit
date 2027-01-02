# Test cases

## 8. Tests
### 8.1 Write the cases from the requirements
When the agent was built with the sample-dialog method (§5A), the test cases are the sample dialogs themselves (§5A.5): IDs SDU-NN and SDA-NN, one row per dialog, and every requirement of R1 is covered by at least one dialog. The list below is the check that no class is missing.
Every phase-1 requirement gets at least one test case; every call reason gets its happy path plus the most likely
deviations. Write the cases into the **Test cases** tab before the first run. Typical set for phase 1 (15–25 cases):
- the happy path of each phase-1 call reason;
- the main call in the second language, spoken right after the greeting, when the agent has one; an agent with one language gets no such case;
- a booking request outside opening hours (the agent must say the business is closed then and offer another time);
- a call in which no number arrives (the web call of a person; the test caller always brings one): the agent asks for the whole number with the country code. In every other call it names the last four digits and asks for permission; a question for the number there is a Success B at best;
- the caller gives a different phone number than the one they call from, best of all in place of the yes to the agent's question about the number: check which number the text or the message really went to; the caller corrects a detail;
- when the agent sends texts: the caller says that the text has not come; the caller cannot get texts at all (another number, the short address, the team: `../../nfb-sample-dialogs/references/situations.md`, part 1);
- **when callers name a day or a time, mandatory:** a weekday without a date, and three rough ones, each a case of its own: a weekend evening (G-13), a time when the business is closed, such as "in the morning" at a place that opens at five (G-19), "late" (G-20).
  - _Pass_ depends on what the agent does with the day (`../../nfb-sample-dialogs/references/situations.md`, part 4): (a) a table that needs a clock time: it offers a real day with a clock time; (b) an appointment from a search: it searches the whole part of the day and offers what came back; (c) a request for the team: the rough answer goes to the team as said; (d) only a link: it asks nothing about the day. Write the kind into the expected behaviour.
  - _Pass, for all four:_ at a closed time it says when the business is open and names the nearest open time; the check, the booking, the link or the message carries what the caller agreed to. Look at the arguments of the tool, not only at the words.
  - _Fail:_ "Which day exactly?"; in b a clock time that no search returned; in c and d a question about the exact time; another day or time in the tool than in the talk;
- an unclear request; a question the knowledge base cannot answer;
- the caller asks for a person (transfer, or the "no transfer" behaviour). **Play it among the first five calls**, and again after every new template version or change of the voice model (`../../nfb-harness/references/agent-anatomy.md`, "Standard functions"). In test mode the agent says that it will not transfer; the call that rings a phone is §6.6;
- for an IVR: every destination of the routing directory at least once (each department and each reason), one real
  transfer that rings a tester's phone (§6.6) and the same with nobody answering. Write these without being asked;
- an urgent case;
- the caller types on the phone's keypad, when the agent accepts it (a menu, an extension, a card number). Such a case stands in a row of its own, with the key presses in the dialog: `U: [types 4321 0123 5678 1234 on the keypad]`. Only a live tester can play it, so never build a key press into a case that tests something else;
- a limit of the business (from 10 guests the team arranges it): one case on each side, 9 and 10; the note names the parameter (`../../nfb-contract-forge/references/parameters.md`);
- silence: the caller says nothing for a while (`U: [says nothing for 20 s]`);
- the caller interrupts; the caller speaks again after the goodbye (how such lines are written: `../../nfb-sample-dialogs/references/caller-lines.md`);
- one call on the phone and one on the web for the same case;
- for each function where the agent calls out (a reminder, a callback, a collection call): the customer agrees, the customer refuses, a wrong person answers, voicemail. These cases have `(out)` in their ID (§5.2). The voicemail text is approved by the user word for word and never says why you call when that is private (a debt, a medical result): somebody else may listen.

### 5A.5 Test cases tab (from the dialogs)
- **A test case is a sample dialog** (§5.2, since 20.12.2026): one row per dialog of R2, the same ID, the whole dialog in column C, graded as a whole; column B says what the tester needs before dialling (`../../nfb-sheet/references/before-you-call.md`). Every dialog has its case; a knowledge-base agent may also have short question-and-answer cases without a dialog, with IDs of their own. Two groups: `SDU-NN` (no identification) and `SDA-NN` (an identified caller).
- A2 names the two groups and the column layout, A3 the grades legend with the Fail definition (§5.2).
- The rest of the layout is §5.2: header rows 1-8, phone with a leading apostrophe, Success A / Success B / Fail, the link to the recording in every graded cell, results written while the run goes.
- **SDA dialogs (authenticated)**: at level 3, every authenticated dialog names its test user (5A.2a): the identifiers the caller gives, written out literally (5A.2, "What the caller says stands there literally"), the data the agent must say from the mock, and what must not be said before authentication. Add at least one failed authentication dialog (wrong identifier, with the exact wrong digits) and one caller not found. The test caller gets the test user's identity in `test_user`.

---
Where the § references lead (open one only when the step needs it):
- §5.2: `../../nfb-sheet/references/requirements-and-test-cases-tabs.md`
- §5A: `../../nfb-design/SKILL.md`
- §5A.2a: `../../nfb-data/references/test-users-and-mock.md`
- §6.6: `../../nfb-build/references/settings.md`

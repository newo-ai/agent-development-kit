# Voice runs: what holds for every one

### 5A.6 The voice run
- Automatic voice runs are played by the test caller of Knowledge Studio (`test-caller.md`), in every project, several calls at once. It cannot run: the text run, then the user's own calls (§8).
- **Check the test data before the run,** by script and as its first line, not by hand (C5). A dialog built on a live listing breaks when the listing leaves the backend. Probe each address or ID that the dialogs use; a case whose data is gone is graded on the agent's behaviour with what the backend did answer, and the dialog gets a listing that exists.
- **Never cut a call that is open.** Let it end, then stop the run.
- A call whose transcript shows the caller answering another question is RETEST, not Fail.

- G4. Outbound agents. Cases in which the agent places the call have `(out)` in their ID. The test caller plays them without dialling (`test-caller.md`, "A call that the agent makes"). For an agent whose main function is outbound (reminders, pre-collection, callbacks) add some calls to a tester's own phone: only they test the dialling, the busy line and voicemail. The inbound cases (the customer calls back) run like all others.

- C1. Text before voice. After step 5, run every dialog once through the sandbox chat connector (§8.2 Run 1). It finds contract defects (scenarios, gates, tools, slots) in minutes. Voice runs start only when the Fail rate of the text run is below 15%, and cover first the cases where voice matters: timing, interruptions, silence, spelled values, transfers. Voice first costs more calls and finds less.

- C5. Probe the test data by script, as the first line of every run, not by hand.

- G9. The sessions close. The timeouts for a run and the way back: `run.md`, §8.2, "Session timeouts". A voice session that ends with a normal goodbye cuts every call timer and closes within a few seconds (10-15 s at most); a call dropped without a goodbye closes after 60-90 s; no timer or technical event after the end of the conversation (persona reset, silence controller, notification timer) may open a new session. After a call the agent may open a session of about 3 s, 'Persona attributes have been reset', for the same number: match a case to the session that the run names, not to the newest one.

- G11. One caller number, many names. The agent remembers the number's previous call ("Is it still Sam?"). The test caller has a new number in every case; a person who plays several cases from one phone waits as column B says. A line caused by the memory of another case is RETEST, not Fail.

- G14. Compare with a baseline. Run the same cases against the previous build too, as a test agent, never the live production agent, and grade a sample of its past calls ("Live calls" in §0.1) before calling the new build better or worse.

---
Where the § references lead (open one only when the step needs it):
- §8: `../SKILL.md`
- §8.2: `run.md`

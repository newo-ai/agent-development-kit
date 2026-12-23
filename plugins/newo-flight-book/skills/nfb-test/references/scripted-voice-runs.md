# Scripted voice runs

> **Pack note** (C11): the pause between calls is 100 s in two places and 90 s in G9. Wait 100 s, with the target's timeout at 60 s.

### 5A.6 The scripted run
- Automatic voice runs go through the user's AI assessor (§8.2b) when the user chose it; otherwise run the cases through the sandbox chat and the user's own calls (§8). The notes below are how the assessor and Newo's own scripted callers behave. Newo's tools turn each dialog into a scripted-caller scenario: before each caller line, one `wait_agent_done` per agent line expected (45 s after a lookup, search or knowledge call), then `silence 4`, then `say`; at the end waits and `hangup`. A dialog the platform caller cannot play is `supported: false` (BLOCKED).
- **Whole seconds only** in `silence` and `timeout`: the platform timer never fires on 1.5, and the caller stays mute.
- **Pause 4 s** before each caller line: transcript chunks of one agent line arrive up to 4-5 s apart, and a shorter pause makes the caller cut the agent mid-sentence and the script fall out of step.
- One runner per caller org; the same caller waits 100 s before calling the same agent again.
- **Never kill a runner in the middle of a call**: the platform call goes on without it, and the same caller's next call becomes a reconnect to that session ("I'm still here"), which is not a test. Stop between calls.
- The called number accepts only a few calls: `make_call` comes back `result_error` `active-call-by-number-limit`, even when no session of the target is open. The runner reads the refusal from the caller's timeline, stops at once (`dial refused`), and the queue redials after 90 s, up to 4 times; a refused dial is never graded. A runner that waits out its whole budget instead loses cases.
- **Check the test data before the run.** A dialog built on a live listing breaks when the listing leaves the backend (in a reference run two listings answered `no_match`, though the previous run had found one of them). Probe each address or ID the dialogs use right before the run; a case whose data is gone is graded on the agent's behaviour with what the backend did answer, and the dialog is updated to a listing that exists.

- G4. Outbound agents. 5A.6 is inbound only: the caller org calls the agent. The scripted caller cannot answer a call the agent places; the AI assessor will do it over the ordinary phone **(planned, §8.2b)**. These cases have `(out)` in their ID. For an agent whose main function is outbound (reminders, pre-collection, callbacks): run the outbound cases as web or sandbox sessions started with the outbound test attributes, plus calls to a tester's own phone; mark the scripted-voice part of those cases BLOCKED, never Fail; the inbound cases (the customer calls back) run as in 5A.6.

- C1. Text before voice. After step 5, run every dialog once through the sandbox chat connector (§8.2 Run 1). It finds contract defects (scenarios, gates, tools, slots) in minutes. Scripted voice runs start only when the text run is at least 90% A+B, and voice runs cover first the cases where voice matters: timing, interruptions, silence, spelled values, transfers. A reference agent that went to voice first reached only 5 of 16 dialogs in three runs.

- C5. Probe the test data by script, as the first line of every run, not by hand.

- G9. Session timeout before a scripted run. Set the target's `project_attributes_setting_conversation_session_timeout_unfinished_voice` to 60 s (write when quiet, read back) or run with `SC_WAIT_TARGET_CLOSED=1`. With the default 300 s, the next case from the same caller is a reconnect (a case opened "I'm back on the line"; search memory carried the previous case), and open sessions hit `active-call-by-number-limit`. This, not only a killed runner, was the main cause of reconnects; the 100 s wait in 5A.6 is safe only with 60 s.
  - _One call at a time._ A number may take only one call at a time. Gap between cases (Newo, 22.12.2026): 90 s after the previous call ends, with the target's timeout at 60 s; the caller's runner stops its own session at once.
  - _Target state._ Target state for every agent (Newo, 22.12.2026, handed to the MUL core): a voice session that ends with a normal goodbye cuts every call timer and closes within a few seconds (10-15 s at most); a call dropped without a goodbye closes after 60-90 s; no timer or technical event after the end of the conversation (persona reset, silence controller, notification timer) may open a new session.
  - _Until then._ Until the core does this by default, every test run sets the target's unfinished-voice timeout to 60 s before the first case and records it in the Implementation Log.
  - Runner note: after the caller hangs up, the target may open a 3-s session 'Persona attributes have been reset' for the same number; match a case to the oldest target session since the case started, not the newest.

- G10. Callers checked before each run. Each caller org closes its session about 1 s after hang-up, and one probe call shows each caller really reaches the target; a caller whose `make_call` succeeds but no conversation starts is dropped.

- G11. One caller number, many names. The agent remembers the number's previous call ("Is it still Sam?"). Give each case a fresh caller persona or reset it; a line caused by the previous case's memory is RETEST, not Fail.

- G14. Compare with a baseline. Run the same cases against the previous build too, as a test agent, never the live production agent (3 callers, a third of the cases each, every case to both agents), and grade a sample of anonymized past calls the customer approves (§2.1a) before calling the new build better or worse.

---
Where the § references lead (open one only when the step needs it):
- §2.1a: `../../nfb-discovery/references/materials-and-secrets.md`
- §8: `../SKILL.md`
- §8.2: `run.md`
- §8.2b: `ai-assessor.md`

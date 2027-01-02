# What the agent sends out: two kinds

Everything that leaves the conversation for a back end (a booking, a ticket, a lead, a CRM entry, a summary) is one of two kinds. **Decide the kind for each one when the dialogs are written, and look at it again when the contract is formed.** Explain it to the user both times: it is their decision, with your recommendation.

**Conversation:** a voice call, or a stretch of a chat up to its first long pause. One session can hold several conversations.

| | (a) The caller asked for it | (b) A silent record for the business |
|---|---|---|
| Examples | an appointment, a table, a support ticket, an application | a lead, a CRM entry, a summary |
| What the caller hears | that it succeeded, or that it did not; a number when there is one | nothing |
| When it goes out | **inside the conversation** | **after the conversation ends** |
| Why | the caller must not hang up without knowing | the model cannot forget it; a correction and a late "no" still count; one record instead of several |
| In the sample dialog | the agent's words, the `Tool call`, the `Tool result`, the agent's words for each result | no spoken line. A last row, speaker `Platform`: when, to whom, which values |
| In the test case | what the caller hears, and what arrived | the expected result begins with "After the conversation ends:" and names what arrived |

What you say to the user: "A booking is made while the caller is still on the line, so they hear that it worked. The note for your sales team goes out after the call: then nobody waits for it, it cannot be forgotten, and it holds what the caller corrected at the end. Is that all right?"

## "Send it as soon as you have it": recommend the end, kindly

People who built agents on other platforms often do not know that a send can wait for the end of the conversation. So their requirements, and the agent they show as an example, send the lead in the middle of the call, at the moment when the number is known. **Do not simply build it that way, and do not argue. Explain it once, with the reasons, and strongly recommend the end.**

First the question that decides: **did the caller ask for this, or is it our own idea to collect it?** A booking, an appointment, a ticket: the caller's request, inside the call. A lead, a CRM entry, a summary: ours, after the conversation. The reasons:

1. **People change what they said.** Later in the call they correct the phone number or the e-mail address, or give another one. What was sent earlier is wrong, or a second record follows it.
2. **People may take their consent back.** At the very end somebody says "please don't keep my details". A record that is already out cannot be called back; one that waits is simply not sent.
3. **The picture is complete only at the end:** what they want, when, how it ended. One full record is worth more to the sales team than an early half.
4. **The agent has its mind on the caller.** A silent send in the middle can be forgotten, or make the caller wait.

What you say, in the user's language and with their example:

> "Your description sends the lead as soon as we have the phone number. I strongly recommend sending it right after the conversation ends. Callers correct their number or e-mail during the call, and some say at the end that they don't want their details stored. If we send early, your CRM holds a wrong number, or data we were asked not to keep. After the call you get one complete, corrected record, moments later. A booking is different: the caller asked for it, so it happens during the call, and they hear that it worked. Shall we do it this way?"

- **They still want it in the middle:** ask what happens with it in that minute. A person who joins the same call, or a screen that opens for them, is a real reason. "Our old agent does it so" is not one: say so kindly, once. Then it is their decision: build it, late rather than early (after the last correction can come, not at the first digit), and write a row in the Requirements: who decided, when, why, and that a later correction and a refusal need a second send or a deletion on their side.
- **A requirement, a sample dialog or an example agent that says "send when known" is no such decision yet.** It is the reason for this talk. Until the answer is there, write the record as (b).

**(planned) A tool that starts by itself when the conversation ends.** The core does not have this trigger yet. Do not promise it, do not write it into a contract and do not invent a key for it. Until this text names the core version:
- **The End of Session Report** of the template carries what a person of the business has to read. **It is off on a new agent** ("The analysis after the call" below): the business wants it, so that is a requirement, and it switches the analysis on. It goes out after the session, not after each conversation, and its conditions decide who gets it (`two-sides.md`, "Sent is not arrived").
- **The business wants the record in a system of its own:** write the requirement and the last row of the dialog as (b), and tell the user that it waits for this function. They need it now: a silent action inside the call, once, with its gate, **as late as possible: after the last question, when the caller says that this is all,** never when the value is first said. Say openly that the model can miss it, and count in the test runs how often it arrived.

## The analysis after the call: off, until the business asks for it

After a conversation the template can let a model read it once more and write a summary, a category, lead and success statistics and the End of Session Report. Nobody on the line notices it, it costs extra on every call, and a simple booking does not need it. **So a new agent has it off, in every industry.** Do not offer it. The business asks for a report, a summary or statistics after the calls: a row in the Requirements, and then it is on.

| | No requirement (the default) | A requirement asks for it |
|---|---|---|
| `project_attributes_setting_session_ended_full_processing_enabled` | `False` | `True` |
| `project_attributes_setting_session_ended_on_conversation_ended_enabled` | `False` | `False` |
| A build | `build.py start` does it: both go into the install, and `build.py` names one that came back | `build.py start --analysis R-12`, at any time. A report also needs `project_attributes_setting_session_ended_report_enabled` = `True` and its receivers |

- **Both, never only the first.** With the second one `True` the session closes at the hang-up, and a caller whose line dropped starts from zero. **An install or a new version can put it back to `True`:** read both after each one. Only a line on which every call is a new conversation on purpose closes at once.
- **What stays:** the recording, why the call ended, every message and booking of the conversation, and on a phone call the message to the team that was promised and not yet sent: it still goes out after the hang-up.
- **What goes:** the summary, the category, the statistics, the End of Session Report, and the comparison of expected and actual result. A system that reads one of them needs the requirement.
- **In a web chat nothing sends a promised message later.** There `project_attributes_setting_promised_action_check_enabled` is `True` (health check H43), and a test case ends right after the promise.
- **An agent that already works keeps what it has.** Somebody may read its reports: name it, and change it only after the owner's "yes".

## Not the same information twice

- **One request goes to one place.** The booking stands in the booking system: a second copy in the CRM is normally superfluous. Recommend one or the other.
- **Two sends are fine when they cover different people:** a booking during the call, and a lead only for a large group or for a caller who booked nothing.
- **A copy on purpose** only when the business confirmed it in so many words. It is a row in the Requirements tab, with who confirmed it and when.
- **The gate of the later send leaves out what was already sent.** Its conditions: does it apply to this caller, was it sent already, did the caller refuse?

## A refusal stops the send

- **"Do not write that down", "do not pass on my data":** nothing about this caller goes out as a silent record, also when they say it at the very end.
- **"Do not call me" is another wish.** It is a field of its own: the record may go out, and it says that nobody should call.
- One field for both loses one of the two. Write a dialog for each one that callers of this business really say.

## The pause before the session closes (planned)

It counts from the core version that brings the trigger. Until then the times of the health check hold (point H11).

| The agent has | Pause between the end of the conversation and the end of the session |
|---|---|
| no tool at the end | may be very short |
| a tool at the end | never under 15 seconds, also after a proper goodbye |
| a slow tool at the end | the wait for the last values, plus the tool's time limit, plus a margin |

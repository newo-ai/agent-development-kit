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

**(planned) A tool that starts by itself when the conversation ends.** The core does not have this trigger yet. Do not promise it, do not write it into a contract and do not invent a key for it. Until this text names the core version:
- **The End of Session Report** of the template carries what a person of the business has to read. It goes out after the session, not after each conversation, and its conditions decide who gets it (`two-sides.md`, "Sent is not arrived").
- **The business wants the record in a system of its own:** write the requirement and the last row of the dialog as (b), and tell the user that it waits for this function. They need it now: a silent action inside the call, once, with its gate. Say openly that the model can miss it, and count in the test runs how often it arrived.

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

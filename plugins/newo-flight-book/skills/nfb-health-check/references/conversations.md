# Part 1: what real conversations say

Settings show what the agent should do. Conversations show what it does. This part answers two questions: why do people call, and do they get what they want?

## Which conversations

- **The last 50 to 100 with real people**, calls and chats. Fewer exist: take all, and say how many. No real ones yet: the last test runs, named as tests.
- The list: `GET /api/v1/bff/sessions` through `newo_request` of Knowledge Studio (`is_test` stands in each row). The text: `GET /api/v1/chat/history` with the `user_actor_id` of that session; it gives everything this person said, so keep the time of the session only. The end time and the number of messages in the list can be missing or wrong: judge by the conversation itself.
- **Note for each call whether it brought a phone number**, without writing the number down: save the list of sessions, then `python3 <plugin folder>/tools/caller_number.py mark sessions.json calls/*.json`. It writes `"caller_id": true` or `false` into each file. A phone number in `persona` means that it arrived with the call or is known from an earlier one; a web call has an internal ID there. A deleted persona tells nothing: look at the connector (`newo_voice_connector` is the phone line) and write it by hand, or leave it out. Point H55 needs it: asking for a number is a mistake in one call and right in the other.
- Leave out your own tests and the testers' numbers. The agent changed in this time: take the conversations after the change, or count both parts apart.
- **Health data** (a practice, a pharmacy, HIPAA mode): anonymized transcripts only, "Live calls" in `../../nfb-harness/SKILL.md`. Without them count from the list alone (how many, when, how long, which channel, handed to a person or not) and say that nobody was read.

## How to read them

1. Say in one line how many you read. A hundred conversations are a lot of text: background tasks read ten each and write **one line for each conversation** into a file, nothing else comes back.
2. The first ten you read yourself, and make the list of reasons from them: 5 to 12, in the words of the business ("Booking", "Change a booking", "Opening hours", "Wants a person"). Give it to all tasks. A reason that is not on it: `Other: <words>`; look at these at the end and add what comes back three times.
3. One conversation with two requests: the reason is the first one; the result counts for all.
4. **Grade the result for the caller**, by the meaning of the grades in `../../nfb-test/SKILL.md`: _Success A_ the best way, _Success B_ the caller got it, but with a detour (asked twice, a long silence, a clumsy sentence), _Fail_ the lead or the case was lost, wrong information that matters was given, or private data was given without identification. Nothing else is a Fail. _No request_: a wrong number, silence, spam. A handover to a person is a success when the person was asked for or the rules say so; the agent should have done it itself: Success B when the case arrived, a Fail only when it was lost.
5. **Is the caller content?** Signs of the opposite: says it twice, "you don't understand me", asks for a person in the middle, hangs up before the end, calls again the same day for the same thing. Write the sign into `why`.
6. The agent promised something ("I'm passing it on", "you are booked"): is there an action with a result in the log? No action means that the case was lost: a Fail, however nice the call was.

Then `python3 <plugin folder>/tools/call_reasons.py calls.jsonl`: the table with the shares. The form of a line stands at its top; it refuses a line with a phone number or an address in it. **Never count by head.**

## What to do with it

- The table goes into `health-<date>.md`; the three most frequent reasons and the rates go into the report, with the number of conversations and the dates.
- Read the Fails again yourself, all of them up to ten, before you give a cause: `../../nfb-debug/references/what-went-wrong.md`. The judge may be wrong, too.
- A frequent reason without a sample dialog is the best next dialog. A dialog that nobody ever needed is one to drop.
- These grades and the grades of a test run are two numbers. Never mix them.
- Fewer than 20 conversations: say "too few for percentages", and give the counts.

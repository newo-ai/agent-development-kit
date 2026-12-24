# US text messages: A2P 10DLC registration

In the US, business texts from an ordinary local number (a "10DLC" number) must be registered with the
carriers first. This is **A2P 10DLC registration**: the business (the brand) and what it texts (the
campaign) are registered and approved, and each sending number is added to the campaign.

**Texts from an unregistered number fail.** The caller gets nothing. On a call, the agent learns of the
failure some seconds later, often after it said "I've sent you a text". So a text that arrives on a
phone is a launch check for every agent that texts from a US number.

## Does this agent need it?

Yes, when the agent's number is a US local number and it texts:
- answers to people who text the agent;
- texts to the caller during a conversation:
  [`project_attributes_setting_sms_send_information_enabled`](../../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_enabled);
- a promotional text after the conversation:
  [`project_attributes_setting_session_ended_sms_enabled`](../../reference/attributes/4-agent-behavior.md#project_attributes_setting_session_ended_sms_enabled);
- a text after a successful booking:
  [`project_attributes_setting_booking_success_notification_on_sms_enabled`](../../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_booking_success_notification_on_sms_enabled);
- reports sent by SMS:
  [`project_attributes_setting_session_ended_report_criteria_template`](../../reference/attributes/5-reports.md#project_attributes_setting_session_ended_report_criteria_template);
- texts sent by the outbound project ([outbound playbook](../../playbooks/outbound-agent.md)).

No, for calls only. Special cases:
- **A toll-free number** has its own verification instead of 10DLC, and can't text the US or Canada
  before it is approved
  ([Twilio](https://www.twilio.com/docs/messaging/compliance/toll-free/console-onboarding)). How Newo
  handles it is (to confirm).
- **A number outside the US:** other countries have their own rules. A Canadian number that texts US
  phones may need 10DLC too (to confirm). Ask Newo support.

## Who registers the number

- **A US number from Newo:** Newo. The platform adds the numbers it buys to Newo's own texting setup by
  itself, so don't ask the business for a tax ID or sample texts. That this covers every number, and how
  long it takes, is (to confirm): one test account still got error 30024 five days after its number was
  created (December 2026). So test, don't assume.
- **A number the business brings itself:** the business, at its own phone provider. It usually needs the
  legal business name, address, website and tax ID (EIN), what it texts with two or three samples, and
  how people agree to texts and stop them ("STOP")
  ([Twilio's overview](https://www.twilio.com/docs/messaging/compliance/a2p-10dlc)). Review takes from
  days to weeks (to confirm). The business enters these details itself; keep them out of the chat.

## Check it before launch

1. **Test mode is off for the tester's phone.** In test mode the agent only pretends to text, so the test
   proves nothing ([AGENTS.md, rule 10](../../AGENTS.md#3-rules-always)). The sandbox sends no texts either.
2. After a "yes", have the agent text a US mobile phone of the tester, in the way callers will get it
   (during a call, after a booking).
3. **Pass:** the text is on the phone. The agent's words are not proof.
4. Nothing arrived: read the error (next section). Until a text arrives, keep texting off on a live
   agent, or tell the business that texts may not arrive.

Do it again after every [number change](phone-numbers.md#change-an-agents-number): the new number starts
from the beginning.

## A text didn't arrive: read the error

The error is in Newo, as an event `send_sms_error` with a `code` and a `reason`. In the Newo MCP:
`search_conversations` with `event_names: ["send_sms_error"]`, `turn_type: "custom"` and the time of the text.
Don't filter by session: for a call, the text can belong to another session. The same text can fail
two or three times, because the platform tries again.

| Code | What it means | What to do |
|---|---|---|
| [30034](https://www.twilio.com/docs/api/errors/30034) | the number is not in an approved campaign | a number from Newo: request below. The business's own number: finish the registration |
| [30035](https://www.twilio.com/docs/api/errors/30035) | the number was just added and is still being registered | wait 24 hours and test again; then the request below |
| [30024](https://www.twilio.com/docs/api/errors/30024) | the carrier doesn't know the number yet, for example while a registration is being set up | wait a day and test again; then the request below |
| [30032](https://www.twilio.com/docs/api/errors/30032) | a toll-free number that isn't verified | request below |
| `OPT_OUT` or 21610 | this person stopped the texts | nothing: only they can turn them on again |
| 21614, 21635, 30006 | a landline, or a number that can't get texts | test with a mobile phone |
| another code | see [Twilio's list](https://www.twilio.com/docs/api/errors) | |

No event and no text: texting is off, test mode is on, or the agent never sent it. Check the settings
above.

**The request:** an [operations request](../support/README.md#operations-request) through
[draft-support-request](../../skills/draft-support-request/SKILL.md), `Request: other`, "US texting
registration": account `idn`, the agent's number, the code, the time (UTC) and the session id. Leave out the
phone number that should have got the text.

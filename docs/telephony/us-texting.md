# US text messages: A2P 10DLC registration

In the US, business text messages from an ordinary local number (a "10DLC" number) must be
registered with the carriers first. This is **A2P 10DLC registration**: the business (the brand)
and what it texts (the campaign) are registered and approved.

**Unregistered texts fail, and the agent doesn't notice.** The phone provider (Twilio) refuses the
text with an error, but the agent may still say "I've sent you a text", and the caller gets nothing:

| Error | What it means |
|---|---|
| [30034](https://www.twilio.com/docs/api/errors/30034) | the number is not in an approved A2P 10DLC campaign |
| [30024](https://www.twilio.com/docs/api/errors/30024) | the number is not set up at the carrier yet, for example while a new registration is still being processed |

The error is in the message log, as the text's delivery status, not in the conversation (to confirm:
where a partner sees that log for a number bought through Newo; ask Newo support if you can't find
it). So registration is a launch check for every agent that texts from a US number.

## Does this agent need it?

Yes, when the agent's number is a US local number and any of these is on:
- texts to the caller during a conversation:
  [`project_attributes_setting_sms_send_information_enabled`](../../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_enabled);
- a promotional text after the conversation:
  [`project_attributes_setting_session_ended_sms_enabled`](../../reference/attributes/4-agent-behavior.md#project_attributes_setting_session_ended_sms_enabled);
- a text after a successful booking:
  [`project_attributes_setting_booking_success_notification_on_sms_enabled`](../../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_booking_success_notification_on_sms_enabled);
- reports sent by SMS (who gets which report:
  `project_attributes_setting_session_ended_report_criteria_template`, see
  [Finish the configuration](../../playbooks/finish-configuration.md)).

No, for calls only, and for numbers outside the US. Other countries have their own texting rules;
ask Newo support. A US toll-free number has its own verification instead of 10DLC (to confirm
how Newo handles it).

## Who registers the number

- **A US number bought through Newo:** whether it texts under Newo's own A2P 10DLC campaign, or each
  business registers its own, is **(to confirm)**. Ask Newo before you collect anything from the
  business.
- **A number the business brings itself:** the business registers it; the list below is what it
  usually takes (to confirm).

## What the partner prepares

Only when the business registers its own number. Collect this from the business and keep it out of
chats and issues when it is not public:
- legal business name, address, website, and the business's tax ID (EIN);
- what the agent texts: for example booking confirmations, a link to a menu, a reminder;
- two or three sample texts, as the agent sends them;
- how callers agree to get texts (for example, they ask for the text during the call), and that
  "STOP" ends texts.

## How to get it done

1. Check whether the number is already registered: ask Newo support in an operations request
   ([support](../support/README.md#operations-request), Request: other, "A2P 10DLC status").
2. If it is not, ask who registers it (above). For the business's own registration, send the
   details through the secure way Newo support gives you.
3. Wait for approval. Carrier review takes from days to weeks (to confirm). Until it is approved,
   keep texting off on a live agent, or tell the business that texts may not arrive.
4. After approval, send one test text from the agent to your own phone. Check that it arrives and
   that its delivery status shows no error.

A new or changed US number must be covered by a registration too before it texts (to confirm whether
Newo does this for a number it sells):
[Change an agent's number](phone-numbers.md#change-an-agents-number).

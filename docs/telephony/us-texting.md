# US text messages: A2P 10DLC registration

In the US, business text messages from an ordinary local number (a "10DLC" number) must be
registered with the carriers first. This is **A2P 10DLC registration**: the business (the brand)
and what it texts (the campaign) are registered and approved.

**Unregistered texts can be dropped with no error.** The agent says "I've sent you a text", the
Newo platform may show it as sent (to confirm), and the caller gets nothing. So registration is a
launch check for every agent that texts from a US number.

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

## What the partner prepares

Collect this from the business and keep it out of chats and issues when it is not public:
- legal business name, address, website, and the business's tax ID (EIN);
- what the agent texts: for example booking confirmations, a link to a menu, a reminder;
- two or three sample texts, as the agent sends them;
- how callers agree to get texts (for example, they ask for the text during the call), and that
  "STOP" ends texts.

## How to get it done

1. Check whether the number is already registered: ask Newo support in an operations request
   ([support](../support/README.md#operations-request), Request: other, "A2P 10DLC status").
2. If it is not, send the details above through the secure way Newo support gives you. Who
   submits the registration, Newo or the partner, is to confirm.
3. Wait for approval. Carrier review takes from days to weeks (to confirm). Until it is approved,
   keep texting off on a live agent, or tell the business that texts may not arrive.
4. After approval, send one test text from the agent to your own phone and check it arrives.

A new or changed US number needs registration again before it texts (to confirm whether Newo
moves the registration to the new number):
[Change an agent's number](phone-numbers.md#change-an-agents-number).

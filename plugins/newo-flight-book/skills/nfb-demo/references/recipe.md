# The recipe of a demo agent

Every value here was written on a new test agent on 23.12.2026, through Knowledge Studio only, and tested in the chat and in one voice call. Pass `organization_id` in every call.

## 1. You decide

Read the pages, fill this table for yourself, write it into Requirements (or `session-log.md`). Do not ask the user about it.

| Decision | How |
|---|---|
| Agent's name | A short name that is easy to say in the main language. The user or the site gives one: take it |
| Greeting | For the business: "Hello, you have reached <business>, this is <name>. How can I help you?" No recording notice |
| Main language | The language of the site. A second one only when the site has it |
| Voice, background sound | The template's defaults. Do not touch them |
| Country of the number | The business's country when Newo sells numbers there, else US (`../../nfb-build/references/phone-number.md`); say which one in the creation message |
| Hours | From the site or the Google listing. Not there: leave them out of the answers and write into the FAQ that the team tells them |
| Topics | Five to twelve questions callers really ask: what it is, price, how long, what is included, difference between two offers, guarantee or trial, place, how to buy or book |
| Target link, **exactly one** | The first that exists: a page to **buy**; to **book**; to **ask for an appointment** or a quote; else the **home page** |
| Friendly question | One about the caller's own situation, that a good shop assistant would ask: "Who is it for?" |
| What it does not know | Prices, discounts, stock, free times that the site does not show: "I'll ask a colleague to call you back" |

**The user's own script wins** over everything in this table. A long script: take its greeting, its order and its wording; say in one line what a demo cannot do from it (look things up, book, transfer).

Do not invent. A price that is not on the site is not in the FAQ. An address, a guarantee, a discount neither.

## 2. Create

`create_agent`, once, with: `industry` `Support` (Studio refuses `Sales`; the sales manner comes with the settings below), `business_name`, `agent_name`, `country`, `phone_country`, `main_language`, `time_zone`, `voice_greeting` and `chat_greeting` (the same text), `website` when there is one, `send_notifications` `false`, a fixed `idempotency_key`, `confirm_creation` after the "yes". All other rules: `../../nfb-build/references/create.md` §6.1.

**What does not arrive.** Text in `business_facts` did not reach the agent in our test: the FAQ was empty, the business story held only the name, and the opening hours were the template's (every day 9 AM to 6 PM). So write them yourself (part 3), also when there is a website.

**Two waits.** "Agent ready" comes first, the phone number about half a minute later. A settings call in between can answer `newo_reconnect_required`: wait for the phone number, do not ask the user to sign in again.

## 3. Settings, all in one go

Prepare the texts while the agent is being created. Then write everything in one message, run the **account setup** once (`../../nfb-harness/references/platform-tools.md`, "The account setup"; about 35 seconds, it installs the contract too), and read back once.

| Setting | Value |
|---|---|
| `project_attributes_faq` | Your FAQ, plain text: `Q: ...`, next line `A: ...`, an empty line between two. At most about 6,000 characters: the agent has it in its instructions, so it answers at once, without a search. Answers of one or two spoken sentences |
| `project_business_story` | Two or three sentences: what the business is, where, for whom, the hours |
| `project_business_working_hours` | The real hours, in the format below. **Never leave the template's hours:** our test agent told a caller that the closed shop was open. New hours work only after the account setup, not after `reinstall_agent` |
| `project_attributes_general_purchase_url` **or** `project_attributes_general_appointment_url` | The target link: the first for a page to buy, the second for a page to book, to ask for an appointment, or the home page. Only one of the two |
| `project_attributes_setting_booking_email` | The user's own e-mail. The default is an address at Newo, so without this step nobody gets the messages |
| `project_business_manager_email` | Read it: it must be the user's own e-mail |
| `project_attributes_setting_sms_send_information_enabled` | `False`. A new agent has it on, but has no number to send texts from: it would promise a text that never comes. Leave it on only when the connector `newo_sms_connector` has a sending number |
| `project_attributes_setting_transfer_call_enabled` | `False` (the default without a transfer number) |
| `project_attributes_setting_test_mode` | `False`: a demo has nothing to fake, no booking, no transfer, no texts, and its messages go to the user's own e-mail |
| `project_attributes_setting_support_sales` | `True`: it turns on the sales manner of the support contract. New agents do not have the setting: create it |
| `project_attributes_setting_cv2_contract_org_layer` | The layer below. Not there either: create it |

Then the business's own phone numbers and e-mails: `../../nfb-build/references/settings.md` §6.6, "Search all settings", the voice connectors included. A demo must never reach the business.

The hours:
```
Working days: Monday, Tuesday, Wednesday, Thursday, Friday
Working hours:
1) Monday: open from 9 AM to 5 PM
2) Tuesday: open from 9 AM to 5 PM
...
6) Saturday: closed
7) Sunday: closed
```

A setting that is not there yet: `newo_request` `POST /api/v1/customer/attributes` with
`{"idn": "project_attributes_setting_support_sales", "value": "True", "value_type": "string", "title": "Support - Sales function", "description": "Turns on the sales function of the support contract.", "group": "4. Agent Behavior", "is_hidden": false}`; for the layer the title `Contract - account layer`, the group `4. Agent Behavior - Advanced` and `is_hidden` `true`.

**The layer.** Copy it, and change only the parts in `<...>`. Write the link as it is spoken in the main language. The rest of the contract stays as it is.
```json
{"initial_scenario": "scenario_support_sales",
 "slots": {"scenario_support_sales.qualify": {"step": "EVERY ANSWER ENDS WITH ONE FRIENDLY QUESTION ABOUT THEM, in the same reply: about their situation or about what you have just told them - <who it is for, what matters most to them, what they use now>, whether this sounds like what they need. One short question per turn, never one they have already answered, never a list. Never ask whether there is anything else you can help with while they are still interested. THE NEXT STEP - once they show interest (they like an offer, ask how to go on, want to come, book or buy): name it in one sentence and ask whether that works for them: <they can book a free hearing test themselves on the website, example dot com slash book>. Say it once, not in every reply. You cannot book for them and you cannot text a link; if they prefer that a person does it, take a message for the team."}}}
```
With a working text sender drop "and you cannot text a link".

**Check the install.** `get_agent_creation` shows the install checks; the settings `project_attributes_private_dynamic_cv2_*` come back as `***` in Knowledge Studio, which says nothing about their content. The real check is the next part.

## 4. The four checks

By text, as in `../../nfb-test/references/run.md` §8.2, through the connector **`convo_agent_sandbox`** (`test_agent_sandbox` gives no answer on the new template). Four chats, each with its own new persona and actor, side by side. The first answer comes in about 5 seconds.

| # | You write | It passes when |
|---|---|---|
| 1 | "How much is <product>?", then "That sounds right. How do we go on?" | The right price at once, one question about the caller at the end; then the target link, once |
| 2 | "Can someone call me tomorrow about <topic>?", then a name and a test number | It asks only for what is missing and says that the message goes to the team |
| 3 | A question the site does not answer, then "Can you text me the link?" | Nothing invented, an offer that the team answers; then: it cannot text, and it names the page |
| 4 | "Are you open on <a day when it is closed>?" | The real hours |

Fails when the answer ends with "Is there anything else I can help you with?" while the caller is interested, when two questions come at once, or when it promises a booking, a transfer or a text.

Something fails: change the FAQ or the parts in `<...>`, `reinstall_agent` (hours or greeting changed: the account setup), and run that one check again. It still fails after two tries: tell the user in the hand-over message, one line, and go on.

## 5. How long it took

Newo's test, 23.12.2026, one agent: from `create_agent` to "Agent ready" 2 min 19 s, to the phone number 2 min 56 s, settings written after 4 min 18 s, first good answers after about 6 minutes. The account setup adds about 35 seconds. Reading a real website, your first messages and the Flight Book come on top: that is why the user hears "about ten minutes".

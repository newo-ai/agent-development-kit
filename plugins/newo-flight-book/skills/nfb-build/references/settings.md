# Form, functions, test mode and test addresses

> **Pack note** (run lesson): the greeting is stored in several places, and the phone says a separate copy. After you write it, follow "Greeting places" in `../../nfb-change/references/impact-map.md`.

### 6.3 Business form and persona
Write from the notes (§4.1, §4.2), all in one go (§0.2, "Write settings in one go"): business name, time zone, working hours, agent
name, primary language, greeting, speaking style, voice (Alnilam / Kore), and the country code of the business's
phone. The greeting never carries a recording notice ("this call may be recorded"): the platform says it before the
greeting, so the caller would hear it twice; remove it if the creator's greeting has one. For a rare language or a dialect, write the greeting, the disclaimer and the speaking style by §6.10. Then, after the last write of step 5.1, run the **account setup** once (`../../nfb-harness/references/platform-tools.md`, "The account setup"): without it the agent goes on
with the old hours and the old phone greeting. It installs the contract too. Check the report.
**One fact, many settings**: the business name, the agent's name, the hours and the country each appear in several
settings (greetings, schedule texts, the routing directory, the phone region). When you set one, set or check all of
them in the same step (§7, check B).
### 6.4 Functions and capabilities
- **Booking**: set the booking mode from §4.3 and the services; disable everything that belongs to a booking system
  the business does not have (in request mode no slot search, no patient lookup). A restaurant: the way it books in phase 1 stands in the Requirements tab (`../../nfb-discovery/references/restaurant-booking.md`).
- **Fields**: the profile's fields plus the user's choices, each with its level from the §4.3 table (hard = required, soft = desirable); every question the agent asks must match the field it fills
  (a field asking for "full name" while the greeting asks only for a first name produces a second question).
- **Routing directory** (IVR): one JSON setting, `project_attributes_setting_routing_directory`; the old transfer map
  `project_attributes_setting_transfer_call_phone_numbers` must be empty. Shape, rules and how to apply it: §6.4a (intents with
  policies, slots, destinations, schedule, rules with a catch-all last). Also set `project_attributes_setting_transfer_call_enabled`
  to `True`: a creator leaves it off when it got no transfer number, and then the platform refuses every transfer the
  directory chooses ("Call Transfer feature is not enabled"); the install report warns `routing_without_platform_transfer`.
- **What may be sent** by text message and e-mail: a general rule that needs no question to the user; the settings hold only what differs for this business (`../../nfb-contract-forge/references/known-steps.md`, "What may be sent").
- **No transfer**: if phase 1 has no transfer, turn the transfer tool off in settings; the template adds the "no
  transfer" rule itself (check `install_report.no_transfer_rule = true`). Do not write your own rule into prompts.

**Each person has their own queue:** `project_attributes_setting_contract_queue_per_caller_enabled` = `True` on every new agent (core 2.1.25 or newer). A support or sales agent gets it at its first contract installation; on any other (dental, restaurant) set it yourself, and make one round with several calls at once before the agent goes live. Why: health check H40.

**No analysis after the call:** `project_attributes_setting_session_ended_full_processing_enabled` and `project_attributes_setting_session_ended_on_conversation_ended_enabled` are both `False` on every new agent, in every industry, until a requirement asks for reports, a summary or statistics. `build.py` puts them into the install of an agent from a sample; for any other write them here. **Read both back after every install and every new version:** the second can come back as `True`, and then a dropped call starts from zero. Why, and what goes away: `../../nfb-contract-forge/references/two-kinds-of-sends.md`.

### 6.5 The web chat: wanted or not, and in the colours of the business
**First the answer from the interview** (does the client need a chat?). _No:_ `project_attributes_setting_scenario_channel_versions_enabled` = `False`, then the contract installation; the rest of the chat stays as it is, and the steps below fall away. Write the value in both cases, never leave it empty: which one a new agent starts with depends on its template. _Yes:_ this setting and `project_attributes_setting_promised_action_check_enabled` = `True` (never `project_attributes_setting_chat_native_tools_enabled` = `True` without it), `project_attributes_setting_chat_sms_enabled` = `True` only when the business wants text messages from the chat; then the contract installation, and the steps below. Core 2.1.26 or newer (`../../nfb-contract-forge/references/voice-and-chat.md`, part 2).

Do this by yourself for every agent with a chat for customers, without a question, and tell the user in one line which colour you took. It is one setting of the connector `newo_chat`: `color`, one value of the form `#RRGGBB`. The chat's header, the caller's bubbles and the open button take it. Empty: the chat comes up in the standard blue.
1. **Find the colour:** the brand guide when there is one, else the CSS of the website: the colour of the main buttons and the header. A count of the HEX values in the CSS is a first guess. **Take the accent, not the colour of the text or the background,** which is often the most frequent one.
2. **White letters stand on it.** The contrast to white is at least 4.5 to 1 (`tools/health_check.py` counts it). Too light: the darker brand colour.
3. **Write only what changes** with `update_connector_settings` of the Knowledge Studio connector; it keeps the other settings. Also `client_website_url`, when it is not this business's website. The name and the greeting of the chat come from the agent's settings through the account setup: change them there. No website and no brand guide: ask for the colour once, or leave it empty and say so.
4. **Contract Design** shows the colour (section 5, `tools/contract_tab.py --connectors`); write its source into Notes: the page and the CSS value.
5. **Look at it.** `showcase_url` shows the chat on the website, with `showcase_enabled` = `enable` and `showcase_site` = the business's website. "Showcase site is forbidden": give the address with `www.`. **Anybody with the link can then open it:** only on a test agent or with the owner's "yes", and put it back afterwards. The settings of this connector hold a secret, also inside the script and the links: never print them.

A chat that already stands on a live website changes its look at once: that needs the owner's "yes" first.

### 6.6 Test mode and test addresses
Set `project_attributes_setting_test_mode` to `True`. In test mode the agent goes up to the transfer, tells the caller it is a
test call and it will not transfer, and ends the call (the `test_mode` line of `route_call`). A case that expects a transfer
passes when the session shows `route_call` to the expected destination and the agent said that line. Only cases that must
ring a phone (a real transfer test) run with `test_mode` `False`, and only while every number in the routing directory, the
transfer settings and the connectors is a tester's; set it back to `True` right after and write both times into the notes.
**Test mode also simulates texts and e-mails, and the agent still says "sent".** Say it before every call in which a text plays a part, and read the setting right before: an install can put it back to `True`. A case that is about the text itself (it arrives, the link opens, the cold line) runs with `False`, under the same condition and with the same way back as a real transfer test, from a real phone. How it is graded: check AV.

**The test phone and e-mail are never a question.** Asking "which phone numbers and e-mails should the testers use?" stops the person building the agent: at this stage they cannot answer it. Set them by default to that person (the owner, or whoever works with you now): their mobile number for every transfer (working hours and after hours) and for lead and text alerts, their e-mail for call reports and lead notifications.

_No number yet._ If you do not have their mobile number yet, ask for it with its reason: "Please send me your mobile number: during the tests I will forward calls and send text alerts to it. You can change it later."

_Tell the user._ Then tell them in one plain line, without making a point of it, for example: "By our test protocol I have set your number +1 ... for transfers (working hours and after hours) and lead alerts, and your e-mail ... for call reports. You can change these at any time."

_Will the phone ring?_ In test mode the agent does not transfer, so nothing rings: do not promise it. Only before a real transfer test (`test_mode` = `False`) add: "If you call the agent from this same number and ask for a transfer, your phone will show an incoming call while you are still talking: it is your own call coming back, and you cannot answer it; it only shows that the transfer works."

_Other testers._ Use another number or e-mail only when the user offers one; add colleagues only when the user names them.

Put only the testers' e-mails and phone numbers (by default the user's own, above) into every report,
notification and escalation setting. Search all settings for any e-mail address or phone number that is not the
testers' or the agent's own, and clear it, before the first test of any kind, your own sandbox chat included. This includes the voice connectors' settings
(`get_connectors`): the creator copies the business's public number from the website into the bypass and emergency
numbers, and a test call could reach the real business. For a medical or dental practice set
`project_attributes_setting_hipaa_mode_enabled` to `True`. Read back every value you wrote (check O).

---
Where the § references lead (open one only when the step needs it):
- §0.2: `../../nfb-harness/references/platform-tools.md`
- §4.1, §4.2, §4.3: `../../nfb-design/references/interview.md`
- §6.4a: `routing-directory.md`
- §6.10: `voice-and-languages.md`
- §7: `checks-a-r.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AV: `checks-from-runs.md`

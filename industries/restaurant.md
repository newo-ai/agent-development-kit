# Restaurant setup playbook

For an AI assistant setting up a Newo agent for a standard restaurant, café or bar. Read the main
guide first (`read_guide`, the guide itself); its rules always apply: ask the owner before every
change, keep old values, never delete, never ask for an API key. Talk to the owner in their
language, in short messages, about what the agent will know and do.

## The essential work (always, do it first)

A restaurant's callers ask about three things above all. Verify all three with the owner before
anything else, one at a time, and show what the agent will say:

1. **Menu: dishes and drinks (products and services).** Read what the agent has now and compare
   it with the owner's current menu (their website menu page, a PDF or a photo they send, or what
   they tell you). Fix missing dishes, removed dishes, wrong names and categories. Ask about
   dietary information they want the agent to give (vegetarian, vegan, gluten-free, allergens).
2. **Opening hours.** Every day of the week, with breaks, kitchen closing time if it differs, and
   holidays coming up. Check the time zone matches the address.
3. **Prices.** Current prices for the menu items, and whether the agent may say prices on the
   phone at all.

Only when these three are right, move on to reservations, takeaway and delivery, large groups and
events, and reports (see "Next, if the owner wants" below).

## Where the menu goes

- Keep the whole menu, including the wine list or bar card, in the restaurant menu setting
  `project_attributes_restaurant_menu` (and the signature dishes in
  `project_attributes_restaurant_signature_dishes`). The platform builds its own menu overview
  and lookup from it; do not edit `project_attributes_restaurant_menu_overview` by hand.
- Business details, hours and prices follow the main guide's
  "Finish the configuration" playbook ([playbooks/finish-configuration.md](../playbooks/finish-configuration.md)): `project_business_working_hours`,
  `project_business_time_zone`, `project_attributes_products_and_services`,
  `project_representative_agent_providing_prices_explicit_constraint`.
- **No separate knowledge base (AKB) while the whole menu text is at most about 30,000
  characters.** That covers almost every restaurant. Only when the menu with the wine list is
  larger (for example a very long wine list) add the extra part to the knowledge base, as the main
  guide's "Where the agent's knowledge goes" ([assistant guide](../docs/assistant-guide.md#where-the-agents-knowledge-goes), [06-knowledge.md](../docs/06-knowledge.md)) describes.
- Formats and every restaurant setting are in the attribute reference
  [`attributes/industries/restaurant.md`](../reference/attributes/industries/restaurant.md); open it when you need a setting's exact format.

## Keep it simple

A standard restaurant setup needs only the settings above. Do not bring up scenarios, Vibe mode,
the workflow builder, custom skills or code, and do not offer them. Mention them only if the owner
asks for something the standard setup cannot do (for example a custom ordering flow with an
outside system), and then explain in plain words what it would take.

## Next, if the owner wants

- **Reservations:** the booking link the restaurant already uses (for example OpenTable or Google
  Maps reservations) and the email for large-group requests.
- **Takeaway, delivery and catering orders:** the order email and what the agent should collect.
- **Events:** regular events and private dining.
- **Transfers and reports:** who gets calls the agent cannot handle, and the summary after each
  conversation.

Test with a few real questions ("Are you open on Monday?", "Do you have vegan dishes?", "How much
is the ...?") in a new conversation after every change.

## Reservations or orders: two different jobs

Ask the owner which of the two the agent should do. They use different settings and different
integrations.

- **Reservations** (a table at a date and time): the agent checks availability, tells the
  caller, and books only after the caller confirms. Without an integration it sends the booking
  link or hands the request to staff.
- **Orders** (takeaway, delivery, catering): the agent takes the order into the restaurant's POS
  or ordering system. Without an integration it texts the online order link, or passes the order
  to staff by email.

Both are real actions. Before testing either, read rule 10 (test mode) in the
[main rules](../AGENTS.md#3-rules-always): a test booking or order is real unless test mode or
the vendor's test account covers it.

## Which integration fits

Ask which system the restaurant already uses. Then open its vendor page; it has the steps for
the partner and for the assistant. Use the
[connect-integration](../skills/connect-integration/SKILL.md) skill.

| The restaurant uses | Job | What the agent can do | Page |
|---|---|---|---|
| SevenRooms | Reservations | Availability, book, find, reschedule, cancel. No slots that need a card | [sevenrooms.md](../docs/integrations/vendors/sevenrooms.md) |
| Tableo | Reservations | Availability by dining area, book, find, reschedule, cancel | [tableo.md](../docs/integrations/vendors/tableo.md) |
| Mozrest (a bridge to more than 50 reservation systems) | Reservations | Availability by area, book, cancel. No reschedule | [mozrest.md](../docs/integrations/vendors/mozrest.md) |
| Reservours | Reservations | As Mozrest | [reservours.md](../docs/integrations/vendors/reservours.md) |
| Reserve with Google | Reservations | The default restaurant booking path: availability and booking from the Google reservation link | [`project_attributes_restaurant_googlemaps_reservation_url`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_googlemaps_reservation_url) |
| OpenTable | Reservations | `get_integrations` lists it as the `restaurant` integration; what it does for a restaurant agent is **(to confirm)**. Until then, as the next row | [vendor index](../docs/integrations/vendors/README.md) |
| Resy or another system | Reservations | No vendor page in this kit. Send the booking link, or use the generic mechanisms | [integrations](../docs/integrations/README.md#pick-the-mechanism) |
| Clover | Orders | Menu, create and cancel orders | [clover.md](../docs/integrations/vendors/clover.md) |
| PosHUB | Orders | Menu sync, place, check and cancel orders | [poshub.md](../docs/integrations/vendors/poshub.md) |
| Syrve | Orders (delivery) | Menu sync, delivery orders, order status. No table reservations | [syrve.md](../docs/integrations/vendors/syrve.md) |
| No ordering system | Orders | Text the online order link, or email the order to staff | [Settings that matter](#settings-that-matter) |

- **Square** in this kit is Square Appointments (appointment booking), not table reservations or
  food orders ([square.md](../docs/integrations/vendors/square.md)).
- **SevenRooms and Tableo** can also be reached through Mozrest. Use the direct integration
  unless the restaurant already works through Mozrest.

## Settings that matter

Each setting links to its full description. Read the live value before you change anything.

**Reservations**

- [`project_attributes_restaurant_googlemaps_reservation_url`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_googlemaps_reservation_url):
  the Reserve with Google link. Empty or invalid, the default booking path cannot run.
- [`project_attributes_restaurant_large_group_reservation_minimum_party_size`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_large_group_reservation_minimum_party_size):
  from this party size the request goes to the large-group path. Use the same number as the
  booking system.
- [`project_attributes_restaurant_large_group_reservation_email`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_large_group_reservation_email):
  where large-group requests go.
- [`project_attributes_restaurant_regular_reservation_via_link_guidance_instruction`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_regular_reservation_via_link_guidance_instruction):
  what the agent says to walk a guest through the booking link.

**Orders**

- [`project_attributes_restaurant_order_url`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_order_url):
  the online order page. Invalid links are cleared, and the transfer and limitation rules change
  with it.
- [`project_attributes_restaurant_order_email`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_order_email):
  where orders that need staff follow-up go.
- [`project_attributes_restaurant_catering_email`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_catering_email)
  and [`project_attributes_restaurant_catering_questions`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_catering_questions):
  catering requests.

**Text messages (SMS)**

- [`project_attributes_setting_sms_send_information_enabled`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_enabled):
  lets the agent text the caller during the conversation.
- [`project_attributes_setting_sms_send_information_allowed_content`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_allowed_content)
  and [`..._allowed_content_items`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_allowed_content_items):
  what a text may contain, for example the order or booking link.
- [`project_attributes_setting_sms_provider`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_provider):
  which SMS connector path sends the texts.

**Languages**

- [`project_representative_agent_primary_language`](../reference/attributes/2-agent.md#project_representative_agent_primary_language),
  [`project_representative_agent_secondary_languages`](../reference/attributes/2-agent.md#project_representative_agent_secondary_languages),
  [`project_representative_agent_multilingual`](../reference/attributes/2-agent.md#project_representative_agent_multilingual)
  and [`project_business_language_restricted_list`](../reference/attributes/1-business.md#project_business_language_restricted_list):
  which languages the agent may speak.

**Testing**

- [`project_attributes_setting_test_mode`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode)
  and [`project_attributes_setting_test_mode_phone_numbers`](../reference/attributes/4-agent-behavior-advanced.md#project_attributes_setting_test_mode_phone_numbers):
  fake bookings, orders and texts for tests, where the integration supports it.

## Reservations: systems and policies

- Ask whether the restaurant takes reservations by phone, which system it uses, the maximum party
  size without a manager, and the policies (deposits, cancellations, large groups).
- Many restaurants use a reservation system: OpenTable, SevenRooms, Resy, Tableo and others.
  Check [Which integration fits](#which-integration-fits) first. For a system with no vendor page,
  check what it offers:
  - a partner API;
  - an MCP server;
  - only a widget.
- The two-step pattern applies:
  1. check availability;
  2. tell the caller;
  3. book only after the caller confirms.

  See [integrations](../docs/integrations/README.md),
  [Connect external systems](../playbooks/connect-external-systems.md) and the free-tables example in
  [http-rest.md](../docs/integrations/http-rest.md#4-conversation-tools-any-http-api-during-the-call).
- **Availability that the API returns can differ from the widget**, for example for special areas
  or events. Compare both during testing, and report differences to the vendor.
- Large parties, events and special requests usually go to a person: set transfer criteria or a
  callback.

## Orders and catering

Take-out, delivery and catering requests go into the ordering system when one is connected
([Which integration fits](#which-integration-fits)). Otherwise they are often handed to staff: use
the order link, the order email, reports (email or SMS after each conversation) or the
session-ended webhook. Do not promise prices or availability the agent cannot check. Catering
businesses with their own agent use the general playbook ([general.md](general.md)) and the
catering settings
([attributes/industries/catering.md](../reference/attributes/industries/catering.md)).

## Common problems

Find the conversation first ([review conversations](../playbooks/review-conversations.md)), then
check the likely cause. More symptoms: [common issues](../docs/debugging/common-issues.md).

| Problem | Likely cause | What to check and do |
|---|---|---|
| The ordering text arrives without the order link | [`project_attributes_restaurant_order_url`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_order_url) is empty, or was cleared as invalid. That the text takes its link from this setting is (to confirm) | Read the value. Fill it with a direct order page that opens without a login. Check that the SMS allowed content names the order link. Test in a new conversation |
| The agent switches language in the middle of a call | [`project_representative_agent_multilingual`](../reference/attributes/2-agent.md#project_representative_agent_multilingual) is on (the default): any language that is not restricted is allowed | To limit languages: multilingual off and the allowed ones in [`project_representative_agent_secondary_languages`](../reference/attributes/2-agent.md#project_representative_agent_secondary_languages), or block some in [`project_business_language_restricted_list`](../reference/attributes/1-business.md#project_business_language_restricted_list) (never the primary language). Publish `naf`. NAF 5.4.0 and later keep the caller's language after a short or unclear phrase (to confirm) |
| No text is sent at all | [`project_attributes_setting_sms_send_information_enabled`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_send_information_enabled) is off (the agent then says it cannot text); test mode is on; no working SMS connector, or [`project_attributes_setting_sms_provider`](../reference/attributes/4-agent-behavior.md#project_attributes_setting_sms_provider) does not match it; the number does not support SMS | Read the setting and test mode. Check the SMS connector ([connector settings](../docs/08-connector-settings.md)) and that the number supports texts ([phone numbers](../docs/telephony/phone-numbers.md)). Agree with the owner before turning texts on |
| Texts are sent but never arrive (US) | The number is not registered for US A2P 10DLC. The text fails with Twilio error [30034](https://www.twilio.com/docs/api/errors/30034), or [30024](https://www.twilio.com/docs/api/errors/30024) while the registration is being set up; the agent may still say it sent the text | Look for the error in the message log (the text's delivery status). Whether US numbers bought through Newo text under Newo's own A2P 10DLC campaign, or each business registers its own, is **(to confirm)**: ask Newo with [draft-support-request](../skills/draft-support-request/SKILL.md) |
| The agent cannot check tables or book (no integration) | [`project_attributes_restaurant_googlemaps_reservation_url`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_googlemaps_reservation_url) is empty or not a valid Google reservation link | Paste the direct link from the restaurant's own Google listing and test again |
| Large groups are booked as regular tables, or small ones go to staff | [`project_attributes_restaurant_large_group_reservation_minimum_party_size`](../reference/attributes/industries/restaurant.md#project_attributes_restaurant_large_group_reservation_minimum_party_size) differs from the booking system | Set the same threshold as the booking system |

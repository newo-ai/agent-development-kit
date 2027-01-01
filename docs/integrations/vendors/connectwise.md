# ConnectWise PSA

## What it does for the agent

For an MSP (managed IT services provider) that runs ConnectWise PSA (Manage), the agent:

- identifies a caller by phone number and verifies them with their company's or site's postal code;
- tells a verified caller the status and latest public update of their own open tickets;
- logs a new support ticket after the caller approves its summary, or adds the report to a matching
  open ticket instead of creating a second one;
- logs a ticket for a caller whose number is unknown, for the company they name, without telling
  them anything about the company's tickets;
- optionally adds an internal call-summary note to the ticket, and hands the caller to the MSP's
  team by email.

Every caller-facing feature is off after installation; the assistant turns them on one by one.

> **Not released yet (2026-12-22).** The module is not in the Registry `production`, so step 1 of
> [Assistant does](#assistant-does-in-newo) fails until Newo publishes it. Ask Newo for the date
> before you promise this integration to a business.

## Newo side route

Route: (a) native connector `connectwise`, read with `get_integrations` (in the list, checked
2026-11-30), and (c) registry module `connectwise_integration` (Registry `production`), then (b)
its settings, read by name. The module also needs seven connectors of the native `program_timer`
integration (step 5 below).

How to read each route: [connect-integration, step 3](../../../skills/connect-integration/SKILL.md#3-read-the-live-newo-side).

## Before you start

- A ConnectWise PSA **cloud** tenant, and an administrator who can create API members.
- Contacts in ConnectWise with a phone number and a company. The company, or one of its sites, has a
  postal code: callers confirm their identity with it.
- A service board for the tickets the agent creates.
- An agent that already answers calls or chats (its Canvas receives the support scenarios).
- A test contact whose phone number and company postal code the partner knows, for the test.
- Region: available on Newo US; Newo EU (to confirm).

## Partner does in ConnectWise

1. **System** > **Members** > **API Members**: create an API member for Newo.
2. Give its security role these rights, each at level **All** ("My" is not enough: it hides
   other contacts' tickets):
   - **Companies** > **Company Maintenance**: Inquire;
   - **Companies** > **Contacts**: Inquire;
   - **Service Desk** > **Service Tickets**: Inquire and Add;
   - **System** > **Table Setup**: Inquire (boards, statuses, priorities and the change
     notifications Newo registers);
   - **Companies** > **Configurations**: Inquire, only if new tickets should name the caller's
     device. Never grant **Configuration Passwords**.
3. On the API member, **API Keys**: create a key pair. The private key is shown once; keep the
   window open until it is saved in Newo ([Assistant does](#assistant-does-in-newo), step 3).
4. Tell the assistant (none of these is a secret):
   - the **Company ID**: the company name entered on the ConnectWise login screen;
   - the login host: `na.myconnectwise.net`, `eu.myconnectwise.net` or `au.myconnectwise.net`;
   - the numeric **board ID** of the intake board;
   - the country code for phone numbers stored without one, for example `US`.

## Assistant does in Newo

Read the live values first ([Newo side route](#newo-side-route)). Each change gets a "yes" first.

1. Add the module: `create_project` with Idn `connectwise_integration`, then
   `activate_registry_module` with registry `production`, module `connectwise_integration`, no
   version (the project follows the module). Check with `search_customer_attributes` that the
   `connectwise_` settings now exist.
2. `create_connector`: integration `connectwise`, connector Idn `connectwise` exactly (the module
   looks for this name), with the settings `company_id`, `site_host`, `phone_region` and
   `intake_board_id` from the partner. The connector is created stopped; the other settings get
   their defaults when the keys are saved.
3. The partner opens that connector in the Newo portal (**Integrations**, ConnectWise, connector
   `connectwise`), pastes the public and the private key and saves. Never ask for the keys in the
   chat, and never pass them to `update_connector`: its arguments go through the conversation.
   On save Newo checks the keys and the API member's rights. If the save is refused, the message
   names the missing right, or says that ConnectWise rejected the Company ID or the keys: fix it
   in ConnectWise and save again.
4. `run_connector` for `connectwise`. If it answers that `public_key` is not provided, the keys
   were not saved: back to step 3. Check the status with `get_connectors` and `integration_idn`
   `connectwise`, without `connector_idn`: with it, the answer holds every setting.
5. `create_connector` and `run_connector` for each of these `program_timer` connectors. The module
   does not create them:

   | Connector | Needed for |
   |---|---|
   | `connectwise_sync_timer` | Synchronization (always) |
   | `connectwise_identity_timer` | Caller identification, and end-of-call cleanup |
   | `connectwise_ticket_timer` | Ticket lookup |
   | `connectwise_create_timer` | Ticket creation |
   | `connectwise_summary_timer` | Internal call summaries |
   | `connectwise_fallback_timer` | Handoff to the MSP team |
   | `connectwise_sms_timer` | Ticket SMS (keep off, see [Limits](#limits-and-known-issues)) |

6. Set `connectwise_setup_enabled` to `True` (`set_customer_attribute_value`), then run the module's
   setup with `activate_project_version` on its active version (the same as **Publish All**).
7. Wait for the first synchronization: it loads companies, sites, contacts and open tickets, and
   registers the change notifications. Read `connectwise_sync_state` with `get_customer_attribute`
   every few minutes. Ready: `state: done`, `ready: true`, `cache_ready: true`,
   `callbacks_ready: true`. `state: failed`: check the keys, the security role and the board ID with
   the partner, then see [Needs Newo](#needs-newo).
8. Optional: `connectwise_nightly_sync_enabled` to `True` for a full refresh every 24 hours.
9. Turn on the features in this order, one at a time, each after the one before passed its test
   ([Test](#test)). Run `activate_project_version` on the active version after each change.

   | Order | Setting | Turns on |
   |---|---|---|
   | 1 | `connectwise_identification_enabled` | Identification, postal code check, ticket status |
   | 2 | `connectwise_setup_scenarios` | The support scenarios on the agent's Canvas |
   | 3 | `connectwise_ticket_creation_enabled` | One caller-approved ticket per call |
   | 4 | `connectwise_call_summary_enabled` | One internal note after a verified call |
   | 5 | `connectwise_fallback_enabled` with `connectwise_fallback_mode` `email` and `connectwise_fallback_email` | Handoff to the MSP team by email |

   For the email handoff, also turn off the platform's own send-email tool, so the agent has one way
   to hand over.

## Test

Test mode first ([connect-integration, step 6](../../../skills/connect-integration/SKILL.md#6-test)).
Tickets are written into the partner's real ConnectWise: agree with the partner which board the test
tickets go to and who closes them.

With the test contact, by `send_message` (read the result with `search_conversations`):

1. Ask for the status of one of the contact's tickets. The agent asks for the phone number, then
   the postal code, and reads the status and the latest public update.
2. In a new conversation, give a wrong postal code twice. The agent stops and discloses nothing.
3. Ask about a ticket of another company. The agent says it cannot give details for that ticket.
4. With ticket creation on: report a new problem and approve the summary. Exactly one ticket
   appears on the intake board, and the agent quotes its number.
5. With summaries on: after the conversation ends, one internal note is added to that ticket. A
   chat ends when the caller says goodbye, or after about ten minutes of silence.
6. As an unknown caller: name a company that exists once in ConnectWise and give a name. The agent
   never reads or lists tickets; after approval, a ticket appears for that company without a
   contact.

Then close the test tickets in ConnectWise.

## Needs Newo

- A synchronization that failed is not restarted by publishing again. After the cause is fixed, ask
  Newo to restart it.
- Newo EU accounts (to confirm that the integration is available there).

## Limits and known issues

- One `connectwise` connector serves one ConnectWise tenant. For another MSP, use another Newo
  account; never point an existing connector at a different tenant.
- Keep **ticket SMS** (`connectwise_sms_enabled`) and **call transfer** (`connectwise_fallback_mode`
  `transfer`) off for now.
- The agent tells a caller what their agreement covers only after it has checked their email.
- Engineer visit booking and the support coverage check are experimental and off by default.
- The agent never says whether a ticket or company it refuses exists.

## Source

Newo module documentation for ConnectWise Integration, read 2026-12-18. Newo MCP tool names from
the Newo Customer MCP, read 2026-12-18. Rights from the integration's own connection
check, read 2026-12-21. Steps 1 to 7 of [Assistant does](#assistant-does-in-newo) were run on a
test account against a ConnectWise sandbox on 2026-12-18 and 2026-12-21: the first
synchronization finished in about two minutes. Step 8 and orders 1 to 4 of step 9 were run there
on 2026-12-21, with tests 1, 4 and 5 passing. The email handoff (order 5) and tests 2, 3 and 6
are not yet verified (to confirm).

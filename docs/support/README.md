# Reporting to Newo: bugs, requests, NAF change notices

One standard for every assistant and every partner, so Newo can act fast and learn from every
case.

## Where

As of November 2026:

- **Now:** Newo support at https://help.newo.ai (chat), or the partner's Newo contact. Copy the
  matching template below into the request.
- **By email:** `partner-support@newo.ai`. If the person's assistant is connected to their email
  (for example Gmail or Outlook), offer to write the request as a **draft** in their own mailbox,
  with the matching template below filled in. Never send it: the person reads the draft and sends
  it. No keys, passwords or callers' personal data in the email.
- **For public, non-confidential findings** about this knowledge base: an issue in this
  repository with the matching template (`newo feedback` in the Newo CLI fills it in). **Never** put account-specific details, personal data or
  secrets into a public issue.
- **(Planned)** A ticket tool for coding assistants, available through the Newo MCP server.
  Requests will then go straight into Newo's helpdesk.

## Bug report

```text
Type: Bug report
Account idn: C_XX_EXAMPLE
Channel: phone | chat | SMS | email | API | plugin
When (UTC): 2026-11-12 14:05 (local: 2026-11-12 09:05 EST)
IDs: session id, external_event_id, runtime context id, user persona id, agent persona id
Conversation link: the conversation in the Builder
Expected: ...
What happened: ...
Steps to reproduce: ...
Setup at the time: settings, connectors and versions then; anything changed since (no keys,
tokens or passwords)
Log evidence: counts and timestamps ("12 of 40 calls, 14:05-16:30 UTC"), not transcripts
Frequency: once | sometimes | always; against real traffic ("3 of 120 calls today")
What you checked: settings, logs (quote only the relevant lines, no personal data)
Ruled out: what it was not, and how you know (settings, account, the person's side)
Impact: how many calls or customers
Questions for support: the specific questions you need answered
```

## Operations request

For things only Newo can do:
- allowlist SIP/RTP IP addresses;
- a phone number in a country;
- changing the number of a live agent;
- porting a number;
- checking a SIP registration;
- enabling outbound calling or SMS ([outbound playbook](../../playbooks/outbound-agent.md)).

```text
Type: Operations request
Account idn: C_XX_EXAMPLE
Request: allowlist IPs | phone number | number change | porting | SIP registration check | enable outbound | other
Details:
  - IP allowlist: provider name, SIP signaling IPs, RTP IPs
  - Phone number: country, type (local/national/mobile/toll-free), area code, calls or calls+SMS, demo or production
  - Number change: old number, number wanted (as above), what still uses the old one, date and time window
  - Outbound: calling, SMS or both, expected volume (per day or month), start date
Deadline: ...
```

Documents for phone numbers are **not** attached here. Newo support replies with a secure way to
submit them.

## NAF change notice

File it as an issue in this repository with the "NAF change notice" template
(https://github.com/newo-ai/agent-development-kit/issues/new/choose), without customer names or
personal data. Send private details, such as the account id, through Newo support with the issue
number. The fields:

Required whenever you modify Newo Agent Framework (NAF) code for an account. See
[04-naf-change-policy.md](../04-naf-change-policy.md).

```text
Type: NAF change notice
Account idn: C_XX_EXAMPLE
Industry: ...
Automatic updates turned off: yes (date)
NAF release the change is based on: x.y.z
The case: what the business needed
Why settings, knowledge, conversation tools, scenarios or a separate project could not do it: ...
What changed: files/skills, and a short diff without customer data
How it was tested: ...
Could this help other businesses? all industries | this industry | probably only this business
```

**What happens next:** a Newo supervisor reviews every notice and answers in the ticket with one of
three decisions:
1. **It goes into NAF.** Move the account back to automatic updates when the release ships.
2. **It goes into the industry templates.** Same as above.
3. **Not planned for now.** Stay without automatic updates and migrate your change to new
   releases yourself.

## Learning (for this repository)

A case worth sharing with other assistants, without anything confidential: see
[learnings](../../learnings/README.md).

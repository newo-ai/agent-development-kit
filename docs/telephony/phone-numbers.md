# Getting a phone number

Every agent gets a number when it is created, in a country close to the business. This page is
for a number in another country, of another type, a second number, or a new number in place of
the old one.

**The agent creator can't give a non-US number.** It is the request to Newo below, never a
setting you change yourself.

## Ask the person first

- Country and type: local (city code), national, mobile or toll-free. For local numbers, the city
  or area code.
- Calls only, or also text messages. Not every number type supports SMS.
- Demo or trial, or real customers.
- Whether they would rather keep their own number. Forwarding or SIP needs no new number:
  [connect-existing-number.md](connect-existing-number.md).

## What Newo can provide (November 2026)

| Situation | What to expect |
|---|---|
| United States, Canada, United Kingdom, Netherlands, Australia | no documents needed. A US number is assigned when the agent is created; the others come through an operations request (to confirm) |
| Germany | mobile numbers (+49 15x/16x/17x) are available for demos and trials; SMS is not always available on them. Local (city) numbers need the business's documents (below) |
| Most of Europe and other regulated countries | the business's documents; the phone provider reviews them, from a few days to a few weeks |
| Some countries in Central Asia and the Caucasus | numbers from a local operator connected over SIP; delivery can take weeks; some local operators accept SIP only from inside the country |
| A country Newo cannot cover | keep the business's local number and connect it by [SIP](connect-existing-number.md#b-sip-registration) |

Known gap: an agent created for a business outside the US does not get a local number. Some
European businesses got a Netherlands number (to confirm which countries still do). Ask Newo
support for a local number if the business needs it.

## Documents for regulated countries

The exact list depends on the country and the number type. Typical:
- legal business name, registration number, website;
- business address. For **local** numbers this is often an address **inside the number's area
  code**; PO boxes are not accepted;
- name and email of an authorised representative;
- registration documents. In Germany, for example, a commercial register extract
  (Handelsregisterauszug) or a trade license (Gewerbeanmeldung);
- sometimes a signed letter of intent or authorisation, and a utility bill from the last three
  months.

Public example: [Twilio's requirements for Germany](https://www.twilio.com/en-us/guidelines/de/regulatory).

## Non-US numbers: what the partner prepares

Prepare this before you send the request, so Newo can start at once:
1. The answers from "Ask the person first": country, type, area code, calls or calls and SMS,
   demo or production.
2. Who owns the number: the business's legal name and its address. For a local number, check
   that the address is inside the area code.
3. Who will submit the documents: the business itself or the partner on its behalf. Ask the
   business to have the documents ready as files (the list above, or Newo's list for the
   country). Don't collect them yourself.
4. The go-live date. Put the request on the project plan as early as possible
   ([project plan](../../delivery/01-discover/templates/project-plan.md), row R1).

Lead time: from a few days to a few weeks, set by the phone provider's review of the documents
(to confirm per country). Countries with a local operator over SIP can take weeks. Until the
number arrives, test with the agent's first number or in the browser.

Documents by country:

| Country | Documents |
|---|---|
| Germany | the list above (register extract or trade licence; an address in the area code for a local number) |
| Canada, United Kingdom, Netherlands, Australia | none for the cases in the table above |
| Any other country | Newo sends the list for that country and number type with its reply (to confirm) |

## How to request it

1. **Never collect identity or company documents in a chat**, an issue or this repository. They
   are personal data.
2. Open an **operations request** ([support](../support/README.md#operations-request)) with:
   - account `idn`, country, number type, area code;
   - calls only, or calls and SMS;
   - demo or production.

   Newo support answers with a secure way to submit the documents **(planned: an upload page you
   can send the person to directly)**.
3. When the number is assigned, test it: a call to the number reaches the agent.
4. If this number replaces an existing one, follow
   [Change an agent's number](#change-an-agents-number). The old number stays on the account
   until Newo support removes it. An unused number may still be billed; ask Newo support.

## Change an agent's number

For example: a local number arrives in place of the first one, or the business wants another
area code. The agent keeps its settings; only the number it answers on changes.

1. **Write down both numbers** in E.164 format: the old AI phone number (read it from
   `project_representative_agent_voice_phone_number`) and the new one, once Newo gives it.
2. **Find everything that points to the old number:** the business's forwarding rule or PBX
   route ([connect-existing-number.md](connect-existing-number.md)), the website, Google Business
   Profile, printed material, and any other system that calls or texts the agent.
3. **Test before:** call the old number from another phone and check the agent answers, so you
   know the starting point.
4. **Ask Newo for the change** with an operations request (Request: number change): account
   `idn`, old number, new number or the number wanted, the date and time window, and whether the
   old number should stay for a while. Newo assigns the new number to the agent's voice connector
   and updates the agent's phone number setting (to confirm). Newo also says when the old number
   stops answering and when its billing stops (to confirm).
5. **Move the forwarding** in the agreed window: the business changes its forwarding rule or PBX
   route from the old AI number to the new one. The agent's side needs no change by the person.
6. **Test after:** call the business number and the new AI number from another phone. Both reach
   the agent. If the agent texts callers, send one test text from the new number. A new US number
   needs its own texting registration before it texts ([us-texting.md](us-texting.md)).
7. **Write down** for the person: what changed, when, and how to go back (forward to the old
   number again while it is still on the account).

| Who | Does |
|---|---|
| Partner | collects both numbers, opens the request, agrees the window, runs both tests |
| Newo | assigns the new number to the agent and removes the old one when asked (to confirm) |
| Business (or its IT, or carrier) | changes the forwarding or PBX route, updates its website and listings |

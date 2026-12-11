# Getting a phone number

Every agent gets a number when it is created, in a country close to the business. This page is
for a number in another country, of another type, a second number, or a new number in place of
the old one.

**United States, Canada, United Kingdom, Australia and the Netherlands:** no request needed. At
creation, the country comes from the agent creator; later, the person picks a number in the Newo
portal (**Get a new number**). **Any other country** is the request to Newo below.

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
| United States, Canada, United Kingdom, Netherlands, Australia | no documents needed. Self-service: at creation, or **Get a new number** in the portal ([change an agent's number](#change-an-agents-number)) |
| Germany | mobile numbers (+49 15x/16x/17x) are available for demos and trials; SMS is not always available on them. Local (city) numbers need the business's documents (below) |
| Most of Europe and other regulated countries | the business's documents; the phone provider reviews them, from a few days to a few weeks |
| Some countries in Central Asia and the Caucasus | numbers from a local operator connected over SIP; delivery can take weeks; some local operators accept SIP only from inside the country |
| A country Newo cannot cover | keep the business's local number and connect it by [SIP](connect-existing-number.md#b-sip-registration) |

Known gap: an agent created for a business outside these five countries may get another country's
number. Some European businesses got a Netherlands number (to confirm which countries still do). If
the business needs a local number, request it ([below](#how-to-request-it)).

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

For any other country, and for a number type the portal doesn't offer:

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
   [Change an agent's number](#change-an-agents-number). An unused number may still be billed; ask
   Newo support.

## Change an agent's number

For example: a local number arrives in place of the first one, or the business wants another
area code. The agent keeps its settings; only the number it answers on changes.

> **Warning: the old number is released immediately.** A self-service change in the portal buys the
> new number and gives up the old one in the same step, so there is no way back to it. Callers who
> still reach the old number are lost. Before the change, point the business number's forwarding,
> and anything else that uses the old number, to the new number **first**. The portal can't give you
> the new number in advance, so if anything uses the old one, take
> [B](#b-ask-newo-a-live-agent-or-a-number-newo-set-up).

**Before either way:**

1. **Write down the old AI phone number** in E.164 format (read it from
   `project_representative_agent_voice_phone_number`).
2. **Find everything that points to it:** the business's forwarding rule or PBX route
   ([connect-existing-number.md](connect-existing-number.md)), the website, Google Business
   Profile, printed material, and any other system that calls or texts the agent.
3. **Pick the way.** Nothing points to the old number, and the agent isn't live: A. Anything does:
   B.

### A. In the portal: an agent that isn't live yet

Only when nothing forwards to the agent. The portal refuses the change while forwarding is live,
and for a number that Newo support connected by hand: use B for those.

1. Say what will happen, and wait for a "yes" to this exact change: the old number is gone for
   good.
2. The person opens **Get a new number** in the Newo portal and picks the country (US, Canada, UK,
   Australia or the Netherlands). The portal buys the number, connects it to the agent, releases
   the old number and publishes the agent again.
3. Read the new number from `project_representative_agent_voice_phone_number` and
   [test it](#after-the-change).

### B. Ask Newo: a live agent, or a number Newo set up

1. **Test before:** call the old number from another phone and check the agent answers, so you
   know the starting point.
2. **Ask Newo for the change** with an operations request (Request: number change): account `idn`,
   old number, the number wanted, and the date and time window. Ask for **the new number first, with
   the old one kept until the forwarding has moved** (to confirm: whether Newo can keep both, and
   when the old number's billing stops).
3. **Move the forwarding first:** once the new number answers, the business points its forwarding
   rule or PBX route to it, in the agreed window. Change everything else you found too.
4. **Then** tell Newo that the old number can go.

### After the change

1. Call the business number and the new AI number from another phone. Both reach the agent.
2. If the agent texts callers, send one test text from the new number
   ([us-texting.md](us-texting.md) for a US number).
3. **Write down** for the person what changed and when. Going back is possible only in B, while the
   old number is still on the account: forward to it again.

| Who | Does |
|---|---|
| Partner | lists what uses the old number, picks the way, agrees the window, runs the tests |
| The portal (A) or Newo (B) | connects the new number to the agent and releases the old one |
| Business (or its IT, or carrier) | changes the forwarding or PBX route, updates its website and listings |

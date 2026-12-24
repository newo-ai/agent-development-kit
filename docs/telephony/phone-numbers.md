# Getting a phone number

Every agent gets a number when it is created, in a country close to the business. This page is
for a number in another country, of another type, a second number, or a new number in place of
the old one.

**United States, Canada, United Kingdom, Australia and the Netherlands:** no request needed. At
creation, the country comes from the agent creator; later, the person picks a number in the Newo
portal ([Change an agent's number](#change-an-agents-number)), which **releases the old one**. **Any other
country** is the request to Newo below.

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
| United States, Canada, United Kingdom, Netherlands, Australia | self-service, no documents |
| Germany | for demos and trials, Newo may have a mobile number (+49 15x/16x/17x) ready; SMS is not always available on it. A number for the business itself, mobile or local, needs its documents (below); a local one also an address in the area code |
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

## What the partner prepares for a request

So that Newo can start at once:
1. The answers from "Ask the person first".
2. Who owns the number: the business's legal name and address. For a local number, check that the
   address is inside the area code.
3. Who submits the documents, the business or the partner for it. Ask the business to have them ready
   as files; don't collect them yourself. Newo sends the list for the country with its reply
   (to confirm).
4. The go-live date. Put the request on the project plan as early as possible
   ([project plan](../../delivery/01-discover/templates/project-plan.md), row R1): the review takes from
   a few days to a few weeks, a local operator over SIP can take longer.

Until the number arrives, test with the agent's first number or in the browser.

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

For example: a local number arrives in place of the first one, or the business wants another area code.
The agent keeps its settings; only the number it answers on changes.

> **Warning: in the portal, the old number is released immediately.** The portal buys the new number and
> gives up the old one in the same step. You can't get the old one back, you don't know the new one
> beforehand, and callers who still use the old one are lost.

**First, find everything that uses the old number** (`project_representative_agent_voice_phone_number`):
the business's forwarding rule or PBX route ([connect-existing-number.md](connect-existing-number.md)), the
website, Google Business Profile, printed material, and other systems that call or text the agent.

- **Nothing uses it, and the agent isn't live:** A.
- **Anything uses it, or Newo support connected the number:** B. The portal refuses these changes while
  forwarding is live.

### A. In the portal: an agent that isn't live yet

1. Say what will happen: "The old number <number> is gone for good, and the agent gets a new one. Yes?"
   Wait for the "yes".
2. The person does it: Newo portal, **Configuration → Overview → My agent**, **Change** next to the phone
   number, and picks the country (US, Canada, UK, Australia or the Netherlands). The portal buys the
   number, connects it, releases the old one and publishes the agent again.
3. Read the new number from `project_representative_agent_voice_phone_number` and
   [test it](#after-the-change).

### B. Ask Newo: a live agent, or a number Newo set up

1. **Test before:** call the old number from another phone, so you know the starting point.
2. **Ask Newo** with an operations request (`Request: number change`): account `idn`, old number, the
   number wanted, the date and time window. Ask for **the new number first, with the old one kept until
   everything has moved** (to confirm: whether Newo can keep both, and when the old number's billing
   stops). If Newo can't keep both, agree on a window with the business, and move the forwarding in the
   same minutes.
3. **Test the new number** with a call. Then the business points its forwarding or PBX route to it, in
   the agreed window, and everything else you found.
4. **Test through the business number.** Only then tell Newo that the old number can go.

### After the change

1. Call the new number, and the business number if it forwards. Both reach the agent.
2. If the agent texts callers from a US number, repeat the
   [texting check](us-texting.md#check-it-before-launch): the new number's registration starts again.
3. **Write down** for the person what changed and when. Going back is possible only in B, while the old
   number is still on the account: forward to it again.

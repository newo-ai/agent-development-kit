# A local number outside the five countries

### 6.8 A phone number outside the countries issued at creation
At creation the platform gives the agent a number in one of five countries: the United States, Canada, the United Kingdom, Australia or the Netherlands (any other European country gets a Dutch number). A local number in any other country (Germany, Spain and the rest) is a **special request** to Newo telephony: it is bought by hand, in some countries only after the business's documents are approved. **(live, 18.12.2026; buying numbers in EU countries out of the box is planned, no date yet)**
**Before creation**, when the country from §4.1 is not one of the five, say so and ask once, in the user's language:
> "At creation your agent gets a number in <the nearest of the five, e.g. the Netherlands>. A local number in <country> needs a special request: it takes <the time from the table>, and Newo confirms the monthly price with the request. We can finish creating the agent now and request the number afterwards. OK?"
Take the time from the table. For a country not in the table, say "from a few hours to two weeks". Never name a price or a date Newo has not confirmed for this request.
| Country | Time |
|---|---|
| Germany | a few hours to 1 day |
| Spain | a few hours |
| Other countries (for example Lithuania, Georgia, the United Arab Emirates, Uzbekistan) | 3 days to 2 weeks |
**After creation** (after §6.2), come back to the number before the hand-over:
1. Ask whether they want to request the local number now. If not, write it into the open questions of `build-notes.md`.
2. If yes: the number is paid, so ask the user to add a payment method to the new agent in the Newo portal (portal.newo.ai, the agent, Billing). Wait until they confirm it is added. Never take card details in the chat.
3. Draft the request to Newo support (ADK skill `draft-support-request`) and show it to the user before it is sent. It names: the agent IDN, the business name, the country, the city or area code they want, voice and SMS or voice only, inbound only or outbound too, and the documents for that country (below). The documents go to Newo through the support channel, never into the chat with you.
4. When Newo assigns the number: read it from the `newo_voice` connector, write it into the notes and the sheet header (row 3), check that the business country and the phone settings agree (harness check B), and make one test call to the new number.
Documents for a local number. Newo telephony confirms the current list for the country with the request:
- **Germany**: business name; business registration number; website; business address; first name, last name and e-mail of the authorized representative; trade license; Handelsregisterauszug (extract from the commercial register). For a demo Newo may assign a number without them; a number for live calls needs the business's own documents.
- **Spain**: the business's documents only if Newo asks for them **(to confirm)**.
- **United Arab Emirates**: trade license; Emirates ID or passport; expected traffic (calls a month); contact person (full name, phone, e-mail); proof of address, for example a utility bill.
- **Georgia and some other countries**: the documents may be needed again for every number.

---
Where the § references lead (open one only when the step needs it):
- §4.1: `../../nfb-design/references/interview.md`
- §6.2: `create.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AO: `checks-from-runs.md`

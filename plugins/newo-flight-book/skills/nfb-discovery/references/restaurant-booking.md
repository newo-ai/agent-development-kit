# Restaurants and bars: how do guests book a table?

For every business that takes table reservations. **Look first, then ask one question.** The answer decides what the first launch does; keys and passwords are not needed for it.

## 1. Look, before you ask
Open the restaurant's Google Maps page and look for the button **"Reserve a table"**. Read who stands behind it, and look for a booking page on the website.

- **A booking provider is named** (for example SevenRooms or OpenTable): guests see free times there and book at once.
- **No provider is named, and the page says that Google will contact the restaurant for the guest:** this is a request, not a booking. Treat it as "no button".

You cannot open the page, or it shows different things on two tries: say so and ask the user what the button opens.

## 2. Ask one question, with what you found
> "On Google Maps I see the button 'Reserve a table', and it opens <provider>. Which booking system do you use for tables?" *(buttons: SevenRooms · OpenTable · another one · none, we take reservations ourselves)*

Several restaurants: ask for each one, they often differ. Write the answer into the Requirements tab, one row for each restaurant, and the names of the systems into `build-notes.md`.

## 3. What the first launch does
| Found | Phase 1, the first launch | Phase 2, after it |
|---|---|---|
| **The button, with a provider** | the agent checks free times and books on that page itself, tells the outcome on the line and by text; a guest cancels or moves the table with one text. Nothing is needed from the owner: a ready connection, `restaurant-booking-ways`, first on its simulator | a direct connection, so that the agent also finds, moves and cancels tables that it did not book itself |
| No button with a provider, or the agent cannot read the page, but there is a booking page | the agent texts the link to the page; the guest books there, and the agent stays on the line | a direct connection |
| **SevenRooms, and the owner can get an access** | the agent finds, books, moves and cancels itself: a ready connection, first on its simulator (`../../nfb-auto/SKILL.md`, "The simulator first"; `tools/samples.py connections` shows what is ready and what is proven) | |
| Neither | the agent takes a request and passes it to the team; it never says that the table is booked | a booking page or a direct connection |

- **Phase 1 needs no access from the owner,** except in the row with the ready connection: there ask for it when the agent works on the simulator, not before, and never in the chat. Otherwise do not ask for keys, passwords or a contract with the vendor now, and do not let the launch wait for them.
- **The automatic way decides this alone** (`../../nfb-auto/SKILL.md`): the question of part 2 is asked only when neither Google Maps nor the website names the system.
- **What stays with the team in phase 1:** finding, moving and cancelling a reservation. The agent says so first, then takes the message or sends the link where the guest can do it. A time that needs a card is finished by the guest on the page. Tell the user before they agree to phase 1.
- **When the booking fails one day,** the agent has the next way by itself: the link, the team, a message. One setting switches the way, without a new install (`tools/library/connections/restaurant-booking-ways/README.md`).
- **The base:** `table_booking` in `contract/requirements.json` is `page` for the button with a provider, `system` when the agent has an access to the booking system, `link` when it only texts a page; `tools/samples.py pick` then names the sample with its dialogs and contract (`../../nfb-harness/references/samples.md`).
- More dialogs: `../../nfb-sample-dialogs/references/templates-restaurant.md`; when the agent books itself, `../../nfb-sample-dialogs/references/templates-restaurant-booking.md`.
- The owner wants it another way than these dialogs: `../../nfb-design/references/standard-first.md`.

## 4. How phase 2 opens
> "Do you want the agent to work directly in your booking system? Then it can also find, move and cancel reservations."

Only after a "yes" ask for access. The owner asks the vendor two things: does our plan include a connection for a partner, and who switches it on? With OpenTable ask which plan the restaurant has: to our knowledge the direct connection needs Core or Pro **(to confirm with OpenTable)**. Plans and steps change: read the vendor's current page before you name a plan, and never promise the connection before the vendor has confirmed it. Keys are entered by the owner in the settings, never in the chat.

## 5. Testing
**No real test booking without the owner's "yes" for that one booking**, with the day, the time and the name; cancel it right after the test and tell the owner. A real table held by a test is lost to a guest.

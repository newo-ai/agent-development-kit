# Booking ways of a restaurant

A project of its own for the Newo platform. It answers the sample `restaurant/tables-with-fallbacks`: free tables, book, find, cancel, change. Where the table is booked is **one setting**, read at every question, so a switch works from the next question on, without a new install. The contract does not change.

`project_attributes_setting_booking_path`

| Value | Free tables | The booking |
|---|---|---|
| `google_maps` (a new agent starts here) | the restaurant's reservation page on Google | on the page, when the time needs no card; otherwise the link by text |
| `system` | the booking system, by Newo's OpenTable connector | there, also find, change and cancel |
| `link` | the guest sees them on the page | the agent texts the link and helps to finish it |
| `transfer` | the team knows them | the call goes to the restaurant; closed: a message |
| `message` | nobody checks them | the manager gets the wish and calls back; not a reservation yet |

`google_maps` steps down by itself to the link when the page does not answer or wants a card. The link goes on to the team or to a message when the guest cannot use it.

**What the guest hears:** the page needs about half a minute. The agent keeps them company, one short question at a time, and says the outcome on the line. After 40 seconds nobody has to wait any more: the outcome comes as a text that begins with `BOOKED:`, `NOT BOOKED! ACTION NEEDED!` or `NOT CONFIRMED! ACTION NEEDED!`. An unclear outcome is never booked a second time: the team checks it.

## What you need

The link of the reservation page. Open the restaurant on Google Maps, press "Reserve a table": the address is `https://www.google.com/maps/reserve/v/dine/c/...`. No access, no key, no contract with the provider. The page names no provider and says that Google will contact the restaurant: that is a request, not a booking; take `link` with the restaurant's own page, or `message`.

## Install it (the steps of `mock-project.md`, "Step 5.1", with these names)

1. `python3 samples.py connect restaurant-booking-ways --dir <project folder>` writes `connection/restaurant-booking-ways.zip` and adds the settings to `contract/settings.json`. Fill in what stands in `<...>`.
2. **One connector before the import:** the project listens to `reservation` of the integration `restaurant`. `newo_request` `GET /api/v1/integrations` for the id of `restaurant`, then `POST /api/v1/integrations/{id}/connectors` with `{"title": "reservation", "connector_idn": "reservation", "integration_idn": "restaurant", "settings": []}`. It stays empty until the way `system` is used. The other connectors it needs (`magic_browser_connector`, `http_connector`, `notification_timer`) are on every new agent; look that they are `running`.
3. The empty project `BackendMock`, the import of the ZIP, the publication and the link. The names of its events (`backend_mock_...`) are the ones the contract calls: keep them. Never into `naf`.
4. The settings `google_booking_mode`, `google_booking_simulator`, `project_attributes_setting_booking_path`, `..._booking_email` and `..._googlemaps_reservation_url` do not exist on a new agent: create each once (`build.py layer` lists them), group `Module - Booking ways`.
5. **After every install look at `project_attributes_setting_calendar_injection_is_enabled`:** an install can switch it off. It has to be `True`, or the agent counts the days itself.
6. Prove it by chat before the first call: a free table, a booking, and in a new conversation with the same phone number the cancellation. Then `google_booking_simulator` = `slow`, `refused` and `unclear`, one chat each, and back to `booked`.

## The simulator

`google_booking_mode` = `simulator`. The free times are the real ones of the page: reading them changes nothing at the restaurant. **Only the booking is pretended:** nothing is sent, and the text stays inside the platform.

| `google_booking_simulator` | The answer |
|---|---|
| `booked` (also empty) | booked after 24 seconds |
| `slow` | booked after 60 seconds: the agent has let the guest go before |
| `refused` | refused after 24 seconds, with the link |
| `unclear` | nobody knows, after 24 seconds: the team checks it |

A pretended table has no page of its own. It counts as cancelled as soon as the agent has "texted" its link and looks again.

## The real page

1. `project_attributes_setting_booking_email`: a mailbox that the restaurant chose. The page sends its mails there; the agent adds the guest's digits to the name before the @, a new one for every booking. A domain that accepts every name: `bookings@...`. A usual mailbox: with a plus at the end of the name, `bookings+@...`. Ask for it, never invent one. Without it nothing is booked in the mode `live`: the guest gets the link.
2. With the user's "yes" for it: `google_booking_mode` = `live` and **one** booking: two guests, a quiet weekday at least two weeks ahead, a time without a card, the user's own phone. The user cancels it with the link of the text, and the agent looks again. The cancellation fails: tell the user the day, the time and the name at once.
3. Back to `simulator` until the user decides to go live. Test calls never run in `live`.

**The way `system`:** the connector `reservation` gets the access of the restaurant's OpenTable, typed in by the owner. There is no simulator for it: a booking there is real from the first one.

## What it cannot do yet

- On the way `google_maps` the agent knows only the tables that it booked itself, for the phone they were booked with. Every other reservation goes to the team.
- The page takes up to ten guests. A larger limit for large parties than 11 needs the way `system`.
- The texts with the outcome are in English.
- No choice of a seating area; a time that is free only outdoors is named so.
- For calls. A web chat needs its own dialogs first.

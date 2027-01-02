# SevenRooms

A project of its own for the Newo platform. It answers the requests of the sample `restaurant/tables-in-system`, either from a **simulator** (a reservation book inside the agent, nothing leaves the platform) or from the venue's own **SevenRooms**. The contract of the agent is the same for both: only `sevenrooms_mode` changes.

| The agent asks | What the venue does | Simulator | Real system |
|---|---|---|---|
| `get_available_slots` | free times by seating area | proven | the requests of Newo's SevenRooms integration |
| `book_slot` | a reservation with the guest's wishes | proven | the requests of Newo's SevenRooms integration |
| `get_patient_record` | the guest's reservations: by phone, else by name, day and the last four digits | proven by phone; in a chat always by name, day and digits, not yet played | not yet proven |
| `reschedule_booking` | the same reservation moves, in its own seating area | proven | not yet proven |
| `contract_cancel_booking` | the reservation is cancelled | proven | not yet proven |

Say "not yet proven" to the user until their own test reservation has gone through all five. The project never speaks; every request ends in an answer, a refusal too.

## Install it (the steps of `mock-project.md`, "Step 5.1", with these names)

1. `python3 samples.py connect sevenrooms --dir <project folder>` writes `connection/sevenrooms.zip` and `connection/connection.json`, and adds the settings to `contract/settings.json`. Fill in what stands in `<...>`: the seating areas and the first and last seating, all from the website. From how many guests a party is large comes from `nouns.large_party_from` of the layer: `build.py layer` writes it into both settings that need it. The number changes later: change it in the layer, build again, and write the layer and these settings together.
2. Two connectors of the integration `http`, `sevenrooms_connector` and `sevenrooms_token_connector`, **before** the import: the project listens to both. `newo_request` `GET /api/v1/integrations` for the id of `http`, then `POST /api/v1/integrations/{id}/connectors` with `{"title": "sevenrooms_connector", "connector_idn": "sevenrooms_connector", "integration_idn": "http", "settings": []}`, and the same for the second. Status not `running`: `POST /api/v1/integrations/connectors/{connector id}/run`.
3. The empty project `sevenrooms`, the import of the ZIP, the publication and the link. Never into `naf`.
4. The settings `sevenrooms_...` do not exist on a new agent: create each once (`build.py layer` lists them), group `Module - SevenRooms`. Create the four fields of the owner too: the address, and the client ID and the secret empty.
5. Prove the simulator by chat before the first call: book, then in a new conversation with the same phone number find, move and cancel. The log of `SevenroomsAgent` shows each request.

## The simulator

It holds one book for all callers of the agent. Its settings, each created once when you need it; after a test set them back:

| Setting `sevenrooms_sim_...` | Without it | What it does |
|---|---|---|
| `areas` | `Indoor,Patio` | the seating areas |
| `first_seating`, `last_seating` | `11:30`, `20:30` | the bookable times of every day |
| `step_minutes`, `lead_minutes` | `15`, `30` | the distance of two times; the earliest time from now |
| `max_party` | `10` | the largest party |
| `busy` | `fri,sat 18:30-19:15 Indoor` | full times; several rules with `;`, without an area for all areas |
| `closed` | | days without a table, `2027-12-25,2028-01-01` |
| `cancel_cutoff_hours`, `move_cutoff_hours` | `0` | closer to the time than this, the request is refused |
| `fail` | | `availability`, `book` or `lookup`: this request fails, to hear what the agent says then |

## The real system

1. The owner gets a client ID, a client secret and a venue ID from their SevenRooms representative, **for this agent alone**: another system may already use the old ones.
2. The owner types them into the Newo portal, settings, group `Module - SevenRooms`. Never in the chat, a file, a log or the Flight Book, and you do not read them back: ask whether they are saved.
3. With the user's "yes" for it: `sevenrooms_mode` = `live`, and one real reservation goes through everything: free tables, book, find, move, cancel. Two guests, a quiet weekday at least two weeks ahead, a time without a card, the name `Test Newo`, the user's own phone. Look at each answer in the log, and ask the user to look into SevenRooms. It is cancelled at once; the cancel fails: tell the user the day, the time and the name immediately, so that they cancel it themselves.
4. `sevenrooms_mode` back to `simulator` until the user decides to go live. Test calls never run in `live`.

Not supported: tables that need a card, and several venues in one agent. A text to the guest after a move or a cancellation: `sevenrooms_send_reschedule_sms`, `sevenrooms_send_cancellation_sms`, only when the agent has a number for texts.

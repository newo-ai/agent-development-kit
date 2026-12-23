# Dolphin (through Kolla)

Dolphin connects through Kolla: a Kolla connector on the practice's computer reads the PMS. All
steps are on the [Kolla page](kolla.md); this page lists what is different.

**Health data.** Apply [Health data](../README.md#health-data) before you connect.

## What it does for the agent

Checks free slots, books new and existing patients, cancels, and finds the patient by the
caller's phone number, in the practice's Dolphin schedule.

## Newo side route

Route: Through Kolla: (c) registry module `kolla_integration` (Registry `production`), then (b) its
settings, read by name, with `kolla_connector_id` = `dolphin`. Not in the `get_integrations` list
(checked 2026-11-30).

How to read each route: [connect-integration, step 3](../../../skills/connect-integration/SKILL.md#3-read-the-live-newo-side).

## Before you start

- Dolphin (an orthodontic PMS), **on-premises** only. A cloud-only PMS cannot be reached.
- Everything in [Kolla, "Before you start"](kolla.md#before-you-start).
- Plans and versions: not stated (to confirm).

## Partner does in Dolphin

Nothing in Dolphin itself beyond the on-premises check. The partner does the Kolla steps:
[Kolla, "Partner does in Kolla"](kolla.md#partner-does-in-kolla), choosing the Dolphin connector.
The practice's administrator installs the Kolla connector on the computer where Dolphin runs.

## Assistant does in Newo

As on the [Kolla page](kolla.md#assistant-does-in-newo), with `kolla_connector_id` = `dolphin`.
Read the live values first ([Newo side route](#newo-side-route)).
Orthodontic scheduling often uses chairs or columns instead of rooms: agree with the practice
which provider and which operatory the agent books by default.

## Test

As on the [Kolla page](kolla.md#test): slots, a booking in Dolphin tagged "(NP)", a cancellation.

## Needs Newo

None stated in the article.

## Limits and known issues

- No reschedule: cancel and book again.
- Cloud-only editions are not reachable.

## Source

https://help.newo.ai/en/articles/15825117-dolphin-integration, read 2026-11-25.

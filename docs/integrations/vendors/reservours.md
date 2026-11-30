# Reservours (through Mozrest)

Reservours connects through [Mozrest](mozrest.md). There are no Reservours-specific settings.

## What it does for the agent

Checks availability, books and cancels in Reservours.

## Newo side route

Route: As [Mozrest](mozrest.md#newo-side-route): (a) native connector `mozrest` and (c) registry
module `mozrest_integration`.

How to read each route: [connect-integration, step 3](../../../skills/connect-integration/SKILL.md#3-read-the-live-newo-side).

## Before you start

- Everything in [Mozrest, "Before you start"](mozrest.md#before-you-start).
- The restaurant's Reservours account is connected to Mozrest, with its areas.

## Partner does in Reservours

Check in Mozrest that the restaurant's reservation system is Reservours. Nothing else in
Reservours itself.

## Assistant does in Newo

As on the [Mozrest page](mozrest.md#assistant-does-in-newo).

## Test

As on the [Mozrest page](mozrest.md#test).

## Needs Newo

As on the [Mozrest page](mozrest.md#needs-newo).

## Limits and known issues

No reschedule: cancel and book again. Other limits as for Mozrest.

## Source

https://help.newo.ai/en/articles/15825122-reservours-integration, read 2026-11-25.

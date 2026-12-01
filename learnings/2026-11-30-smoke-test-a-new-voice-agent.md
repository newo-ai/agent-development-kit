---
title: Smoke test a new voice agent from an empty account
date: 2026-11-30
tags: [industry/beauty, topic/testing, topic/telephony, topic/configuration]
status: solved
verified: Newo CLI readbacks, sandbox chats, mock state checks, and an Assessor call and retest
---

## Situation

A fictional salon needed an English chat and phone agent. The test started on a dedicated empty
account. The team tested business facts and booking behavior without an external calendar.

## What we tried

- Installed General and configured the salon. Four fresh sandbox chats returned the expected
  hours and service durations.
- Created, moved and cancelled a fictional appointment through a mock calendar. A fresh read
  confirmed the state after each operation. No active record remained after cancellation.
- Checked Assessor readiness. Its client and server connectors ran before the agent had a phone
  destination. A later read confirmed the assigned number and completed account initialization.
- Matched a Builder compatibility publish 404 to `default_project`. The V2 project list showed
  the project, and the version and customer-link reads returned no entries. The `naf` project
  had an active link and took the test call.
- The first call stated both facts correctly. An all-steps rule failed because the agent answered
  before acknowledging the question separately. The call also exposed missing names in the
  opening. After a Vibe change to the agent name and greeting, a fresh read showed the rebuilt
  greeting and confirmed the test settings.

## Result

The retest passed the recording notice, both names and both spoken facts. It received grade A.
The caller had to repeat the question once. The report retains this finding and the first result.
The calendar exercise verified the mock only.

In a separate read-only check, the builder matched a restaurant's needs to `tableo_integration`
in the live registry and confirmed availability and booking support in the documentation. The
check covered module selection.

## Advice for the next assistant

- Check the active V2 project and the voice destination before you retry a publication or a call.
  See [Finish the configuration](../playbooks/finish-configuration.md#if-v2-publish-all-reports-404)
  and [Voice readiness](../docs/testing/voice-tests.md#check-readiness-before-an-automated-call).
- Set the required call checks before grading the result. Keep the baseline and the retest.
  See [Grade the required behavior](../docs/testing/voice-tests.md#grade-the-required-behavior).
- Confirm the module's full ID and operations, then prove each write in its test destination.
  See [Connect external systems](../playbooks/connect-external-systems.md#look-for-a-ready-made-integration).

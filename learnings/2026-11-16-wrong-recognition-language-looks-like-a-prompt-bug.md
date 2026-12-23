---
title: A German voice agent "invented" names and dates; the recognizer was on automatic language
date: 2026-11-16
tags: [topic/debugging, topic/configuration, topic/telephony]
status: partly solved
verified: settings and both voice connectors read, two calls read, the logs searched for the text sent to the model; the fix was recommended, its result is not known
---

## Situation

A business in Germany with a German voice agent on the phone: voice-to-voice with Gemini 2.5 native
audio, native voice tools off, `v2v_mode_user_stt` = `elevenlabs`. The owner reported invented names
and dates, a question in English in the middle of a German call, and reports with missing details.
The team added rules to the speaking style, called again, and could not tell whether they had helped.

## What we tried

1. **A wrong turn.** The speaking style held the new rules, the connector's
   `genai_v2v_initial_system_instruction` did not. We nearly concluded that the change had not
   arrived and that a publish was needed. The logs showed the new text in `update_session`, in the
   later of the two calls. The connector holds only a copy from the last setup. The earlier call, the
   one the team had judged, was made before the rules existed.
2. **A publish would have done harm.** `naf` followed Newo's updates (`is_auto_update_enabled: true`);
   publishing a private copy would have ended that.
3. **The cause.** The caller's German was written down phonetically in Cyrillic letters, and some
   turns as Dutch or English. `elevenlabs_stt_language_code` was `auto`. Names, dates and report
   fields were taken from that text. The agent's secondary languages included one that the wrong text
   looked like, so the rule "switch to the caller's language" fired on noise.
4. **Two separate causes.** The report type listed only three fields. The English question came from
   a platform text, which is a fix for Newo.

## Result

Recommended, in this order: set the recognition language on both voice connectors; keep only the
secondary languages the business serves; add the missing report fields. Not known: how the calls
went after that.

## Advice for the next assistant

- Read the caller's lines before any setting. If they are in a language nobody spoke, no prompt
  change will help ([docs/08, section 8](../docs/08-connector-settings.md#8-which-language-the-recognizer-listens-for)).
- "Saved" is not "used", and the prompt on the connector proves neither
  ([Prove a change is live](../playbooks/improve-and-fix.md#prove-a-change-is-live)).
- "We applied it and it is still broken": ask first which call they judged.

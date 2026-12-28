---
title: British accent drifts on Gemini 3.8 Live; fix with a short accent-first style
date: 2026-12-04
tags: [industry/b2b-software, integration/newo_voice, topic/configuration, topic/telephony]
status: partly solved
verified: settings read back on both voice connectors; not yet verified on live calls
---

## Situation

A B2B software company in the UK wanted an agent that speaks British English on phone and web
calls. The customer reported that the accent did not hold during calls. The team guessed, without
proof, that it drifted most after tool calls.

Setup: NAF 5.4.0, Flow Designer V2, Gemini voice-to-voice (`genai_v2v_model` =
`gemini-3.8-live`), voice Callirrhoe, `genai_v2v_temperature` = `0.9`, native voice tools on.

The accent was asked for only in `project_representative_agent_voice_speaking_style`. That text was
2,804 characters long. Only its first sentences were about the accent; about half was about
acknowledgement phrases and tool behaviour. It also asked for a "mild Scottish" accent and named
"American" twice.

## What we tried

1. **The long speaking style** did not hold the accent. The attribute's own accent example is one
   line ("You speak with Australian accent.").
2. **Switching to Gemini 2.5 native audio** did not stick. With
   `project_attributes_private_feature_flag_v2v_native_tools` = `True`, NAF moves
   `gemini-live-2.5-flash-native-audio` to `gemini-3.8-live` (and back with the flag off): those
   two are its Gemini Live defaults (NAF skill `set_genai_v2v_model_for_native`). It keeps any
   other model
   ([docs/08, section 5](../docs/08-connector-settings.md#5-settings-that-naf-writes-back)).
3. **Applied on a test copy of the agent:**
   - Kept `gemini-3.8-live`.
   - Voice `Male Iapetus - Clear`, set in
     `project_attributes_setting_voice_integration_service_voice_to_voice_provider_genai_voice`.
     NAF copied it to `genai_v2v_voice` on both voice connectors.
   - `genai_v2v_temperature` = `0.6` on `newo_voice_connector` and `newo_voice_connector_web`.
   - Speaking style cut from 2,804 to 685 characters. It starts with the line Google suggests for
     British English:

     ```txt
     SPEAK EXCLUSIVELY IN NATURAL BRITISH ENGLISH (Received Pronunciation / Southern England accent). Maintain British pronunciation, vocabulary and intonation across every turn, from greeting to goodbye, including after tool results or a topic change. Use British words and formats (mobile, postcode, 4 December, £).
     ```

     The rest of the 685 characters still held tone rules and a few short acknowledgement and
     tool rules. docs/03 now advises leaving those out entirely.
4. The new speaking style reached the connectors' `genai_v2v_initial_system_instruction` only
   after a full NAF setup. In this case a registry re-link (a force update) started it. **Don't copy
   that:** without a pinned version it pulls the latest NAF release. How to start a setup:
   [docs/03](../docs/03-configure-and-customize.md#accent-and-voice).

## Result

Model, voice, temperature and the new style in the connector prompt were read back on both voice
connectors. **Not yet verified on live calls** (to confirm): whether the accent now holds.

## Advice for the next assistant

- Put the accent in the first line of the speaking style and keep the whole style under about 700
  characters. Move acknowledgement and tool rules out of it.
- Ask for a standard accent (Received Pronunciation), not a regional one the model may not know
  (Scottish).
- Before changing the Gemini model on NAF 5.x, read the native voice tools flag: NAF switches only
  between its two Gemini Live defaults and keeps any other model.
- With native voice tools on, as here: after changing the speaking style, run a full NAF setup (usually a publish), then read the
  connector's initial instruction, not only the
  attribute. Then test with a call that includes a tool call.

Guidance: [docs/03, "Accent and voice"](../docs/03-configure-and-customize.md#accent-and-voice).

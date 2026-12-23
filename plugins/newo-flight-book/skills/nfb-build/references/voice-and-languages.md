# Voice standard, languages and dialects

> **Pack note** (C18): §0.4 says never to send the user to the portal. For the languages there is one exception, in "From our runs" below, and only when every other way is closed.

### 6.7 Voice standard
The voice standard applies to every new agent, at creation and at every migration, unless the user names an exception and its reason (the Newo voice standard, set through Knowledge Studio):
- native voice model (Gemini or Grok) with tools enabled, the standard voice (Alnilam / Kore);
- the caller is transcribed by the native model: v2v_mode_user_stt = None - no ElevenLabs or Deepgram user STT;
- office ambience at low volume: background_sound_enabled = True, background_sound_track = call_center, background_sound_volume = low;
- Krisp noise suppression at 100%: voice_filter = krisp, voice_filter_krisp_noise_suppression_level = 100.0 (calls from an airport showed what a lower level costs).
**Exception, e-mail or spelled names by voice → Grok**: when the requirements collect an e-mail address by voice, or verify callers by e-mail or a spelled name, set `v2v_mode` = `grok` on both voice connectors. Gemini 3.8 Live hears and reads back addresses and spelled names poorly; Grok 3.0 does it well. Write it in `build-notes.md` as the voice-standard exception with this reason (check Q). Set them on both voice connectors (phone and web) and read them back. Check that the voice model can call tools; an agent whose model cannot call tools improvises and never books.

### 6.9 Languages on the voice connectors
When the business has a primary language, and also when it has other languages (§4.1), write them into the voice connectors' language settings. Without them the native model guesses the caller's language on every call; a caller in the second language gets misheard as the first.

_Where._ Set them on **both** voice connectors (`newo_voice_connector`, phone, and `newo_voice_connector_web`) with `update_connector_settings` of the Knowledge Studio connector, only the language settings (or `update_connector` of the Newo MCP), and read them back. This is part of "Right after creation" and is not a question for the user.

| Voice model (`v2v_mode`) | Setting | Value |
|---|---|---|
| `genai` (Gemini 3.8 Live) | `genai_v2v_input_transcription_language_codes` | The primary language first, then every other language of the business: BCP-47 codes with region, separated by commas, no spaces, e.g. `de-DE,en-US` or `en-US,es-US`. Plain text, never a JSON array (an array broke the voice session with `init_failed`). Empty = automatic detection. |
| `genai` (Gemini 3.8 Live) | `genai_v2v_speech_language_code` | One code: the primary language, e.g. `de-DE`. |
| `grok` (Grok 3.0) | none | The Newo connector has no language setting for Grok (18.12.2026). The xAI API has one (`audio.input.transcription.language_hint`, a single code), but the platform does not pass it; Grok follows the caller's language, and the template's language rules keep it in the account's languages. Nothing to set; note it in `build-notes.md`. |
Rules:
- Codes with region, matching where the callers are: `es-US` for Spanish in the United States, `es-ES` in Spain, `es-MX` in Mexico; `en-US`, `en-GB`, `de-DE`, `nl-NL`. The same language order as in the notes.
- The speech-to-text settings of other providers (`google_stt_language_codes`, `elevenlabs_stt_language_code`, `deepgram_stt_language`) stay at their defaults: with the voice standard (§6.7) the caller is transcribed by the native model, and those settings are not used.
- Verify on the first test calls (§8): no `init_failed` or `v2v_error` in the call's log; a case in every language; the transcript shows the caller's words in that language, and the agent answers in it. If on a second-language call the agent keeps answering in the primary language, clear `genai_v2v_speech_language_code` on both connectors, repeat the case, and report it to Newo (the Gemini documentation does not say how native-audio models treat a fixed speech code).
- Planned: the creator sets these from the business's languages itself. Until it does, you set them.
### 6.10 Rare languages and dialects
Gemini 3.8 Live speaks about 90 languages and dialects reasonably well, and Gemini 2.5 does too (Newo's own test calls, December 2026). On both, how good the language sounds depends on one thing: **the model must speak the right language and dialect from its very first words.** If the disclaimer or the greeting is said in English or Russian, the model goes on in Armenian with an English or Russian accent for the rest of the call; the same happens with the Arabic dialects and others. So when the requirements ask for a rare language or a dialect (Armenian, Georgian, Kazakh, Uzbek, an Arabic dialect, a regional Spanish), do all of this, and treat it as a requirement, not a suggestion:
1. **The disclaimer and the greeting in that language and dialect**, written by you in it, never in English with "the agent will switch". A second language of the business is not a reason to open in it; the call opens in the primary language.
2. **The speaking style names the language and the dialect precisely**: which language, which dialect or region, which register, and which accent to avoid (for example: Kazakh or Uzbek sometimes comes out with a Turkish accent; Armenian - Eastern, not Western). Where the model mispronounces a word, add the word with a spelling of how it is said ("say X as ..."); it helps a little, never fully.
3. **Every instruction in the primary language.** Not only the greeting and the disclaimer: the persona, the speaking style, the account layer's blocks and scenario steps, and the core's own texts (`project_attributes_setting_cv2_translate_directives` = True, check G). The translation already exists so that the agent never mixes languages; this is the second reason for it: instructions in English pull the accent toward English. Labels in the Flight Book stay in English (§0.5); the agent's own texts do not.
4. **The voice connectors carry the language code with the region** (§6.9), primary first.
5. **The first test calls include a native speaker's judgement** of the accent and the dialect in the greeting and in a long answer; a tester who does not speak the language cannot grade it (§8).
These steps are often missed in a build (the translation switch left off, the creator's English greeting kept, a speaking style that says only "speak Armenian"). Check AL (§7.1) catches them.

## From our runs (22.12.2026, not in the source)

**The three fields**, in the connector group "Voice to Voice: GenAI", on both voice connectors. Names and descriptions read from the live connector:

| Field in the portal | Setting | Value |
|---|---|---|
| Transcription language codes | `genai_v2v_input_transcription_language_codes` | BCP-47 codes with commas, e.g. `en-US,es-US`: hints for the transcription of the caller **and** of the agent. Empty = automatic detection |
| Speech language code | `genai_v2v_speech_language_code` | one code for the agent's speech, e.g. `en-US`. Empty = the model's default |
| Transcription custom vocabulary | `genai_v2v_input_transcription_custom_vocabulary` | JSON list, up to 1000 terms: business, product, street and staff names, e.g. `["Northwind", "Dr. Lee"]`. Never words that answer the agent's questions (yes, no, representative): the model may then hear them in unclear sounds |

**When to set them:** read both connectors first and write only what is empty or wrong; a newer template fills them at creation. Which model is on the connector (`genai_v2v_model`) decides:
- `gemini-3.8-live`: set them for every agent, English ones too. With no speech code the voice starts from American English ([Google](https://ai.google.dev/gemini-api/docs/live-guide)), which can give another language an accent.
- `gemini-live-2.5-…`: leave both empty. This model picks the language itself and takes no code; the agent works without them.

For the values: take the languages from the interview, not from the country alone. If callers mix languages (for example Spanish and English), list both.

**When the write fails** with `newo_exchange_failed` ("Newo did not confirm the requested state"). It is a known fault of Knowledge Studio with the `newo_voice` connectors, on every account (found 23.12.2026): Studio sends back the full settings list, and Newo refuses it because of eight settings it does not accept back. Nothing was changed, your value is not wrong, and a second try gives the same answer.
1. Read the connector once, to be sure the value is not there.
2. The user's session has the Newo MCP connected, with access to this account: write with its `update_connector` (both connectors, only these settings). It keeps the other settings. Never ask the user to connect it for this.
3. A setting that also exists as an attribute of the account (the emergency number, the voice, the choice of Gemini or Grok): write the attribute, `reinstall_agent`, and read the connector again. The language codes have no attribute, so a reinstall does not help them.
4. **Never** send a list of settings yourself with `newo_request`. A list that is not complete is accepted, and every setting missing from it falls back to its default: the prompts, the model, the voice.
5. Go on with the build; the agent takes calls without the codes. Write "For Newo: language codes not written" in `build-notes.md`.
6. Only when the model is `gemini-3.8-live` **and** the primary language is not English, ask the user for one action before the first call, with the full path: "Please open the Newo portal → Builder → Integrations → Newo Voice → `newo_voice_connector` → Edit Settings, find the group **Voice to Voice: GenAI**, and set Transcription language codes to `<codes>` and Speech language code to `<code>`." After they confirm, ask for the same on `newo_voice_connector_web`. Read both back.

---
Where the § references lead (open one only when the step needs it):
- §4.1: `../../nfb-design/references/interview.md`
- §7.1: `checks-s-ak.md`
- §8: `../../nfb-test/SKILL.md`
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `../../nfb-sheet/references/create-and-share.md`, the look `../../nfb-sheet/references/look.md`, Log, Working Group, Agents `../../nfb-sheet/references/project-tabs.md`, plan stages `../../nfb-harness/references/plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`, memo, congratulations, tone `../../nfb-harness/references/how-to-ask.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AO: `checks-from-runs.md`

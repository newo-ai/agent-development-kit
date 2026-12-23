# Checks AM to AO: from our own runs

Source: feedback from real runs, not the Google Doc. Add a new check here when a run shows a new class of problem, and one row in `../../nfb-harness/references/run-lessons.md`.

| # | Class | Check |
|---|---|---|
| AM | **One greeting, many copies.** The dialogs, the scenario and four greeting settings were new, but the phone still said the old greeting from a ready copy. | Every greeting place in `../../nfb-change/references/impact-map.md` has the approved text, in the agent's language. A new **phone** call starts with it word for word. A chat test does not count. |
| AN | **Languages are on both voice connectors, by read-back.** On an agent for Spanish-speaking callers the fields stayed empty after the setup, because the write failed, and the transcription lost a digit of the card number. | On Gemini, read both connectors (`newo_voice_connector` and `newo_voice_connector_web`): `genai_v2v_input_transcription_language_codes` is not empty and lists the agreed languages, primary first. On Gemini 2.5 empty is right: it takes no codes. A failed write is an open item in `build-notes.md` before the first call, never a silent skip (`voice-and-languages.md`, "When the write fails"). |
| AO | **No question asks for several long values.** A greeting asked for a card number, a date and an amount together. | Read the greeting and every step text: at most one long value per question, and at most two short ones together (`../../nfb-design/references/collecting-data.md`). |

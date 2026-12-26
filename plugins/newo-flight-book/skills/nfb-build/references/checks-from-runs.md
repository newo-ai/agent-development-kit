# Checks AM to AQ

Add a new check here when feedback shows a new class of problem, and one row in `../../nfb-harness/references/run-lessons.md`. Both in neutral words (`../../nfb-harness/references/neutral-texts.md`).

| # | Class | Check |
|---|---|---|
| AM | **One greeting, many copies.** The phone speaks from a ready copy of the greeting, so a new text in the dialogs and the scenario is not enough. | Every greeting place in `../../nfb-change/references/impact-map.md` has the approved text, in the agent's language. A new **phone** call starts with it word for word. A chat test does not count. |
| AN | **Languages are on both voice connectors, by read-back.** The transcription needs the languages of the callers, above all for numbers. | On Gemini, read both connectors (`newo_voice_connector` and `newo_voice_connector_web`): `genai_v2v_input_transcription_language_codes` is not empty and lists the agreed languages, primary first. On Gemini 2.5 empty is right: it takes no codes. A failed write is an open item in `build-notes.md` before the first call, never a silent skip (`voice-and-languages.md`, "When the write fails"). |
| AO | **No question asks for several long values.** A caller cannot give a card number, a date and an amount in one breath. | Read the greeting and every step text: at most one long value per question, and at most two short ones together (`../../nfb-design/references/collecting-data.md`). |
| AP | **The dialogs fit the installed contract.** Every field stands in a gate, the template's step with the tool is still there, each rule stands under a key the core reads, the agent starts in the right scenario. The install report does not check these. | `tools/contract_forge.py check` with the contract, texts, report and layer read back after the install: 0 RED (`../../nfb-contract-forge/references/worksheet.md`). |
| AQ | **An action done twice in one call.** A parent who also books for a child needs a second record. | Every dialog with a repeated action has a decision, second, list or message, and `walk` shows no `STALE RESULT` (`../../nfb-contract-forge/references/repeating-actions.md`). |

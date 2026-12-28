# Requirements tab (R1)

### 5A.1 Requirements tab (R1)
One row per requirement: `ID | Requirement | Phase | Area (card / persona / reason / booking / knowledge / hand-over / never) | Source (document, call, person, date) | Legacy test plan IDs | Owner | Status (Agreed / OPEN) | Notes`. The newest source wins. A conflict between sources stays OPEN until the user decides it; never model an OPEN requirement in a dialog (say so in the dialogs tab's last row).

**The languages are one row in a fixed form,** with a source for each language: `languages.md`.

**`Agreed` means that the owner said yes.** What you took from old texts, from an earlier agent or from your own reading is `OPEN` until then, however plausible it is.

## When the client's requirement and this harness differ

Put it to the user in one message, do not decide it silently:
| About | Who decides |
|---|---|
| what the agent says, asks and offers; the tone; the fields | the client |
| the law and the business's own duties (a recording notice, a disclaimer) | the client; you say what the platform already says, so that the caller does not hear it twice |
| IDs, tabs, grades and the layout of the Flight Book | the harness |
| the model, the voice line, the platform settings | the harness; the user may choose another value after you named the known effect |
| safety, secrets, personal data, production accounts | the harness; no exception |

An exception to the harness is a row in R1, with who agreed to it in Notes, so that nobody "repairs" it later.

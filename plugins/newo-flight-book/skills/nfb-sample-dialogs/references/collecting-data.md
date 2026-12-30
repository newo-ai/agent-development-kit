# Ask for data in parts

This file makes "one question per turn" (§5A.3b) concrete.

**Why.** Asked for a card number, a date and an amount in one sentence, the caller needs time to find and say each value. The agent may take a pause as the end of the turn.

## Rules

1. **One long or hard value per question.** Hard values: a card, account or policy number, an ID, an e-mail address, a spelled name, an address, anything the caller must look up. Ask for it alone and wait for all of it.
2. **Short values that belong together can share one question,** two at most: date and amount, day and time of day.
3. **The greeting asks for one thing at most:** an open question ("How can I help you?") or the first value. Never a list.
4. **Check a value before you ask for the next one.** If a number has a fixed length, count the digits first. If digits are missing, ask once for the whole number again, in groups of four. Never search with an incomplete number, and never fill in a digit.
5. **In a chat (`(T)` dialogs) a typed value is exact:** no read-back, only a question when it cannot be right. By voice an e-mail address is read back letter by letter, with one table of words (`../../nfb-contract-forge/references/voice-and-chat.md`).
6. **Do not ask again for a value that is complete.** If the caller gives several values at once, take them all and ask only for what is missing.

## Example

| | Agent |
|---|---|
| No | "Thank you for calling. Tell me the 16 digits of your card, and the date and amount of the charge you do not recognize." |
| Yes | "Thank you for calling. Please tell me the 16 digits of your card." → (card) → "Thank you. What are the date and the amount of the charge?" |

## Where it must be visible

- **Sample dialogs:** each question on its own agent line, in this order. One dialog where the caller pauses in the middle of a number, and one where digits are missing.
- **Contract:** each question is its own step with its own field and gate. The gate for the next question opens when the value before it is complete.
- **Greeting settings:** the same first question as in the dialogs, in every greeting place (`../../nfb-change/references/impact-map.md`).

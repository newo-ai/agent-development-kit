# Mine, or the template's?

**Read this before you fix a defect, and before you design a step that other agents have too.** Every new agent stands on a shared template (support, IVR and sales, or an industry pack). Most steps are not new: taking a phone number, texting a link, passing a message, a transfer, a date, a goodbye. Ask first: **can it really be that no other agent on this template meets this?**

## Compare

1. **How does the template do this step?** Read its own text, tool, fields and gates: the contract as it was installed before your layer, or the same step in a scenario you did not touch. Then the rules of this harness for it (`../../nfb-contract-forge/references/pitfalls.md`, `../../nfb-design/references/collecting-data.md`).
2. **Put your version beside it.** What did you word, order, add or leave out differently?
3. **Never open another business's agent for this.** An agent that the user named as theirs may be read, never changed.

## Two answers

| What you see | What you do |
|---|---|
| **a. The template does it well, and yours is different** | It is yours. Do it the template's way in your contract. Your way was needed for a requirement: keep the requirement, change only what it asks for |
| **b. The template does the same, or would as soon as a caller says the same** | It is a defect of the template. No private patch in the account: record it, and send it to Newo with the change you propose (`before-a-core-change.md`, "The ticket to Newo"). It is the same path when you only suspect it: say so in the ticket |

**"Nobody has reported it" is no proof that the template is right.** Say why it may not have shown: callers seldom say that phrase, the step is rare, another question stood in between, or the function is new.

Write into the defect's row in the Defects tab: a or b, what you compared, and the quote that decided it.

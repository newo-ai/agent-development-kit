# Has somebody solved this already?

**Read this before you fix a defect.** Every new agent stands on a shared template (support, IVR and sales, or an industry pack). Most steps are not new: taking a phone number, texting a link, passing a message, a transfer, a date, a goodbye. So the first question is not "how do I fix it?" but: **HOW CAN IT BE THAT THIS WAS NOT SOLVED BEFORE, IN ANOTHER AGENT OR ANOTHER INDUSTRY?** Very likely it was, and the solution is a few words in the contract.

## Compare

1. **How does the template do this step?** Read its own tool, fields, gates and texts: the contract as it was installed before your layer.
2. **How do other industries do it?** `../../nfb-contract-forge/references/known-steps.md` shows the same step in several industries, and what a yes needs. An agent that the user named as theirs may be read too, never changed. **Never open another business's agent.**
3. **Put the texts side by side:** when the tool runs (`commit.after`), its description, what is asked before it, the gate, the step. What is missing in yours? Do two of your texts contradict each other?

## Three answers

| What you see | What you do |
|---|---|
| **a. The template does it well, and yours is different** | Do it the template's way in your contract. A requirement needed the difference: keep only what it asks for |
| **b. Another industry does it well, and the template of this agent has less** | Take that shape into your contract layer: a condition, a yes, a phrase, not an explanation in prose. Tell Newo in one line, so that the template gets it too |
| **c. Nobody does it, or all of them would fail as soon as a caller says the same** | A new defect, and a rare case. Send the ticket with the comparison (`before-a-core-change.md`, "The ticket to Newo"). No code of your own around it |

**"Nobody has reported it" is no proof that the others are right.** Say why it may not have shown: callers seldom say that phrase, the step is rare, another question stood in between, or the function is new.

## Write it down

One entry in the defect's row in the Defects tab: **where you looked, the text of the same step there, and why it does or does not fit here.** Without it there is no ticket and no change of the core.

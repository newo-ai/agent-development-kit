# What went wrong: three answers, and the third is "nothing"

The agent did not say what the sample dialog says. Before you change a word, decide which of these it is. Each one is fixed in another place, and a fix in the wrong place makes the agent worse.

| | What happened | How you know | Where the fix goes |
|---|---|---|---|
| **1** | **The contract is wrong**, and the agent carried it out faithfully | the model did what its instruction, gate or tool said | the contract: `../../nfb-contract-forge/SKILL.md`, the rows of the broken part |
| **2** | **The contract is right, and it was carried out badly** | the right text or gate was there, and something else happened | 2a to 2d below |
| **3** | **Nothing went wrong.** Contract and agent are right, our picture of the call is not | the recording or the log differs from the transcript, or the judge misread it | the grade, the test caller, or nothing |

## The question that finds it

**A bad answer comes from a bad context.** Get the instruction and the tools the model really had at that turn (link 0 of `debugging-algorithm.md`), all of it, not the piece you suspect. Put three things side by side and ask yourself, as if you were that model:

> Here is your instruction. Here is what the caller said, and what you answered. You should have said X, and you said Y. **Why? Which words made you do it?**

Answer with a quote from the context. In most cases the sentence is there: an order that says the opposite, a line meant for another case, a tool description that fits better than the right one. The model did what it was told. No quote found: go to 2c, then 2a. Compare also with a call where the same step went well: **what is different in the context?**

## 2. Right, but carried out badly

Check in this order; it starts with the frequent and cheap ones.

| | Cause | Signs | Fix |
|---|---|---|---|
| **2a** | **Weak emphasis** | the line is there, in the middle of a long step or between two topics | a step of its own, bold, CAPITALS, **CRITICAL STEP** (`../../nfb-contract-forge/references/step-text.md`). It is a must-ask: a gate, not louder text |
| **2b** | **A contradiction elsewhere** | another place says the opposite: a rule, the FAQ, the business text, the agent's role, an attribute, a tool's argument | one place wins, the other is changed or deleted |
| **2c** | **Too much context** | a swollen layout, a long FAQ, several scenarios' texts; the scenario is a small part of the whole | take out what this agent does not need; knowledge goes to the knowledge base |
| **2d** | **The core carried it out badly** | the text is right, strong, not contradicted, and the platform still lost a value, sent a call twice or gave no turn | must be **proven** from the log: which step of the platform, at which second. Then `before-a-core-change.md`. The answer there is mostly "no": the core is changed last |

"The model is stupid" and "the core is broken" are what one says before reading the context.

## 3. Nothing went wrong

- The transcript is not the call. A word was quiet, a name misspelled, "live" became "leave", while the agent acted correctly. Listen, or look at what the tool received.
- The test caller said what no person says, talked over the agent, or left the script.
- The judge compared words instead of the result.

Correct the grade in the same cell, with the reason (`../../nfb-test/references/run.md`, §8.2, step 4), and go on. Do not treat a healthy agent.

## Is it worth a fix?

**THE BEST IS THE ENEMY OF THE GOOD.** Every fix can break something that works. Many small improvements in one go are the riskiest: nobody can tell which of them changed what.

| | Repeats | Seen once |
|---|---|---|
| **Critical** (a lost lead, false information, a false booking or payment, private data, an emergency) | fix now | fix now, or send to Newo the same day |
| **A nuisance** (clumsy wording, a question too many, a pause) | fix the class, together with others | **wait** |

For a nuisance seen once, say so gently to the user, and mean it: "I see it too. It happened in 1 call of 12, and the caller got what they wanted. A change here can upset what works well now. I have written it down; if it comes back, we fix it properly. Is that all right?" Write the count into the Defects tab and raise it each time. The user still wants it after hearing the price: do it, as one change, and run the neighbouring cases again.

The same for your own zeal: do not polish what nobody complained about.

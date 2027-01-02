# Template cards: the short path for a known type of agent

**A restaurant, a phone menu and an interview have a whole sample agent instead of a card:** `../../nfb-harness/references/samples.md`. **There is no card today.** One stands below as soon as Newo's standard base has a tested template that is not a sample.

A type of agent that has a tested template is not designed again: the template brings the contract, the dialogs and the test cases, and a new client brings facts. Each card says when the type fits, what to ask the owner, and what it cannot do.

**(planned: the templates named here come to an account with Newo's standard base. Once the agent is created, look in its installed contract whether the one you need is there. Until you have seen it there, and when it is not: go the normal way, with the whole interview, and take the card as a help for good questions.)**

## The short path

1. **Find the card.** The type fits when every line under "It fits when" is true. One is not: the normal way.
2. **The questions of the card take the place of the design interview** (`nfb-design`, step 4.1): one per message, each with your recommendation. What the website answers is shown, not asked. They do not replace what step 1.5 agrees (call reasons, stage, AI position), the "Ask the owner" lines of the template's dialog files, or a duty of the business (a recording notice, a disclaimer).
3. **Dialogs and test cases** are those of the template with the client's words (`nfb-sample-dialogs`). Add what `../../nfb-sample-dialogs/references/situations.md` asks for and the template does not have. The owner approves them as always.
4. **Install the template, write the settings, run the checks** (`nfb-build`). The client's own layer stays **empty**. The addresses from the card go into the notes; until the agent is approved, its messages and reports go only to the testers (`nfb-harness`, "A test agent never reaches a real person").
5. **A wish the template does not know:** first `../../nfb-design/references/standard-first.md`. It stays: `nfb-contract-forge` for that one difference; every line of the layer names its requirement.
6. **Run the test cases.** A defect that another client would meet too goes to Newo (`../../nfb-debug/references/mine-or-the-template.md`), not into this client's layer.

Another client's agent is never the sample: not its contract, not its dialogs, not its name.

Each card below is made from `templates/<name>.manifest.json` in the plugin folder. Do not edit it here: change the manifest, then `python3 scripts/template_cards.py` in the repository.

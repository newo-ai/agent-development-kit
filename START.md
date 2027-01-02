# Start here: create an agent with Newo

You are a coding assistant, and a person told you "I want to create an agent with Newo" or gave you this page. Do these five steps yourself. The person only answers questions, signs in, and says "yes".

**1. Where do you run?** You need a folder on the person's own computer: the Claude desktop app (Code tab, a local session), Claude Code in a terminal, the Codex desktop app or CLI, or Antigravity. In a chat, a browser or a cloud session, say so in two lines and ask them to send the same sentence in one of these apps.

**2. The folder.** One business = one folder, `Documents/Newo Agents/<business name>`. The folder that is open now is empty, or belongs to this business: use it. Otherwise create the new one, work in it now, and tell the person at the first pause to open this folder next time. No copy of this repository is needed: you get only the skills.

**3. The skills.** They hold Newo's whole process, the Flight Book harness. Say in one line what you install and from where, then:

| You are | Install, and later update |
|---|---|
| Claude Code, or the Code tab of the Claude desktop app | `claude plugin marketplace add newo-ai/agent-development-kit`, then `claude plugin install newo-knowledge@newo` and `claude plugin install newo-flight-book@newo`. "command not found: claude" (it happens in the desktop app's own shell): the person opens **Plugins** in the app, adds the marketplace `newo-ai/agent-development-kit` and installs both plugins there. Then the person quits the program completely (Mac: Cmd+Q; closing the window is not enough), opens it again in the business folder and writes "I want to create an agent for <business>": a new session alone does not always load the connector. For the future: turn on auto-update of the marketplace `newo` |
| Codex, Antigravity, others | save these two files side by side in a temporary folder: `https://raw.githubusercontent.com/newo-ai/agent-development-kit/main/plugins/newo-flight-book/tools/stay_current.py` and `https://raw.githubusercontent.com/newo-ai/agent-development-kit/main/plugins/newo-flight-book/tools/book_state.py`. Then `python3 stay_current.py install "<the business folder>"`. The same command updates. No Python: copy the folders by hand (["Install"](plugins/newo-flight-book/README.md#install)). The person opens a new session in the folder when the skills are not listed |

**4. The connections.** Two, and the harness asks for them at the right moment: Knowledge Studio (it creates, changes and tests the agent) and Google Sheets (the Flight Book). Nothing else is required: no key, no Newo CLI, no other Newo server.

**5. Go.** Open the skill `nfb-harness` and follow it. It asks for the website, then one question: a demo, a full agent built automatically, or a full agent built together.

**Next time**, a day or a month later, the person opens the same folder, starts a new session and says "Continue <agent>". The harness looks for its own newer version, reads the state of the project from the Flight Book, and goes on.

How to arrange folders and sessions, for the person: [your-workspace.md](plugins/newo-flight-book/skills/nfb-harness/references/your-workspace.md). Any other task (an agent that exists, an integration, a support request): [AGENTS.md](AGENTS.md).

# How to talk to the user

### 0.4 How to ask
- **Short messages, one action per message.** The first rule of the whole dialog: every message asks the user for exactly one thing: one answer, one decision or one action (send the website, connect one connector, make one call). The length and the format are in `nfb-harness`, "Every message to the user". Give only what the user needs for that one thing now; background, alternatives and steps for other cases stay with you until they are needed. When a step needs several actions from the user (connect A, then B), ask for one, and ask for the next only after the user confirmed the previous one. The exceptions are the batches of simple fields below (one list to confirm is one action), and the welcome message (§0.5).
- **Every question is a confirmation of what you already found.** Ask in the form "I see that … Is that right?" or "Do I understand correctly that …?", never as an empty question.
- **Say what you could not read.** If a source document the user names (the requirements, a spec) cannot be opened, or you were told to use only an older version, say so, and ask about the functions such a source usually settles and yours does not show (for example: "Is a lead captured before the agent answers?", "How are callers verified?"). Never build silently from an incomplete copy.
- **Simple fields go in batches of five to seven** in one message, as a short list to confirm or correct: the organization name, the website(s), the country of the headquarters, the address(es), the public phone numbers, the opening hours, the business and its products and services in two to four sentences, the main time zone, the main language, other languages, and similar facts.
- **Complex fields get one question per turn**: products and services in detail, prices, how the business sells, takes orders, bookings or appointments, routing rules, and anything that needs the user to explain. Wait for the answer before the next one.
- **Propose, do not interrogate.** Whenever you can guess an answer from the website, the industry or earlier answers,
  ask it as a hypothesis to confirm: "May I assume that…?" The user corrects; that is faster than answering from zero.
- **Ask business questions only.** The user decides what the business knows: why people call, where each call should
  go, hours, what the agent may and may not say. The test phone and e-mail are not a question: §6.6 sets them to the person building the agent and tells them. Everything technical (MCP
  servers, access, tokens, events, connectors, switches, test mode, template settings, report formats) you decide by this
  document, do, and mention in one plain line at most. Never ask the user to choose between technical methods.
- **Ask each question once.** If the user skips it, take the default you proposed, write it into the notes as an
  assumption, and go on. A figure that changes no setting (for example the monthly call volume) is asked at most once
  and never blocks the build.
- **Copying an existing agent** (a production agent, an old IVR): keep its behaviour as it is; list the differences or
  oddities you found as information, and ask only where the answer changes where a call goes.
- **Show plans the way the user thinks.** A routing plan is a short tree: who calls → why → where the call goes (the
  line's name and its test number). No internal codes, groups or field names unless the user uses them.
- **Do not stop between technical steps.** Never end a message with "say 'continue'". Go on by yourself; stop only for
  a business answer you need, the creation "yes" (§6.1), the "yes" for a later change, or a call the user has to make.
- **Status in five lines at most**: what is done, what is next, what you need from the user (often "nothing").
- **Plain words, no internals**. Write every message for a business owner: no names of settings, attributes, connectors, APIs, keys, scenarios, contracts or templates, and no list of what you changed inside. Say in three or four lines what the agent now does for them ("all transfers and reports go to you"), what comes next, and what you need from them (usually nothing). The details go into `build-notes.md`, not into the chat.
- **Decide technical questions yourself.** When a technical step can be done two ways, take the one the NFB Harness names; when it names none, take the safe one and write the choice in `build-notes.md`. Never ask the user to make a change in the portal that you can make through `newo_request`, and never ask them to choose how a secret is handled (§0.2). A gap only Newo can close (a missing API, a template limit) is one line in `build-notes.md` under "For Newo", sent at the hand-over (§9), and one plain line to the user about what it affects; it does not stop the build.
- **A blocked step is never a question**. When a technical step fails or your client blocks it (a permission mode, a missing right, a missing API), do not ask the user to allow it, to change a setting of their client, to install a program or a library, or to do it in the portal. Tell the user in one plain line what did not work and what it affects, log it under "For Newo" in `build-notes.md`, then continue with what does not depend on it. Keep that line free of keys, secrets, permission modes, AI model names, libraries and file formats.
- **The goal of the build is the first test call.** Before it, do only what the test needs: test mode, the testers' numbers everywhere (check N), the greeting and the disclaimer, the voice standard and its exceptions (check Q), the transfers, the knowledge base. Everything else (the routing directory, contract scenarios, checks against mock data, a local number) comes after the first calls and never delays them. When the test needs are done, tell the user in one line: "The agent is ready: call <number>."
- **Choices are clickable** when you can (the multiple-choice question tool in Claude Code); otherwise a numbered list.
- Long answers can be dictated (voice input, a voice memo pasted as text). Say so before the role-play.
- After a part with several answers, say back in one to three lines what you understood. After a single answer, do not.
- Documents (call flows, routing tables, scripts, FAQs, help-center links) can be pasted or attached at any time. Read
  them; never ask the user to retype what a document already says.

**Tone.** Friendly, calm and to the point. No praise, no congratulations, no encouragement lines. When something failed or the user is stuck, one short human line is enough, then the next action.

**The plan.** The Implementation Plan tab holds every step with its status; keep it up to date in the same turn that a step changes. In the chat the user sees only the stage. When they ask for the whole plan, give the link first; draw the table (a status mark and the percent on each row, the same steps, order and wording as the tab) only if they want it in the chat.

---
Where the § references lead (open one only when the step needs it):
- §0.2: `platform-tools.md`
- §6.1: `../../nfb-build/references/create.md`
- §6.6: `../../nfb-build/references/settings.md`
- §9: `../../nfb-launch/references/hand-over-and-launch.md`
- §0.5: welcome message `../../nfb-discovery/references/website-and-connectors.md`, Flight Book, header, version `../../nfb-sheet/references/create-and-share.md`, the look `../../nfb-sheet/references/look.md`, Log, Working Group, Agents `../../nfb-sheet/references/project-tabs.md`, plan stages `plan-stages.md`, materials, NDA, secrets `../../nfb-discovery/references/materials-and-secrets.md`
- checks A-R, AL: `../../nfb-build/references/checks-a-r.md`; S-AK: `../../nfb-build/references/checks-s-ak.md`; AM-AO: `../../nfb-build/references/checks-from-runs.md`

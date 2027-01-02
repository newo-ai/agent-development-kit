---
name: nfb-health-check
description: Health check of a Newo agent that already exists, and the first step whenever somebody wants to improve, continue, refresh or migrate one. Reads the last 50 to 100 conversations (why people call, how many ended well), looks up known mistakes (languages, phrases before tools, voice, timings, gates, integrations), compares the sample dialogs with the installed contract and brings the Flight Book check in. An agent that was not built on this harness gets the recommendation to migrate. Ends with findings, each with a decision or a question, and a project. Use when the user asks to check, audit, review, improve or go on with an existing agent, for an agent that is being built - before its first test and again with its first calls -, before a hand-over or launch, and when a project is opened again and the agent was changed or took calls. Without a Flight Book only when the user chose the NFB Harness, otherwise docs/07-health-check.md of the ADK. It does not change how the agent works; every fix needs its own yes.
---

# Health check: how does this agent do, and what do we do next?

If `nfb-harness` is not loaded in this session, load it first: it holds the rules you never break.

**The main rule. An agent that was not built on the Flight Book harness is migrated:** that is your first and clear recommendation, before any single repair. Only the person who made it can decide, on purpose, that the old version stays. How you know it, and the path: `references/after-the-check.md`.

An agent is as good as the harness on the day it was built. This check looks at three things: how it does with real callers, whether it has a mistake that is already known from other agents, and whether its papers (Flight Book, dialogs, contract) still say what it does. It changes nothing in how the agent works and calls nobody.

## When

**Somebody starts to work on an agent that exists, whoever it is and whatever they ask for: the offer of this check comes first**, before any design, change, test or new sample dialog, also before a small fix that they name.

### The offer

One message, once in a session:

> "Before we change Mia, I recommend a **health check**: how she does with your callers, the known mistakes, the sound and the voice, the names of her accounts. It takes me about half an hour and changes nothing in her. At the same time I bring her **Flight Book** up to date. Then you see what is worth doing."
> Buttons: **Check first, and bring the book up to date** (recommended) · Only my change now · Only the Flight Book

- "Only my change": do it, by its own rules, and offer the check once more in the report of that change. Something urgent (a wrong number, a promise that nobody keeps, a caller who gets another's data): that fix goes first, and you say so in the offer.
- **No offer:** the last check was made by this version of the harness and is less than a month old; an agent that this project builds (below); a demo. The short check is enough when a full one is less than a month old and only the harness is newer.
- No Flight Book: the offer says that one is made, and the result of the check decides about the migration.
- In Claude Code the plugin reminds you and refuses the first change of a session once; in every other client nobody does.
- **The check covers everything that newer agents have from the start.** Two things are found on most older agents: no sound behind the voice, or one that does not fit the place (H47), and accounts named "test", "bench" or nothing at all (H48). Each goes into the report with the right value and your recommendation.

| | What | When |
|---|---|---|
| **Full** | all parts below, 50 to 100 conversations | before a project on an existing agent; before the hand-over of an agent that this project did not build; two to four weeks after the launch |
| **Short** | parts 2 and 3, the last ten conversations | the moments of the next table; or a full check is less than a month old |

### An agent that this project builds

The short check is a fixed part of the build. It takes a few minutes, changes nothing in how the agent works, and **you do not ask whether you may**: one line, "I am checking the agent for known mistakes", and then only what you found.

| Moment | What | Line in the Implementation Log |
|---|---|---|
| **After the install, before the first test** (`../nfb-build/SKILL.md`, row 12a) | the tool without `--calls`, the _read_ points that need no call, **and the Flight Book (below)** | `Health check, before the first test: 0 RED; repaired: H9, H14` |
| **After the first text run and the first voice run** (`../nfb-test/SKILL.md`, step 5b) | the same with `--calls` and `--events`, the sessions of these runs: words before each tool, silence, the same thing twice, a promise without an action, wrong digits | `Health check, with the first calls: 0 RED` |
| **The contract, the template, a voice setting or a connector was changed**, by you or by anybody else, **or the project is opened again and people called since the last check** | tool, with the last ten conversations when there are new ones | `Health check, after a change: 0 RED` |
| **Before the hand-over and the launch** (`../nfb-launch/SKILL.md`) | tool, the last ten conversations, part 3 | `Health check, before the launch: 0 RED` |

- **Every check brings the Flight Book up to date itself**, also the short one, without a question; it changes nothing in the agent:
  1. all links `CLICK HERE TO CALL`: `tools/sheet_sync.py links` until it prints `0 cells to write` (`../nfb-sheet/references/call-link.md`);
  2. all twelve tabs: `tools/book_check.py check ... --report ...`, and what it names is repaired in the same turn. After an install these are Contract Design and Scenario Blocks, after a run the Executive Summary;
  3. **the tasks in the Implementation Log**, for you or for everybody: `tools/tasks.py list` (`../nfb-sheet/references/tasks.md`). Do them, answer them, or say why not;
  4. what needs another session's knowledge or access becomes a task for it, in the same place.
- **The agent knows its Flight Book.** `project_attributes_agent_flight_book_url` holds the link to **this** book. Open the sheet that the setting names and compare the agent in its first tab; give the tool the book you work in, `--agent <IDN> --book <link>`: it finds an empty setting (H0) and a link to another book (H25). On a test agent write the right link at once; on an agent with real callers ask for one "yes" with both links.
- **The line** is the last one the tool prints, with the moment word for word as in the table. `<n> RED` is what is still open: a RED that you repaired or proved wrong is not counted and stands behind it, `0 RED; repaired: H9; proven wrong: H14 (<proof>)`. What the tool could not read stays in the line, `not checked: H13`: read it and run the tool again, or write why not.
- **Knowledge Studio knows the check.** Before test calls it compares the last check with the agent and warns when the contract was changed since or a RED is open. So after the check, and always after the **last** install:
  1. something was installed since you read the settings: read them and the contract again. Then give the tool the hash that every answer of `get_agent_contract` holds: `--agent <IDN> --contract-sha256 <contract_sha256>`, `null` as well. It prints the body to write, or why there is none. Lower `red` by those that you proved wrong, as in the line;
  2. send this body with `update_attributes`: it takes only text and keeps it as written. It answers that it cannot update `project_attributes_private_health_check`: the setting is not there yet. Create it once with `newo_request` `POST /api/v1/customer/attributes`: `idn` and `value` from the body, with `value_type` `string`, `title` `Health check - last result`, `group` `8. System` and `is_hidden` `true` added;
  3. **the proof:** send the same body with `update_attributes` once more. `unchanged_count` is `1`: exactly this text is stored **(to confirm)**. Anything else: write once more; still not: go on without the record, and say so in the log. The value reads back as `***`, whatever it is. A run that starts without a warning proves nothing: Studio is silent also when there is no record.

  On a test agent this needs no question. An agent with real callers: only with a "yes", otherwise leave it out.
- **A warning about the health check at the start of a run** (`warnings` in Studio's answer):
  - _out of date:_ do the check first, then start. In a run that goes on after a fix of yours, retest first: the check comes once, after the last fix;
  - _a RED is open:_ another check does not close it. Repair it or prove it wrong, then write the record again. Only the user or Newo can solve it: tell the user. Whether the run may start, the rule for a RED says (below);
  - _the same warning again after a fresh check_ (Studio gave `null` as the hash, or the record was left out): start, and name it to the user in one line. One more check changes nothing.
- **Calls from before the last install are left out.** In a test run, check the calls played so far before you install a fix. Not one call was checked: the tool gives no line, and there is none to write.
- What decides is the event, not the clock: nothing changed and nobody called since the last check, no new check. One text fix in a run that goes on is no such change: the check comes once, after the last fix.
- **A RED stops the first test, the hand-over and the launch** until it is repaired or proven wrong; write the proof into the log. A RED found with the first calls does not stop the run: it is worked on like a Fail.
- **The check gives no new "yes" for a repair.** The creation "yes" covers the setup list while you set the agent up, and the fixes of your own test runs within the limits of `../nfb-test/references/run.md`, "Before the run". Every other repair needs its own "yes".
- A hit is a row in the Defects tab, like a Fail. The report below is for an agent that already existed; here two or three lines are enough, and nothing when all is well.
- **With health data**, "the last ten conversations" are your own test calls only (step 1). There are none: the tool runs without `--calls`.
- The check does not replace the contract check, checks A to AV or the test run. It looks for what these did not find on other agents.
- **No line in the log replaces it, and a check with a RED is not a passed one:** a run of many cases waits until the tool prints 0 RED. You proved a RED wrong: after three refusals the run starts, and the user sees the open RED in your message until it is solved. `tools/book_check.py` asks for a line with its number of RED once a case has a grade, and for the one before the launch when a trial launch starts; the test runs wait for the proof that the tool writes itself. Python cannot run here: go through the points by reading, write their result in the same form, and tell the user in one line that the tool did not run.

## Steps

**All four parts belong to a full check, parts 2 and 3 to a short one.** Make a task for each part at the start. The tool of part 2 names the others at its end: a check that stops after the tool is not a health check.

1. **Which agent?** Name, organization, IDN, and whether real people call it (`../nfb-harness/references/which-agent.md`). Never check another business's agent. **Health data?** A medical or dental practice, another business whose callers talk about their health, or HIPAA mode on (`project_attributes_setting_hipaa_mode_enabled`): save and open no raw conversation in any step, except your own test calls ("Live calls" in `../nfb-harness/SKILL.md` says how to know one: compare the session ID before you open or save it). Part 1 then works from anonymized transcripts or from the list alone (`references/conversations.md`), and part 2 gets only these test calls, or runs without `--calls`.
2. **Read into a private folder**, not into the chat: all settings, the five values that Studio alone shows (eight with a web chat: `contract_chat`, `scenario_texts_chat`, `install_report_chat` too), the named settings of both voice connectors, the list of connectors, the name of the account (`organization_name` in `GET /api/v1/customer/profile`), the conversations, and the events of the voice calls, which show whether the agent spoke before each tool (with health data only your own test calls, step 1). **What the model got in one of your own test calls** comes along, one instruction for each scenario: only it shows how long each layout is and which block arrives empty (`references/layouts.md`). Which reads: the head of `../../tools/health_check.py`; the contract, the texts, the report, the greeting and the translation report with `get_agent_contract` of Knowledge Studio. **The speech events come only from the Newo platform's own MCP: use it when it is connected already, never ask for it.** Without them run the tool without `--events`, and count the words before each tool from the recordings of five calls; H4 stays under "not checked", with that count behind it.
   **Does the account have projects of its own besides the template** (an integration, an adapter, a mock)? `GET /api/v3/designer/projects` lists them. Take their code along: the files in the project folder, or `newo pull` of the Newo CLI into a private folder, without the template `naf`. No way to read it: leave `--code` out, and H57 stands under "Not checked".
   **Is there a web chat?** "Channels" in the Executive Summary says it, else Requirements, else ask the user once. That is `--chat yes` or `no`, and it is decided before the tool runs (H52).
3. **Part 1, the conversations:** `references/conversations.md`. Why people call, in percent; Success A, Success B, Fail; what goes wrong most often.
4. **Part 2, the known mistakes:** `python3 <plugin folder>/tools/health_check.py settings.json --connectors connectors.json --agent <IDN> --book <link> --name "<name of the account>" --role <Role in the Agents tab> --chat <yes or no> --calls calls/*.json --events events/*.json --instructions sent/*.json --dialogs dialogs.json --code <folders or .zip of the account's own projects, or none>`, then the points of `references/checkpoints.md` that are marked _read_. "Not read" in its answer: read that value and run it again, or put the point under "Not checked".
5. **Part 3, the Flight Book: look and content of all twelve tabs,** by `../nfb-sheet/references/bring-up-to-date.md`, in every check and after every change of the agent, with the links and the tasks ("Every check brings the Flight Book up to date itself", above). Forgotten most often: **Contract Design** after an install, the **Executive Summary** after a run, old colours and old link words in Test Cases, the Implementation Log. The book is brought up to date without a question; it changes nothing in the agent. The proof is `tools/book_check.py check ... --report ...` with nothing to fix. No book: the agent is not from the harness (the main rule).
6. **Part 4, dialogs and contract:** are the sample dialogs well made, and does the contract do what they say? `references/dialogs-and-contract.md`. You report a difference, you do not repair it.
7. **Prove every hit before you report it.** Look at the setting, the text or the call itself. A counter of a list is no proof. "The agent is old" is no proof of a single mistake either; it is the reason for the migration. A hit that you could not prove is a question, not a finding.
8. **Report** (below), then the project: `references/after-the-check.md`. Then stop: the user decides.
9. **After a "yes":** the fix goes by `../nfb-change/SKILL.md` and, for something a newer template brings, `../nfb-change/references/old-agent-update.md`: first on a test copy, with the way back saved. Then H28, and the same tool once more.

## What you may call a mistake

- **A mistake:** callers get something wrong, wait in silence, hear something that is not true, or the business does not get what it was promised. Offer the fix.
- **A newer standard:** the agent works, and new agents do it differently (another voice, another order of questions). Name it once, as an option. It is not applied to a running agent by itself.
- **A mistake of the template** and not of this agent: `../nfb-debug/references/mine-or-the-template.md`. No patch in this account; one line to Newo.

## The report

At most one screen, in the user's language, for a reader who builds no agents. **No bare facts.** "The transfer tool is left out" or "not checked: H13" tells the reader nothing and leaves them alone with it. Every point has four parts:

1. **the rule or the requirement** that it breaks: "A caller who asks for a person must reach one (R-14)";
2. **what you saw,** and how often;
3. **what the caller notices;**
4. **your decision, or one question:** what you do about it with the user's "yes", or exactly what you need to know. Always with your recommendation.

> **Health check of <agent>, <IDN>, <phone>.**
> **Built on the Flight Book harness:** no. **I recommend a new agent from approved sample dialogs** (below).
> **How it does:** 80 conversations, 1 to 20 December. 41% want to book, 22% ask about hours, 15% want a person. 71% ended well, 18% fair, 11% badly, most of these because <reason>.
> **What is wrong:**
> 1. **A caller must never wait in silence.** In 3 of 10 calls the agent said nothing for 9 seconds while it looked up the account; two callers hung up. _I add one sentence before the search. Small change, I recommend it._
> 2. **A caller who asks for a person must reach one (R-14).** No phone number is set, so the agent offers a call back every time. _Which number should it ring, and from when to when? Until you answer, it takes a message._
> **Dialogs and contract:** <they agree, or where not, with the decision>. **Flight Book:** <link>, all twelve tabs are up to date.
> **Could not be checked:** whether the text messages arrive: test mode is on. _May I send one to your phone today? I recommend it._

- Three to seven points, the worst first. The rest goes into the project folder as `health-<date>.md`, in the same four parts, and with a Flight Book the mistakes into the Defects tab and one line into the Implementation Log: `Health check, full: <n> RED`, for a short check `Health check, after a change: <n> RED`. `<n>` is what is still open; after the user decided, add a line: `Health check, full: 0 RED; repaired: H9; left by the user: H16`.
- **"Could not be checked" is a point like the others:** what callers risk, and your recommendation or your question. You can read it yourself after all: read it, and leave the line out.
- "RED", "LOOK", "H9", names of settings and tools are for you, not for the report.
- Read your report once as the owner: after each line, do I know what happens now? If not, write the line again.
- One question at the end: the project you recommend (`references/after-the-check.md`).

## Done when

- [ ] The report says first whether the agent was built on the harness; if not, it recommends the migration.
- [ ] Every point is fine, or a finding with rule, observation, effect, and a decision or a question. The same for what could not be checked.
- [ ] Every finding was seen in the agent itself.
- [ ] The reasons for calling have their shares, and the grades their number of conversations and dates.
- [ ] All four parts were done (short check: parts 2 and 3). The Flight Book passes `tools/book_check.py` with `--report`, or the open tab is named with the reason and what you need.
- [ ] Nothing was written to the agent except the record of this check and, on a test agent, the link to its Flight Book; nobody was called.
- [ ] The user has the short list, the recommended project and one question. For an agent that this project builds: the line stands in the Implementation Log, and no RED is open.
- [ ] The saved conversations are deleted.

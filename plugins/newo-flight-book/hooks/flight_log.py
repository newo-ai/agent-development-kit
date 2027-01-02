#!/usr/bin/env python3
"""Claude Code hook: the Implementation Log is read before the first change and written in the same turn.

It reads one hook event from stdin and may answer with JSON on stdout:
- UserPromptSubmit: one line that reminds of the log, and the form of the message (FORM) with the step, the percent and the links of the
  book; a session that was compacted gets the form again at once;
- PreToolUse of a tool that changes an agent: refused once, while the log was not read in this session;
- the same call on an agent that this session did not create and that no build.json builds: refused once, when its last health check is missing,
  older than a month or made by an older harness (wants_check() of tools/book_state.py): the check and an up-to-date book are offered first;
- the same call, or a test run, while the gate of tools/build.py is closed: refused with what is missing (build_gate.py);
- a run of the test caller while the call links, the settings check, Contract Design or the check of all tabs are open: refused with what
  to do (gate() of tools/book_state.py; tools/chat_run.py asks the same gate itself, in every client);
- SessionStart: the state of the build, when the folder has one;
- UserPromptSubmit, once a day: a newer harness is published (tools/stay_current.py); after a break of AWAY hours the log is read again;
- an install, once, while Contract Design does not show the install before it and somebody was asked for it at the end of a turn;
- Stop: the turn does not end, once, when a contract was installed and Contract Design was not written after it;
- Stop: the turn does not end, once, when something was changed and the log has no row after it, or when QUIET turns left none
  in a log that was opened in this session;
- Stop: once, when the last check of the tabs is older than the last run or found something, and when the last message has no link to
  the book or no percent.
It speaks only in a session that works with a Flight Book (a stage skill was loaded, a log was opened, or the project
folder has the MARK line). Any error: no answer, the work goes on. Off: NEWO_FLIGHT_BOOK_HOOKS=off.

It keeps one small file for each session in the plugin's data folder: names of events and the IDs of the opened sheets,
never a message, a value or a setting. Files older than 14 days are removed.
It sees what the coding agent does through its connectors and with `newo push`. A team with scripts of its own that change
an agent lists them in ~/.newo/flight-log-commands.txt (another place: NEWO_FLIGHT_BOOK_COMMANDS), one regular expression
for the command in each line. Any other script, and an edit by hand, are invisible here: tools/book_check.py --report finds
an install without a log row.
Standard library only. Python 3.8 or newer.
"""
import calendar
import json
import os
import pathlib
import re
import sys
import tempfile
import time

MARK = "This project has a Newo Flight Book"
LOG = "Implementation Log"
RULES = "nfb-sheet/references/project-tabs.md"
AWAY = 6 * 3600  # after such a break somebody else may have worked on the agent, and the harness may be newer
QUIET = 3  # so many messages of the user without a row are too many
CHANGES = {  # tools that change an agent, by their last name: the name of the connector differs from client to client
    "update_attribute", "update_attributes", "update_connector_settings", "reinstall_agent", "set_customer_attribute_value",
    "create_customer_attribute", "delete_customer_attribute", "create_connector", "update_connector", "delete_connector",
    "activate_project_version", "activate_registry_module", "write_project_version_files", "publish_project_version",
    "publish_version", "publish_test", "publish_to_staging", "promote_to_production", "rollback"}
NOT_A_CHANGE = re.compile(r"/(?:events?|analytics|chat|sessions?|logs?|search)\b", re.I)  # a POST that tests or reads
SHEET_READS = {"get_values", "get_spreadsheet"}
SHEET_WRITES = {"append_values", "update_values", "update_formulas", "update_spreadsheet", "batch_clear_values"}
CONTRACT = "Contract Design"
CONTRACT_RANGE = re.compile(r"^(?:'Contract Design'|Contract Design)!A(\d+)(?::[A-Z]+\d*)?$")
CONTRACT_STAMP = re.compile(r"^Read back on \d{4}-\d\d-\d\d from the contract installed on the agent at \d{4}-\d\d-\d\d \d\d:\d\d UTC\b")
STAMP = re.compile(r'''"'?\d{4}-\d\d-\d\d \d\d:\d\d''')  # the first cell of a log row; an apostrophe keeps it text in the sheet


def own_commands():
    """The patterns of the team's own scripts; a line that is empty, a comment or no regular expression is left out."""
    path = os.environ.get("NEWO_FLIGHT_BOOK_COMMANDS") or os.path.expanduser("~/.newo/flight-log-commands.txt")
    try:
        lines = pathlib.Path(path).read_text(encoding="utf-8").split("\n")
    except OSError:
        return []
    found = []
    for line in lines:
        if line.strip() and not line.startswith("#"):
            try:
                found.append(re.compile(line.strip()))
            except re.error:
                pass
    return found


def is_change(tool, data):
    if tool == "newo_request":
        method = str(data.get("method", "GET")).upper()
        return method in ("PUT", "PATCH") or (method == "POST" and not NOT_A_CHANGE.search(str(data.get("path", ""))))
    if tool == "Bash":
        command = str(data.get("command", ""))
        return any(p.search(command) for p in [re.compile(r"\bnewo (?:push|update-attribute|create-attribute)\b")] + own_commands())
    return tool in CHANGES


def is_install(tool, data):
    """Does the call install the contract? A write of the layer alone does not."""
    if tool == "newo_request":
        return bool(re.search(r"\b(?:project_publish_finish|cv2_install)\b", json.dumps(data.get("body"))))
    return tool == "reinstall_agent" or (tool == "Bash" and is_change(tool, data) and "install" in str(data.get("command", "")))


def response_objects(response):
    """The Sheets API result, including when MCP wraps it in a text block."""
    if isinstance(response, dict):
        yield response
        for key in ("content", "structuredContent", "result", "response", "data", "text"):
            if key in response:
                yield from response_objects(response[key])
    elif isinstance(response, list):
        for item in response:
            yield from response_objects(item)
    elif isinstance(response, str) and response.lstrip().startswith(("{", "[")):
        try:
            yield from response_objects(json.loads(response))
        except ValueError:
            pass


def contract_stamp(rows, offset):
    return 0 <= offset < len(rows) and bool(rows[offset]) and bool(CONTRACT_STAMP.match(str(rows[offset][0])))


def wrote_contract(tool, data, responses, book, events):
    """Recognize a successful write of the read-back line to A2 of the correct tab."""
    if not book:
        return False
    if tool == "update_values":
        target = CONTRACT_RANGE.fullmatch(str(data.get("range", "")))
        confirmed = any(CONTRACT_RANGE.fullmatch(str(r.get("updatedRange", ""))) and r.get("updatedRows", 0) >= 1 for r in responses)
        return bool(target and confirmed and contract_stamp(data.get("values", []), 2 - int(target[1])))
    if tool == "update_spreadsheet":
        sheet = next((e.split()[-1] for e in reversed(events) if e.startswith("contract tab %s " % book)), None)
        requests = data.get("requests", [])
        if sheet is None or not any(isinstance(r.get("replies"), list) and len(r["replies"]) == len(requests) for r in responses):
            return False
        for request in requests:
            update = request.get("updateCells", {})
            start = update.get("start") or update.get("range") or {}
            if str(start.get("sheetId")) != sheet or start.get("columnIndex", start.get("startColumnIndex", 0)) != 0:
                continue
            if not ({"*", "userEnteredValue", "userEnteredValue.stringValue"} & set(update.get("fields", "").split(","))):
                continue
            values = [[cell.get("userEnteredValue", {}).get("stringValue", "") for cell in row.get("values", [])] for row in update.get("rows", [])]
            if contract_stamp(values, 1 - start.get("rowIndex", start.get("startRowIndex", 0))):
                return True
    return False


def project_book(data, events, folder):
    """Use the target agent's bound book, or the one Flight Book read in a legacy session."""
    from build_gate import projects
    org = data.get("organization_id")
    builds = []
    for path in projects(folder):
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(state, dict):
            builds.append(state)
    matches = [state.get("book") for state in builds if org and org == state.get("org")]
    if matches:
        return matches[0] or ""
    if org and any(state.get("book") for state in builds):
        return ""
    books = {e[5:] for e in events if e.startswith("book ") and e[5:] not in ("", "None")}
    return next(iter(books)) if len(books) == 1 else ""


def after_tool(tool, data, response, events, folder):
    """What a finished tool call adds to the session's file."""
    if tool == "create_agent":
        return ["created"]
    if tool == "Skill":
        name = str(data.get("skill", "")).split(":")[-1]
        return ["skill " + name] if name.startswith("nfb-") else []
    responses = list(response_objects(response))
    if any(r.get("isError") or r.get("is_error") or r.get("error") or r.get("success") is False for r in responses):
        return []
    if is_install(tool, data):
        return ["change", "install", "install book " + project_book(data, events, folder)]
    if is_change(tool, data):
        return ["change"]
    book, sent = data.get("spreadsheetId") or data.get("spreadsheet_id"), json.dumps(data, ensure_ascii=False)
    notes = ["contract %s" % book] if wrote_contract(tool, data, responses, book, events) else []
    if tool == "get_spreadsheet" and book:
        for response in responses:
            for entry in response.get("sheets", []):
                props = entry.get("properties", {})
                if props.get("title") == CONTRACT and isinstance(props.get("sheetId"), int):
                    notes.append("contract tab %s %s" % (book, props["sheetId"]))
    if tool in SHEET_READS and LOG in sent:
        return ["read", "book %s" % book] + notes
    if tool in SHEET_WRITES and tool != "batch_clear_values" and STAMP.search(sent) and (LOG in sent or tool == "update_spreadsheet"):
        return ["row", "book %s" % book] + notes
    return (["sheet %s" % book] if tool in SHEET_WRITES and book else []) + notes


def last(events, name):
    return max((i for i, event in enumerate(events) if event == name), default=-1)


def works_with_a_book(events, folder):
    if any(e.startswith("book ") or (e.startswith("skill ") and e not in ("skill nfb-harness", "skill nfb-demo")) for e in events):
        return True
    for name in ("AGENTS.md", "CLAUDE.md"):
        try:
            if MARK in (pathlib.Path(folder) / name).read_text(encoding="utf-8", errors="replace"):
                return True
        except OSError:
            pass
    return False


def unlogged(events):
    """What was changed and is not in the log: 'the agent', 'the Flight Book', 'quiet' (nothing, but too many turns without a row) or ''."""
    books = {e[5:] for e in events if e.startswith("book ")}
    if last(events, "change") > max(last(events, "row"), last(events, "asked")):
        return "the agent"
    turn = events[last(events, "turn") + 1:]
    wrote = any(e.startswith("sheet ") and e[6:] in books for e in turn)
    if wrote and "row" not in turn and "asked" not in turn:
        return "the Flight Book"
    # Before the sheet is opened the rows go into session-log.md, which this hook does not see. Asked once, until a row is written.
    quiet = events[max(last(events, "row"), last(events, "asked")) + 1:].count("turn") >= QUIET
    return "quiet" if books and quiet and last(events, "quiet") <= last(events, "row") else ""


def old_contract(events, book=None):
    """The latest install's book still needs a successful Contract Design write."""
    at = last(events, "install")
    if at < 0 or "skill nfb-demo" in events:
        return False
    note = next(iter(events[at + 1:at + 2]), "")
    target = note[len("install book "):] if note.startswith("install book ") else ""
    return (book is None or book == target) and (not target or last(events, "contract " + target) < at)


def tools():
    """The module of the tools that keeps the proofs of each book."""
    folder = str(pathlib.Path(__file__).resolve().parent.parent / "tools")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    import book_state
    return book_state


def agent_of(data, events, folder):
    """The IDN of the agent that this call is about: named in the call, bound to its organization, or the one of the session's book."""
    for key in ("confirm_target", "target_customer_idn", "customer_idn"):
        if data.get(key):
            return str(data[key])
    from build_gate import projects
    org = data.get("target_organization_id") or data.get("organization_id")
    for path in projects(folder) if org else []:
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(state, dict) and org == state.get("org") and state.get("idn"):
            return str(state["idn"])
    return tools().of_book(project_book(data, events, folder)).get("idn", "")


def newer(events):
    """One line when a newer harness is published, once in a day of this session."""
    if last(events, "newer " + time.strftime("%Y-%m-%d")) >= 0:
        return ""
    try:
        tools()
        import stay_current
        text = stay_current.hint()
    except Exception:  # the log goes on without it
        return ""
    return text + " " if text else ""


def the_book(events, folder):
    """What is proven about the book of this session; {} when it has none, or several."""
    return {} if "skill nfb-demo" in events else tools().of_book(project_book({}, events, folder))


def book_gate(tool, data, events, folder):
    """Why a run of the test caller must wait for the Flight Book; '' when it may start."""
    if tool != "start_assessor_run" or data.get("check_only") or "skill nfb-demo" in events or not works_with_a_book(events, folder):
        return ""
    return tools().gate(agent_of(data, events, folder), len(data.get("cases") or []))


def proven(tool, data, response, events, new, folder):
    """Write an install and a Contract Design that shows it into the state of the agent. Returns what else to remember."""
    state = tools().of_book(data.get("spreadsheetId") or data.get("spreadsheet_id"))
    if "read" in new and tool == "get_values" and state:
        import tasks
        tools().save(state["idn"], tasks=tasks.waiting(tasks.rows_of(response)))
    if "row" in new and state.get("tasks"):  # an answer to a task closes it here too, until the next read
        import tasks
        said = json.dumps(data, ensure_ascii=False)
        tools().save(state["idn"], tasks=[t for t in state["tasks"] if not re.search(r"\b%s (?:%s)\b" % (t, "|".join(tasks.CLOSED + ("TAKEN", "WAITS", "QUESTION"))), said)])
    if "install" in new:
        tools().save(agent_of(data, events, folder), installed=int(time.time()))
    elif any(e.startswith("contract ") and not e.startswith("contract tab ") for e in new):
        tools().save(state.get("idn"), contract=int(time.time()))
    elif tool in SHEET_READS and state.get("installed"):  # written by a file: the read shows the time of the install
        stamps = re.findall(r"installed on the agent at (\d{4}-\d\d-\d\d \d\d:\d\d) UTC", json.dumps(response))
        if stamps and calendar.timegm(time.strptime(max(stamps), "%Y-%m-%d %H:%M")) >= state["installed"] - 300:
            tools().save(state["idn"], contract=int(time.time()))
            return ["contract " + state["book"]]
    return []


OFFER = ("This agent exists already, and %s. Before any other work offer the user two things in one question (nfb-health-check): the health check, which changes "
         "nothing in the agent, and bringing its Flight Book up to date; the check first is recommended. ")


def unchecked(data, events, folder):
    """Why the health check is offered before this agent is changed; '' for an agent that is being built, a demo, or after a fresh check."""
    if "created" in events or "skill nfb-demo" in events or "offered" in events or not any(e.startswith("skill ") for e in events):
        return ""
    from build_gate import projects
    org = data.get("target_organization_id") or data.get("organization_id")
    for path in projects(folder):
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(state, dict) and not state.get("done") and (not org or org == state.get("org")):
            return ""
    return tools().wants_check(tools().load(agent_of(data, events, folder)) if data else the_book(events, folder))


FORM = ("Every message to the user, in their language: one or two emoji, a kind word where it is earned. Before work of more than five minutes: how long "
        "it takes, as a range, and that they can do something else meanwhile. Every tab, case or row you name is a link to exactly that place. The "
        "last two lines are the memo: `Stage <n> of <N> · <name> | Step <n.k>, <k> of <K> in this stage · <name> | Stage <p>% done | "
        "[Implementation Plan](<link>)`, then one warm line. ")

TAB = ("Contract Design of the Flight Book does not show the contract that is installed now. Read the contract, its texts and the install "
       "report from the agent, write the tab with tools/contract_tab.py, and bring the Executive Summary up to date (nfb-sheet/references/bring-up-to-date.md). ")


def unlogged_text(events):
    """(what to ask for at the end of a turn, what to remember): Contract Design after an install, and the rows of the log."""
    what, tab = unlogged(events), old_contract(events) and last(events, "asked-tab") < last(events, "install")
    if tab:
        return [TAB.strip()] + ["Write the rows of this turn into the %s too (%s)." % (LOG, RULES)] * bool(what), ["asked-tab"] + ["asked"] * bool(what)
    if what == "quiet":
        return ["The last %d messages of the user have no row in the %s. Append them now in one call, in English, with your answers (%s)."
                % (QUIET, LOG, RULES)], ["asked", "quiet"]
    if what:
        return ["%s was changed and the %s has no row about it. Append the rows of this turn now: the user's message, and what you changed, in "
                "English (%s)." % (what[0].upper() + what[1:], LOG, RULES)], ["asked"]
    return [], []


def open_tabs(state, events):
    """Once for each run and each check: the tabs that nobody has looked at since the last run, or that the check found wrong."""
    check, ran = state.get("check") or {}, state.get("ran", 0)
    mark = "asked-book %d" % max(ran, check.get("at", 0))
    if mark in events or not (ran > check.get("at", 0) or check.get("fix")):
        return "", ""
    if ran > check.get("at", 0):
        return "The Flight Book was not checked after the last test run: bring all tabs up to date and run tools/book_check.py check (nfb-sheet/references/bring-up-to-date.md).", mark
    return "The last check of the Flight Book found these tabs wrong: %s. Repair them and check again, or name them to the user with the reason." % ", ".join(check["fix"]), mark


def without_memo(state, events, message):
    """Once for each message of the user: the answer has no link to the book, or no percent."""
    if not message or not state.get("book") or last(events, "asked-memo") > last(events, "turn") or (state["book"] in message and "%" in message):
        return "", ""
    return ("Your last message has no memo with the percent and the links to the Flight Book. Send only what is missing, do not repeat the message: "
            "the memo line and one warm line. " + tools().memo(state).replace("\n", " ")), "asked-memo"


def deny(why):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why.strip()}}


def answer(event, events, folder):
    """(the reply for Claude Code or None, what to remember)"""
    kind, tool, data = event.get("hook_event_name"), str(event.get("tool_name", "")).split("__")[-1], event.get("tool_input") or {}
    if kind == "PostToolUse":
        new = after_tool(tool, data, event.get("tool_response"), events, folder)
        try:
            new += proven(tool, data, event.get("tool_response"), events, new, folder)
        except Exception:  # the log goes on without the proof
            pass
        return None, new
    if kind == "SessionStart":
        # after a compaction the log is no longer in the context
        return None, ["compact"] if events and event.get("source", "compact") == "compact" else []
    old = unchecked(data, events, folder) if kind == "PreToolUse" and is_change(tool, data) else ""
    old = OFFER % old + "The user has answered this already: repeat the call as it is. " if old else ""
    if not works_with_a_book(events, folder):
        return (deny("Newo Flight Book: " + old), ["offered"]) if old else (None, [])
    known = max(last(events, "read"), last(events, "row")) > last(events, "compact")
    first = "" if "skill nfb-harness" in events else "Load the skill nfb-harness first. "
    if kind == "UserPromptSubmit":
        text = first + ("" if known else "The %s was not read in this session yet: read it to the end before any change. " % LOG)
        text += newer(events)
        why = unchecked({}, events, folder) if "told" not in events and any(e.startswith("book ") for e in events) else ""
        text += OFFER % why if why else ""
        text += FORM + tools().memo(the_book(events, folder)).replace("\n", " ") + " Write this turn into the %s, always in English: this message before real work, at the end your reply with what was done, what came out and what failed (%s)." % (LOG, RULES)
        return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": "Newo Flight Book: " + text}}, ["turn"] + ["told"] * bool(why)
    if kind == "PreToolUse" and is_change(tool, data) and not known and last(events, "refused") <= last(events, "compact"):
        why = old + ("%sRead the %s of this agent's Flight Book to the end: somebody else may have changed the agent since, and your change "
               "must not undo theirs. Then repeat the call. The agent has no Flight Book: repeat the call as it is." % (first, LOG))
        return deny(why), ["refused"] + ["offered"] * bool(old)
    if old:
        return deny("Newo Flight Book: " + old), ["offered"]
    if kind == "PreToolUse" and is_install(tool, data) and old_contract(events, project_book(data, events, folder)) and last(events, "asked-tab") > max(last(events, "install"), last(events, "refused-tab")):
        why = TAB + "Then install. The sheet cannot be written now: say so to the user, log it, and repeat the call as it is."
        return deny(why), ["refused-tab"]
    if kind == "Stop" and not event.get("stop_hook_active"):
        ask, new = unlogged_text(events)
        state = the_book(events, folder)
        for text, mark in (open_tabs(state, events), without_memo(state, events, str(event.get("last_assistant_message") or ""))):
            ask, new = ask + [text] * bool(text), new + [mark] * bool(text)
        if ask:
            return {"decision": "block", "reason": " ".join(ask + ["No Flight Book for this agent: say so in one line and end the turn."])}, new
    return None, []


def with_the_build(event, reply, events=()):
    """The answer of the log, completed by the gate of the build."""
    kind, folder = event.get("hook_event_name"), event.get("cwd") or "."
    if kind not in ("PreToolUse", "SessionStart") or reply:
        return reply
    try:
        import build_gate
        if kind == "SessionStart":
            text = build_gate.summary(folder)
            text = "Newo Flight Book, where the build stands:\n" + text if text else ""
            if works_with_a_book(events, folder) and "skill nfb-demo" not in events:
                text += "\nNewo Flight Book. " + FORM + tools().memo(the_book(events, folder))
            return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": text.strip()}} if text else None
        tool, data = str(event.get("tool_name", "")).split("__")[-1], event.get("tool_input") or {}
        why = build_gate.refusal(tool, data, folder) or book_gate(tool, data, events, folder)
        return {"hookSpecificOutput": {"hookEventName": kind, "permissionDecision": "deny", "permissionDecisionReason": why}} if why else None
    except (Exception, SystemExit):  # a broken file must not stop the work
        return None


def main():
    event = json.load(sys.stdin)
    folder = pathlib.Path(os.environ.get("CLAUDE_PLUGIN_DATA") or pathlib.Path(tempfile.gettempdir()) / "newo-flight-book") / "flight-log"
    path = folder / (re.sub(r"[^\w-]", "", str(event.get("session_id", ""))) + ".txt")
    events = path.read_text(encoding="utf-8").split("\n") if path.exists() else []
    events = [e for e in events if e]
    new_day = []
    if events and event.get("hook_event_name") == "UserPromptSubmit" and time.time() - path.stat().st_mtime > AWAY:
        new_day = ["compact"]  # as after a compaction: the log and the skill of the stage are read again
        events += new_day
    reply, new = answer(event, events, event.get("cwd") or ".")
    reply = with_the_build(event, reply, events)
    if event.get("hook_event_name") == "UserPromptSubmit" and new:
        new = new_day + new + ["newer " + time.strftime("%Y-%m-%d")]
    if new:
        folder.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            for old in folder.glob("*.txt"):
                if time.time() - old.stat().st_mtime > 14 * 86400:
                    old.unlink()
        with open(path, "a", encoding="utf-8") as file:  # one short write: tool calls that run side by side do not lose lines
            file.write("\n".join(new) + "\n")
    if reply:
        print(json.dumps(reply))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a hook must never stop the work
        pass
    sys.exit(0)

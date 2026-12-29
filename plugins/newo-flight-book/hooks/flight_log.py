#!/usr/bin/env python3
"""Claude Code hook: the Implementation Log is read before the first change and written in the same turn.

It reads one hook event from stdin and may answer with JSON on stdout:
- UserPromptSubmit: one line that reminds of the log;
- PreToolUse of a tool that changes an agent: refused once, while the log was not read in this session;
- the same call, or a test run, while the gate of tools/build.py is closed: refused with what is missing (build_gate.py);
- SessionStart: the state of the build, when the folder has one;
- an install, once, while Contract Design does not show the install before it and somebody was asked for it at the end of a turn;
- Stop: the turn does not end, once, when a contract was installed and Contract Design was not written after it;
- Stop: the turn does not end, once, when something was changed and the log has no row after it, or when QUIET turns left none
  in a log that was opened in this session.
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
STAMP = re.compile(r'"\d{4}-\d\d-\d\d \d\d:\d\d')  # the first cell of a log row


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


TAB = ("Contract Design of the Flight Book does not show the contract that is installed now. Read the contract, its texts and the install "
       "report from the agent, write the tab with tools/contract_tab.py, and bring the Executive Summary up to date (nfb-sheet/references/bring-up-to-date.md). ")


def answer(event, events, folder):
    """(the reply for Claude Code or None, what to remember)"""
    kind, tool, data = event.get("hook_event_name"), str(event.get("tool_name", "")).split("__")[-1], event.get("tool_input") or {}
    if kind == "PostToolUse":
        return None, after_tool(tool, data, event.get("tool_response"), events, folder)
    if kind == "SessionStart":
        # after a compaction the log is no longer in the context
        return None, ["compact"] if events and event.get("source", "compact") == "compact" else []
    if not works_with_a_book(events, folder):
        return None, []
    known = max(last(events, "read"), last(events, "row")) > last(events, "compact")
    first = "" if "skill nfb-harness" in events else "Load the skill nfb-harness first. "
    if kind == "UserPromptSubmit":
        text = first + ("" if known else "The %s was not read in this session yet: read it to the end before any change. " % LOG)
        text += "Write this turn into the %s, always in English: this message before real work, at the end your reply with what was done, what came out and what failed (%s)." % (LOG, RULES)
        return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": "Newo Flight Book: " + text}}, ["turn"]
    if kind == "PreToolUse" and is_change(tool, data) and not known and last(events, "refused") <= last(events, "compact"):
        why = ("%sRead the %s of this agent's Flight Book to the end: somebody else may have changed the agent since, and your change "
               "must not undo theirs. Then repeat the call. The agent has no Flight Book: repeat the call as it is." % (first, LOG))
        return {"hookSpecificOutput": {"hookEventName": kind, "permissionDecision": "deny", "permissionDecisionReason": why}}, ["refused"]
    if kind == "PreToolUse" and is_install(tool, data) and old_contract(events, project_book(data, events, folder)) and last(events, "asked-tab") > max(last(events, "install"), last(events, "refused-tab")):
        why = TAB + "Then install. The sheet cannot be written now: say so to the user, log it, and repeat the call as it is."
        return {"hookSpecificOutput": {"hookEventName": kind, "permissionDecision": "deny", "permissionDecisionReason": why}}, ["refused-tab"]
    if kind == "Stop" and not event.get("stop_hook_active"):
        what = unlogged(events)
        tab = old_contract(events) and last(events, "asked-tab") < last(events, "install")
        if tab:
            also = "Write the rows of this turn into the %s too (%s). " % (LOG, RULES) if what else ""
            return {"decision": "block", "reason": TAB + also + "No Flight Book for this agent: say so in one line and end the turn."}, ["asked-tab"] + (["asked"] if what else [])
        if what:
            if what == "quiet":
                return {"decision": "block", "reason": "The last %d messages of the user have no row in the %s. Append them now in one call, in English, with your "
                        "answers (%s). No Flight Book for this agent: say so in one line and end the turn." % (QUIET, LOG, RULES)}, ["asked", "quiet"]
            return {"decision": "block", "reason": "%s was changed and the %s has no row about it. Append the rows of this turn now: the user's "
                    "message, and what you changed, in English (%s). No Flight Book for this agent: say so in one line and end the turn."
                    % (what[0].upper() + what[1:], LOG, RULES)}, ["asked"]
    return None, []


def with_the_build(event, reply):
    """The answer of the log, completed by the gate of the build."""
    kind, folder = event.get("hook_event_name"), event.get("cwd") or "."
    if kind not in ("PreToolUse", "SessionStart") or reply:
        return reply
    try:
        import build_gate
        if kind == "SessionStart":
            text = build_gate.summary(folder)
            return {"hookSpecificOutput": {"hookEventName": kind, "additionalContext": "Newo Flight Book, where the build stands:\n" + text}} if text else None
        why = build_gate.refusal(str(event.get("tool_name", "")).split("__")[-1], event.get("tool_input") or {}, folder)
        return {"hookSpecificOutput": {"hookEventName": kind, "permissionDecision": "deny", "permissionDecisionReason": why}} if why else None
    except (Exception, SystemExit):  # a broken file must not stop the work
        return None


def main():
    event = json.load(sys.stdin)
    folder = pathlib.Path(os.environ.get("CLAUDE_PLUGIN_DATA") or pathlib.Path(tempfile.gettempdir()) / "newo-flight-book") / "flight-log"
    path = folder / (re.sub(r"[^\w-]", "", str(event.get("session_id", ""))) + ".txt")
    events = path.read_text(encoding="utf-8").split("\n") if path.exists() else []
    reply, new = answer(event, [e for e in events if e], event.get("cwd") or ".")
    reply = with_the_build(event, reply)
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

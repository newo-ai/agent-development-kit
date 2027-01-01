"""What is proven about a Flight Book, and what is still open. The tools write the proof themselves; nobody can write a reason instead.

One small file for each agent, ~/.newo/flight-book/<IDN>.json: times, numbers, the names of open tabs, the ID of the sheet and of
its tabs. Never a value, a setting, a dialog or a name of a caller. Another place: NEWO_FLIGHT_BOOK_STATE.

Who writes      sheet_sync.py links (the call links), book_check.py check (all tabs, progress, current step), health_check.py --agent
                (the settings), hooks/flight_log.py (an install, Contract Design)
Who asks        chat_run.py run and hooks/flight_log.py: gate() before a test run, memo() for the last lines of a message

  python3 book_state.py <IDN>      what is open, and the links to the tabs
Standard library only. Python 3.8 or newer.
"""
import json
import os
import pathlib
import re
import sys
import time

FEW = 3        # so many cases are a retest; more are a run
RETESTS = 6    # so many retested cases may pass before the book must be right again
MONTH = 30 * 86400
PATIENCE = 3   # so many times a run is refused for the same reason; then it goes on, and the user sees what is open
IDN = re.compile(r"[A-Z0-9]{1,8}_[A-Za-z0-9_-]{4,40}")
TOOL = "python3 <plugin folder>/tools/"


def place():
    return pathlib.Path(os.environ.get("NEWO_FLIGHT_BOOK_STATE") or pathlib.Path.home() / ".newo" / "flight-book")


def load(idn):
    try:
        state = json.loads((place() / (idn + ".json")).read_text(encoding="utf-8")) if IDN.fullmatch(idn or "") else {}
    except (OSError, ValueError):
        state = {}
    return state if isinstance(state, dict) else {}


def save(idn, **facts):
    """Add these facts; None and "" change nothing. A computer that cannot write the file still does the work."""
    state = load(idn)
    if IDN.fullmatch(idn or ""):
        state.update({key: value for key, value in facts.items() if value not in (None, "")}, idn=idn)
        try:
            place().mkdir(parents=True, exist_ok=True)
            new = place() / (idn + ".%d.tmp" % os.getpid())
            new.write_text(json.dumps(state, indent=1), encoding="utf-8")
            os.replace(new, place() / (idn + ".json"))
        except OSError:
            pass
    return state


def of_book(book):
    """The state of the agent whose Flight Book this is."""
    for path in sorted(place().glob("*.json")) if book else []:
        state = load(path.stem)
        if state.get("book") == book:
            return state
    return {}


def harness():
    """The version of this copy of the harness."""
    import stay_current
    return stay_current.version()


def wants_check(state):
    """Why an agent that exists should have a health check before anything else; '' when the last one still says enough."""
    health = state.get("health") or {}
    if not health:
        return "no health check by this harness is known here"
    if str(health.get("harness", "")).split(".")[:2] != harness().split(".")[:2]:  # a new version knows new mistakes; a repaired one does not
        return "the last health check was made by %s, this harness is %s" % (health.get("harness") or "an older harness", harness())
    return "the last health check is older than a month" if time.time() - health.get("at", 0) > MONTH else ""


def book_id(text):
    """The ID of the sheet in a saved read or in a link, or ""."""
    found = re.search(r'spreadsheetId\\*"\s*:\s*\\*"([\w-]{20,})', text) or re.search(r"/spreadsheets/d/([\w-]{20,})", text)
    return found[1] if found else ""


def tabs_of(sheets):
    props = [s.get("properties", {}) for s in sheets]
    return {p["title"]: p["sheetId"] for p in props if "title" in p and isinstance(p.get("sheetId"), int)}


def debts(state, run=True):
    """[(the open tab or check, what to do)]. run: before a run of many cases; else only what every test needs."""
    links, health, check, out = state.get("links") or {}, state.get("health") or {}, state.get("check") or {}, []
    installed = state.get("installed", 0)
    if not links or links.get("open"):
        out.append(("the call links in Test Cases", "%ssheet_sync.py links (its first lines name the read), write its requests, read again, run it again: \"0 cells to write\"" % TOOL))
    if not health:
        out.append(("the settings check", "%shealth_check.py settings.json --connectors connectors.json --agent <IDN> --book <link>" % TOOL))
    elif run and health.get("red"):
        out.append(("%d RED of the settings check" % health["red"], "repair each one as the check says, read the settings again, %shealth_check.py ... --agent <IDN> --book <link>. "
                    "A RED that belongs to the user's side or to Newo: tell the user" % TOOL))
    if health and not health.get("link"):
        out.append(("the link to this Flight Book in the agent", "write it into project_attributes_agent_flight_book_url, read the settings again, %shealth_check.py ... --agent <IDN> --book <link>" % TOOL))
    if run and health and installed > health.get("at", 0):
        out.append(("the settings check after the last install", "%shealth_check.py ... --agent <IDN> --book <link>" % TOOL))
    if run and installed > state.get("contract", 0):
        out.append(("Contract Design and Scenario Blocks", "both tabs show the contract before the last install: contract_tab.py, write them, then book_check.py check ... --report"))
    if run and state.get("ran", 0) > check.get("at", 0):
        out.append(("the check of all tabs after the last run", "%sbook_check.py check (nfb-sheet/references/bring-up-to-date.md), and repair what it names" % TOOL))
    return out


def gate(idn, cases):
    """Before a test of so many cases: '' when it may start, else what must be done first. Counts the runs and the refusals."""
    state = load(idn)
    small = cases <= FEW and bool(state.get("tested")) and state.get("retests", 0) + cases <= RETESTS
    left = debts(state, not small)
    now, names = int(time.time()), [name for name, _ in left]
    refused = state.get("refused") or {}
    times = refused.get("times", 0) + 1 if refused.get("names") == names else 1
    if left and times <= PATIENCE:
        save(idn, refused={"names": names, "times": times})
        return ("The Flight Book of %s is not up to date, so this test waits. Do now, without asking the user:\n%s\nThen repeat the call. A line in the log "
                "does not open it: the tools write the proof themselves. You cannot do one of these: tell the user which one and why."
                % (idn or "this agent", "\n".join("- %s: %s" % line for line in left)))
    save(idn, tested=now, retests=state.get("retests", 0) + cases if small else 0, ran=state.get("ran") if cases <= FEW else now,
         refused={}, owed=names)
    return ""


def still_open(state):
    """The names of what is open, for the user: a run that went on without it, and tabs that the last check found wrong."""
    names = [name for name, _ in debts(state)] if state.get("tested") else []
    names += ["the task %s in the Implementation Log" % ident for ident in state.get("tasks") or []]
    seen = (state.get("check") or {}).get("harness")
    if seen and seen != harness():
        names.append("the look of all tabs after the update of the harness from %s to %s (book_check.py check ... --report)" % (seen, harness()))
    return names + ["the tab " + tab for tab in (state.get("check") or {}).get("fix", [])]


def link(state, tab="", cells=""):
    book = state.get("book")
    gid = (state.get("tabs") or {}).get(tab)
    return "" if not book else "https://docs.google.com/spreadsheets/d/%s/edit%s" % (book, "" if gid is None else "#gid=%s%s" % (gid, "&range=" + cells if cells else ""))


def memo(state):
    """What the last lines of the next message need: the step, the percent, the links. Said by the tools and by the hook."""
    if not state.get("book"):
        return ""
    tabs = state.get("tabs") or {}
    lines = ["Known from the book: step %s, %s of the project done." % (state.get("step") or "?", state.get("progress") or "?"),
             "Flight Book: %s%s" % (link(state), ". Tabs, as #gid=: " + ", ".join("%s %s" % pair for pair in tabs.items()) if tabs else "")]
    left = still_open(state)
    if left:
        lines.append("Open in the Flight Book, repair it or name it to the user: %s." % ", ".join(left))
    return "\n".join(lines)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    state = load(sys.argv[1])
    left = debts(state)
    print("\n".join("OPEN  %s: %s" % line for line in left) or "Nothing is open.")
    print(memo(state) or "The sheet is not known yet: book_check.py check or sheet_sync.py links with spreadsheetId in the read.")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())

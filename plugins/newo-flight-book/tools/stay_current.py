#!/usr/bin/env python3
"""Is this copy of the harness the published one? The harness changes almost every day; a session may live for weeks.

  python3 stay_current.py                      one line: current, or what is newer and how to get it here
  python3 stay_current.py install <folder>     put the harness into a project folder for Codex, Antigravity and other clients:
                                               <folder>/.agents/skills/nfb-* and <folder>/.agents/tools. Run it again to update.

The published version is read once in 12 hours for each computer, so the first command may be called at every start.
"install" replaces only the folders and files of the harness itself. It never touches the project's own files.
Off (no look at the published version): NEWO_FLIGHT_BOOK_UPDATES=off. Standard library only. Python 3.8 or newer.
"""
import io
import json
import os
import pathlib
import re
import shutil
import sys
import time
import urllib.request
import zipfile

import book_state

REPO = "newo-ai/agent-development-kit"
PUBLISHED = "https://raw.githubusercontent.com/%s/main/.claude-plugin/marketplace.json" % REPO
ARCHIVE = "https://codeload.github.com/%s/zip/refs/heads/main" % REPO
PLUGIN = "plugins/newo-flight-book/"
EVERY = 12 * 3600
HERE = pathlib.Path(__file__).resolve().parent.parent
LINE = "This project has a Newo Flight Book: load the skill `nfb-harness` first, before you read or change the agent or the sheet."


def number(text):
    return tuple(int(n) for n in re.findall(r"\d+", text or "")[:3])


def version(here=HERE):
    """The version of this copy: the plugin's manifest, or the skill when only the folders were copied. '' when unknown."""
    try:
        return json.loads((here / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        pass
    try:
        text = (here / "skills" / "nfb-harness" / "references" / "about.md").read_text(encoding="utf-8")
        return re.search(r"Harness version: ([\d.]+)", text)[1]
    except (OSError, TypeError):
        return ""


def memory():
    return book_state.place() / "harness-version.txt"  # not .json: those are the agents


def published(now=None, fetch=None):
    """The published version, read at most once in EVERY seconds. '' when it cannot be read; the work goes on."""
    now = time.time() if now is None else now
    try:
        at, known = memory().read_text(encoding="utf-8").split()
        if 0 <= now - int(at) < EVERY:
            return "" if known == "-" else known
    except (OSError, ValueError):
        pass
    if os.environ.get("NEWO_FLIGHT_BOOK_UPDATES") == "off":
        return ""
    try:
        data = json.loads((fetch or get)(PUBLISHED))
        found = next(p["version"] for p in data["plugins"] if p["name"] == "newo-flight-book")
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        found = ""
    try:
        memory().parent.mkdir(parents=True, exist_ok=True)
        memory().write_text("%d %s" % (now, found or "-"), encoding="utf-8")
    except OSError:
        pass
    return found


def get(url):
    with urllib.request.urlopen(url, timeout=4 if url == PUBLISHED else 60) as answer:
        return answer.read()


def how(here=HERE):
    """How this copy is updated, by the place where it lies."""
    if here.name == ".agents":
        return "python3 %s install %s" % (here / "tools" / "stay_current.py", here.parent)
    root = here.parent.parent
    if (root / ".git").exists():
        return "git -C %s pull --ff-only" % root
    if (root / "AGENTS.md").exists() and (root / "docs").is_dir():
        return "this is an unpacked ZIP of the ADK: python3 %s install <the project folder>, and open the project folder instead" % (here / "tools" / "stay_current.py")
    return ("claude plugin marketplace update newo && claude plugin update newo-knowledge@newo && claude plugin update newo-flight-book@newo; "
            "then the user types /reload-plugins, or opens a new session and says: Continue <agent>")


def hint(now=None, fetch=None, here=HERE):
    """'' when this copy is the published one, newer, or nothing can be said."""
    mine, theirs = version(here), published(now, fetch)
    if not mine or not theirs or number(theirs) <= number(mine):
        return ""
    return ("Harness %s is published, this copy is %s. Offer the user the update now in one line, and after a yes run: %s. After the update read nfb-harness "
            "and the skill of the current stage again, and check the look of the Flight Book (book_check.py check)." % (theirs, mine, how(here)))


def install(folder, fetch=get):
    """Copy skills and tools of the published harness into <folder>/.agents. The new files are complete before the old ones go."""
    folder = pathlib.Path(folder).expanduser().resolve()
    if (folder / PLUGIN).is_dir():
        raise ValueError("%s is a copy of the ADK itself: it is updated with Git, not with this command" % folder)
    with zipfile.ZipFile(io.BytesIO(fetch(ARCHIVE))) as archive:
        wanted = {}
        for name in archive.namelist():
            inside = name.split("/", 1)[-1]
            if inside.startswith((PLUGIN + "skills/nfb-", PLUGIN + "tools/")) and not name.endswith("/"):
                parts = pathlib.PurePosixPath(inside[len(PLUGIN):]).parts
                if ".." in parts or "\\" in inside:
                    raise ValueError("the archive holds a path that leaves its folder: " + name)
                wanted[parts] = archive.read(name)
    if ("skills", "nfb-harness", "SKILL.md") not in wanted:
        raise ValueError("the archive holds no harness")
    agents = folder / ".agents"
    new = agents / "nfb-new"
    shutil.rmtree(new, ignore_errors=True)
    for parts, content in wanted.items():
        path = new.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    skills = agents / "skills"
    skills.mkdir(parents=True, exist_ok=True)
    for old in skills.glob("nfb-*"):
        shutil.rmtree(old)
    for fresh in (new / "skills").iterdir():
        shutil.move(str(fresh), str(skills / fresh.name))
    (agents / "tools").mkdir(exist_ok=True)
    for fresh in (new / "tools").iterdir():  # a tool of the project itself in this folder stays
        os.replace(fresh, agents / "tools" / fresh.name)
    shutil.rmtree(new)
    for name in ("AGENTS.md", "CLAUDE.md"):
        path = folder / name
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if LINE not in text:
            path.write_text(text + ("\n\n" if text.strip() else "") + LINE + "\n", encoding="utf-8")
    return version(agents)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(argv) == 2 and argv[0] == "install":
        try:
            print("Harness %s is in %s. Now read .agents/skills/nfb-harness/SKILL.md there (again)." % (install(argv[1]), pathlib.Path(argv[1]) / ".agents"))
            return 0
        except (OSError, ValueError, zipfile.BadZipFile) as error:
            print("Not installed: %s" % error)
            return 1
    if argv:
        print(__doc__)
        return 2
    print(hint() or "Harness %s: nothing newer is known." % (version() or "of an unknown version"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

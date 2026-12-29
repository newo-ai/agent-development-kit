"""The gate of tools/build.py for Claude Code: a closed install or test run is refused with what is missing.

flight_log.py calls it. It looks only for a build.json that belongs to the agent of the call: in the current folder, in
projects/<name>/ and in work/<name>/. No such file: no answer, the work goes on. After a compaction, and at the start of a
session, it gives the coding agent the state of the build, so that nobody has to remember it.
Standard library only. Python 3.8 or newer.
"""
import json
import pathlib
import re
import shlex
import sys

TOOLS = pathlib.Path(__file__).resolve().parent.parent / "tools"
LAYER = "cv2_contract_org_layer"
A_FEW = 3  # so many calls of the test caller are a smoke test, more are the full run


def projects(folder):
    folder = pathlib.Path(folder)
    found = [folder / "build.json"] + sorted(folder.glob("projects/*/build.json")) + sorted(folder.glob("work/*/build.json"))
    return [path for path in found if path.is_file()]


def asks_for(tool, data):
    """(what, the organization or the IDN) when the call installs or tests; else ('', '')."""
    org = data.get("organization_id") or ""
    if tool == "reinstall_agent" or (tool == "update_attribute" and LAYER in str(data.get("idn"))):
        return "install", org
    if tool == "update_attributes" and any(LAYER in str(u.get("idn")) for u in data.get("updates") or [] if isinstance(u, dict)):
        return "install", org
    if tool == "newo_request" and re.search(r"\b(?:project_publish_finish|cv2_install)\b", json.dumps(data.get("body"))):
        return "install", org
    if tool == "start_assessor_run" and not data.get("check_only"):
        target = data.get("target_organization_id") or data.get("target_customer_idn") or data.get("confirm_target") or ""
        return ("full" if len(data.get("cases") or []) > A_FEW else "test"), target
    if tool == "Bash" and re.search(r"chat_run\.py[\"']?\s+run\b", str(data.get("command", ""))):
        words = shlex.split(str(data["command"]).replace("\n", " "))
        few = any(word.split("=")[0] in ("--smoke", "--only", "--failed", "--tool") for word in words)
        idn = next((words[i + 1] for i, word in enumerate(words[:-1]) if word == "--customer"), "")
        return ("test" if few else "full"), idn
    return "", ""


def refusal(tool, data, folder):
    """The reason why this call must wait; empty when it may go on."""
    what, target = asks_for(tool, data)
    if not what or not target:
        return ""
    for path in projects(folder):
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(state, dict) or target not in (state.get("org"), state.get("idn")):
            continue
        sys.path.insert(0, str(TOOLS))
        import build
        project = build.Project(path.parent)
        number, missing, then = build.look(project)
        closed = build.gate(project, what, number)
        if closed:
            return ("%s: step %d of %d, %s, is not ready. %s. Next: %s. Only with a reason that stands in the Implementation Log: "
                    "build.py open %s --why \"...\"" % (closed, number, len(build.STEPS), build.STEPS[number - 1], "; ".join(missing[:5]), then, what))
        return ""
    return ""


def summary(folder):
    """The state of the build in a few lines, for a session that does not remember it."""
    out = []
    for path in projects(folder)[:3]:
        sys.path.insert(0, str(TOOLS))
        import build
        project = build.Project(path.parent)
        if project.state.get("done"):
            continue
        number, missing, then = build.look(project)
        out.append("%s (%s), folder %s: %s" % (project.state.get("name"), project.state.get("idn"), path.parent, (
            "all steps of the build are done" if number > len(build.STEPS) else "step %d of %d, %s. Not ready: %s. Next: %s" % (
                number, len(build.STEPS), build.STEPS[number - 1], "; ".join(missing[:4]), then))))
    return "\n".join(out)

#!/usr/bin/env python3
"""The list of questions of an interview agent (sample interview/fixed-questions), checked before it goes into the account.

  python3 interview_plan.py contract/project_settings.json      or a file that holds only the plan

A plan that is not right ends every interview with the technical closing, before the first question. RED must be repaired, LOOK is
decided by you. samples.py check runs it too. Standard library only. Python 3.8 or newer.
"""
import json
import pathlib
import re
import sys

SET = "project_attributes_setting_interview_"
PLAN, TYPES = SET + "test_plan", SET + "followup_types"
LONG = 45  # words: what a person can keep in mind while it is read out


def plans(value):
    """[(name, plan)] of one plan, or of a plan for each caller's number."""
    data = json.loads(value) if isinstance(value, str) else value
    if not isinstance(data, dict):
        raise ValueError("not an object")
    if "byCaller" in data or "default" in data:
        rows = [("default", data.get("default"))] if data.get("default") else []
        rows += [("the number ending in %s" % str(number)[-4:], one) for number, one in (data.get("byCaller") or {}).items()]
        return [(name, (one or {}).get("plan") or {}) for name, one in rows]
    return [("the plan", data)]


def whole(value):
    return str(value).strip().isdigit() and not isinstance(value, bool)


def check(value, types=""):
    """[(RED or LOOK, text)]"""
    try:
        found = plans(value)
    except ValueError as error:
        return [("RED", "the plan cannot be read: %s" % error)]
    out = [] if found else [("RED", "there is no plan")]
    wanted = {t.strip() for t in str(types).split(",") if t.strip()}
    for name, plan in found:
        questions = plan.get("questions")
        if plan.get("action") == "end_interview":
            continue
        if not isinstance(questions, list) or not questions:
            out.append(("RED", "%s: no questions" % name))
            continue
        if str(plan.get("totalQuestions")).strip() != str(len(questions)):
            out.append(("RED", "%s: totalQuestions is %s, the list has %d" % (name, plan.get("totalQuestions"), len(questions))))
        for place, q in enumerate(questions, 1):
            text = str((q if isinstance(q, dict) else {}).get("questionText") or "").strip()
            if not text or str(q.get("questionNumber") or "").strip() == "":
                out.append(("RED", "%s: question %d has no text or no number" % (name, place)))
            elif re.search(r"<[^<>\n]{2,80}>", text):
                out.append(("RED", "%s: question %d is not filled in" % (name, place)))
            elif len(text.split()) > LONG:
                out.append(("LOOK", "%s: question %d has %d words; read it aloud once, and split or shorten it with the owner" % (name, place, len(text.split()))))
        for key in ("durationMinutes", "maxAiFollowUps", "maxAiFollowUpsPerAnswer"):
            if plan.get(key) not in (None, "") and not whole(plan[key]):
                out.append(("RED", "%s: %s is no whole number" % (name, key)))
        on = str(plan.get("aiFollowUpsEnabled")).strip().lower() == "true" and all(whole(plan.get(k)) and int(plan[k]) for k in ("maxAiFollowUps", "maxAiFollowUpsPerAnswer"))
        if on and "all" not in wanted and not wanted & {str(q.get("questionType") or "").strip() for q in questions if isinstance(q, dict)}:
            out.append(("LOOK", "%s: follow-ups are on, but no question has a type of %s" % (name, TYPES)))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    lines = check(data[PLAN], data.get(TYPES, "")) if PLAN in data else check(data, "all")
    for level, text in lines:
        print("%-4s %s" % (level, text))
    red = sum(level == "RED" for level, _ in lines)
    print("%d RED, %d LOOK" % (red, len(lines) - red))
    return int(bool(red))


if __name__ == "__main__":
    sys.exit(main())

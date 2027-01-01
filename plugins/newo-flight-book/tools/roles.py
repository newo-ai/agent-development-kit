#!/usr/bin/env python3
"""Who is who in a family of agents: the three official roles, in the name of the account and in the Agents tab of the Flight Book.

  PROD     the agent for the business's real callers
  RC       the release candidate: finished and tested, frozen, waits for the customer's acceptance, then it becomes PROD
  STAGE    the agent that is built and changed; nobody outside the project calls it

Outside the line: DEMO, RETIRED (both in the name too), SOURCE, REFERENCE (the Agents tab only). The rules: skills/nfb-harness/references/roles.md

  python3 roles.py "Harbor Grill - reservations [test]" --role STAGE      is the name right? If not, the right one
Standard library only. Python 3.8 or newer.
"""
import argparse
import re
import sys

LINE, NAMED = ("PROD", "RC", "STAGE"), ("DEMO", "RETIRED")
ALL = LINE + NAMED + ("SOURCE", "REFERENCE")
TAG = re.compile(r"\s*[\[<]([^\]>]*)[\]>]")
OLD = (  # what people write, and the role it usually means; a guess, the person who knows the account confirms it
    ("RC", r"release[ -]?candidate|rc\d*"),
    ("STAGE", r"pre-?prod(uction)?|staging|stage|stg|bench|stand|tests?|testing|test(ed)? agent|test (copy|clone)|dev(elopment)?|sandbox|work|clone|uat"),
    ("PROD", r"prod(uction)?( agent)?|live"),
    ("RETIRED", r"retired|old|archive[d]?"),
    ("DEMO", r"demo( agent)?"))


def meant(text):
    """The role that a word of the past usually means, or ''."""
    return next((role for role, words in OLD if re.fullmatch(words, str(text).strip(), re.I)), "")


def tags(name):
    """The roles that stand in the name as they should: [PROD], in capitals and square brackets."""
    return [role for role in re.findall(r"\[([^\]]*)\]", str(name)) if role in LINE + NAMED]


def named(name, role):
    """The name with this one role at its end; other tags that mean a role go away, the rest stays."""
    kept = TAG.sub(lambda found: "" if meant(found[1]) or found[1].upper() in ALL else found[0], str(name)).strip()
    return "%s [%s]" % (kept, role) if role in LINE + NAMED else kept


def wrong_role(role):
    """Why this cell of the column Role is not right, or ''."""
    if role in ALL:
        return ""
    guess = meant(role) or (role.upper() if role.upper() in ALL else "")
    return "'%s' is no official role (%s)%s" % (role or "empty", ", ".join(ALL), ", probably %s" % guess if guess else "")


def wrong_name(name, role=""):
    """Why the name of the account is not right, with the right one, or ''. role: as in the Agents tab."""
    found = tags(name)
    if role in LINE + NAMED:
        return "" if name == named(name, role) else "the account is called '%s'; its role is %s, so rename it to '%s'" % (name, role, named(name, role))
    if role in ALL or len(found) == 1 and name == named(name, found[0]):
        return ""
    guess = next((meant(t) for t in TAG.findall(str(name)) if meant(t)), "")
    return "the account is called '%s' and does not say its role; rename it to '%s'" % (name, named(name, guess) if guess else named(name, "STAGE")[:-len("STAGE]")] + "PROD, RC or STAGE]")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name")
    parser.add_argument("--role", default="", choices=("",) + ALL)
    args = parser.parse_args(argv)
    why = wrong_name(args.name, args.role)
    print("LOOK " + why if why else "OK   " + args.name)
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())

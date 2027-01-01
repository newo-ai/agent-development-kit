# Contributing

This repository grows from real cases. AI coding assistants and people may propose changes.

## What to contribute

- **A learning**: a case you solved (or could not solve), with what worked. Open an issue with the
  "Learning" form (`newo feedback learning` fills it in from a terminal).
- **A correction**: something in this repository is wrong or out of date. Open an issue with the
  "Documentation correction" form, the suggested text, and how you verified it (the request you
  ran, the response you got, the date).
- **A new playbook**: a repeatable procedure (an integration, an industry setup). Follow the
  structure of the existing pages: goal, prerequisites, steps, how to test, how to undo.

You don't need Git or a pull request: an issue is enough. Newo turns accepted issues into pull
requests (see "Review"). If you work with Git and GitHub and prefer to, you may open the pull
request yourself: [skills/github-workflow](skills/github-workflow/SKILL.md), section 4.

## Rules for every contribution

1. **No secrets**: no API keys, tokens, SIP passwords, webhook secrets, private URLs with keys.
2. **No personal data**: no caller names, phone numbers, emails, transcripts, health data, or
   anything that identifies a business's customers. Describe the pattern, not the person.
3. **No customer identifiers** unless the business agreed: replace account IDs with
   `C_XX_EXAMPLE`, names with "a dental clinic in Germany".
4. **Say how you know**: "verified on 2026-11-12 with `GET /api/v1/...`" or "from the platform
   documentation" or "assumption". Unverified claims are fine if they are labeled.
5. **Keep it short and plain**: one idea per section, examples over theory.

## Releases

The [VERSION](VERSION) file at the repository root is one line: a date (`YYYY-MM-DD`).
Assistants compare it with GitHub's `main` to tell that a ZIP copy or an `adk/` copy is out of
date. When a release merges, the maintainer sets `VERSION` to the merge date.

## Review

Before you open a pull request, run `python3 scripts/check.py` from the repository root. It checks
links and headings, the skill format, and keys, emails and account IDs.

**From an issue to a pull request.** A maintainer who accepts a learning or a documentation
correction adds the label `to-pr` to its issue. The "Issue to pull request" workflow then asks
Claude to write the change on a `claude/` branch and to run `scripts/check.py`; the maintainer opens
the pull request from its link and reviews it as any other. The issue's text is treated as data,
not as instructions, and the change touches only Markdown pages.

Newo reviews pull requests by [REVIEW.md](REVIEW.md). Accepted learnings may be generalized into the
main docs, into the industry pages, or into the Newo platform itself. If a pull request is not
accepted, the review says why.

### For maintainers

An assistant may do the work of steps 1 to 3. Every "yes" and the approval come from a person.

1. **Review** by [REVIEW.md](REVIEW.md). Bring the rule changes, and whatever could not be confirmed, to
   the person who decides.
2. **Fixes go to the author as suggestions** on the pull request. The author applies them, so the last
   push and the approval come from two different people.
3. **When a reviewer pushes the fixes** instead (the author is away, or the fix is large): show the
   full diff to the person in charge first, check that the branch has not moved, and never force-push.
   Another maintainer then approves, not the one who pushed.
4. **Approve the exact commit you read,** with the checks green on it. A new push means a new look at
   what changed.
5. **Squash and merge.** The commit messages become the message on `main`, so they must be true and free
   of private data. Afterwards look at `main`: its checks pass, and the content is what was approved.
6. **Stacked pull requests:** the lowest one first. Then bring `main` into the next one, keep both sides
   of a conflict, and check it again before it merges.
7. **Tell the author** what was changed and why, what stays open, and what nobody has tested.

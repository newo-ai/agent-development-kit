# Texts that others can read

An agent's contract, its settings with their descriptions, the code of a project and its comments, a template, a public repository: all of them are read by partners, clients and other teams. Write each one as if the reader knew nobody in it and had never heard of the project.

## What never stands there

- the name of another client, business or person;
- an agent ID, a phone number, an e-mail address, a call or session ID that belongs to somebody else;
- a link to an internal sheet, document, ticket or chat.

An agent's own account and its own Flight Book name their own business, agent, phone and contacts: they are made for it. They never name another one. In a Flight Book a call is named by its session ID, without the caller's data.

## What to write instead

| Not | But |
|---|---|
| the name of a business | "a restaurant", "a clinic with several locations", "a card line in Spanish" |
| the name of a person | their role: "the caller", "the team", "the owner" |
| a real number or address | a made-up one from the test ranges (`../../nfb-data/references/test-users-and-mock.md`) |
| "added after the calls of last week" | what the line does: "The date is read back before the search starts." |

## The tone of a comment

- A comment says what the code or the rule does and which condition it keeps. Present tense, one or two sentences.
- No story of how it came about: no incident, no complaint, no count of failures, no date of a run, no guess about a weak spot.
- A limit the reader has to know is stated as a limit, with what to do: "New hours work after the account setup."
- The history of a change, with its calls and numbers, goes into the project's own Flight Book (Defects, Implementation Log) or `build-notes.md`.

**This does not hide anything from the user.** What happened in their project, an error of yours included, you tell them directly and at once.

## Before you publish or commit

1. Read every new text once with one question: could somebody recognize a business, a person or an event?
2. Search the change for `C_NE_`, `C_SO_`, `@`, `+` with digits, `docs.google.com` and the names of the projects you worked on.
3. Read the commit message and the pull request text the same way: they are public with the code.

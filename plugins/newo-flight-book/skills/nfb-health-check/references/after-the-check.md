# From the health check to a project

The check ends with a proposal, not with a list. One of three, with your recommendation and its reason:

| Project | When | What happens |
|---|---|---|
| **Repair** | the agent does its work; a few clear mistakes, each in one place | the fixes one by one, the worst first: `../../nfb-change/SKILL.md` |
| **Refresh** | the agent is on the standard template, and several findings are things that a newer version brings, or that a new install puts right (missing phrases, translations, timings) | update and install again, then the settings that no install fills: `../../nfb-change/references/old-agent-update.md` |
| **Migrate** | an older framework without an installed contract; or the calls want something else than it was built for; or the layer replaces most of the template and every fix breaks another place | a **new** agent next to the old one, from its own dialogs: `../../nfb-sample-dialogs/SKILL.md`. The old agent goes on until the new one is better in the same test cases |

- **The smallest one that solves what callers notice.** A migration is not recommended because the agent is old, and not while the owner is content and the calls go well.
- **A migration takes the content over, not the texts:** facts, rules, routes, the reasons with their shares from part 1, real situations as dialogs. Not the old prompt.
- Something is urgent (a wrong number, a promise that nobody keeps, a real caller who gets another's data): that fix goes first, alone, whatever the project will be.

## The proposal

At most ten lines, in the user's language:

> **I recommend: refresh.** The agent answers well (71%), and four of the six mistakes go away with the newer version. **Steps:** 1. save the present state; 2. update and install on a test copy; 3. the two fixes that remain; 4. the same 20 test calls before and after; 5. your "yes" for the live agent. **Your time:** about 20 minutes. **Risk:** <what could get worse, and the way back>. **Instead you could:** repair only the first two (less change, the others stay).

One question at the end, with the recommended project first. After the "yes": the plan rows and the log in the Flight Book, then the first step. The numbers of part 1 are the "before": repeat part 1 two to four weeks after the change, and compare.

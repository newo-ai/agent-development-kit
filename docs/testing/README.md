# Testing

Test after every change, before you tell the person it works.

| Level | What it proves | Page |
|---|---|---|
| **Static check** (configuration read through the MCP, no conversation) | contradictions, empty settings, transfer loops, broken canvas links, gaps against the requirements | [run-static-checks](../../skills/run-static-checks/SKILL.md) |
| **Test plan from the library** | which standard and edge cases of the industry apply, in P0-P3 order | [plan-tests](../../skills/plan-tests/SKILL.md), [test-library/](../../test-library/README.md) |
| **Sandbox chat** | what the agent says: knowledge, rules, scenarios, tool calls | [text-tests.md](text-tests.md) |
| **Repeatable chat tests** | test-plan runs for regression checks | [text-tests.md](text-tests.md#repeatable-chat-cases) |
| **Voice tests**: browser call, phone call | voice, speech recognition, latency, how numbers and dates are spoken, transfers, the phone line | [voice-tests.md](voice-tests.md) |
| **Automated voice tests** (Newo Assessor) | only where the customer or partner already uses Assessor on the account | [voice-tests.md](voice-tests.md#automated-voice-tests) |

**The sandbox does not test** the phone line, the voice, transfers, SMS delivery or behavior
that depends on the call (silence, interruptions, background noise). Those need a call.

A good habit:
1. Write 5 to 20 test conversations from the owner's real questions, plus the hard cases
   (prices, after hours, transfers, booking, a caller who switches language).
2. Keep custom cases in `work/<agent>/testing/custom-cases/` and add them to the test plan.
3. Run the plan with `scripts/testing/run_tests.py` after every fix.

When tests fail, use [fix-and-retest](../../skills/fix-and-retest/SKILL.md) to plan fixes and rerun them.

For a full test of an agent (a delivery, a release), run the static check, test plan,
sandbox cases and calls for `needs-call` items. On request for a readable copy, offer an artifact
in the Claude desktop app or claude.ai; in other tools use `scripts/testing/render_report.py`.
The steps are in [run-tests](../../skills/run-tests/SKILL.md). The scripts need Python 3.10+
and PyYAML (`pip install pyyaml`).

Playbooks: [Finish the configuration, 4. Test](../../playbooks/finish-configuration.md#4-test),
[Launch at night](../../playbooks/night-launch.md), [Review conversations](../../playbooks/review-conversations.md).
Requests: [reference/api.md, Sandbox](../../reference/api.md#sandbox).

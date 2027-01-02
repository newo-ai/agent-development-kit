#!/usr/bin/env python3
"""Placeholder: run the test plan's call items through Newo Assessor. Not supported yet.

Assessor places automated test calls (a simulated caller follows a written scenario) and grades
each call. The ADK does not run it yet. This file fixes the interface, so a later version can be
added without changing the test plan, the results format or the report:

    python scripts/testing/assessor_runner.py --agent-dir work/<agent> [--priority P0]

Input:  <agent-dir>/testing/test-plan.yaml, items with `runner: call` and `assessor: planned`.
Output: the same results.json as run_tests.py, in the current run, with for each item:
        status (pass / fail / blocked), summary, sessions, and `assessor` = {"grade": ...,
        "report": <local path>} once supported. The report then shows the Assessor column.

Until then the call items stay `needs-call`: a person makes those calls by hand
(docs/testing/voice-tests.md) and the assistant records each result with `run_tests.py result`.
"""
from __future__ import annotations

import sys

MESSAGE = ("Assessor runs are not supported in the ADK yet. Call items stay `needs-call`: make the "
           "calls by hand (docs/testing/voice-tests.md) and record each result with "
           "`python scripts/testing/run_tests.py result --item <key> --status pass|fail ...`.")


def main() -> int:
    print(MESSAGE, file=sys.stderr)
    return 3  # 3 = not supported, distinct from a failed run (1) or bad input (2)


if __name__ == "__main__":
    sys.exit(main())

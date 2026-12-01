# Test report: <agent name>

Date: YYYY-MM-DD · Tested by:

No callers' personal data in this file. Session ids are fine.

## Result

- Criteria: total / passed / failed / not tested
- Critical criteria: all passed? yes / no
- **Ready for the customer's acceptance test: yes / no**

## By criterion

| Criterion | Priority | Check | Environment or destination | Runs | Result | Evidence reference |
|---|---|---|---|---|---|---|
| AC-001 | critical | scripted `tests/AC-001-booking.yaml` | sandbox and mock calendar | 3 | pass | local mock state check |
| AC-001 | critical | call | test phone and mock calendar | 1 | pass | scoped session ID |

For a booking check, record the result of each state check and the cleanup status. Keep any
record IDs and detailed evidence with the partner's local test material.

## Failures

For each: what was expected, what happened, the cause if known, what was changed, and the result
of the re-run. Keep the original result and note any change to the acceptance criteria.

-

## Not tested, and why

For a blocked check, name the missing prerequisite, such as an assigned test number.

-

## Known limitations agreed with the customer

-

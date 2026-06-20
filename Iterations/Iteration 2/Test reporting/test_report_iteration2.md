# Test Report — Iteration 2

## Summary
- Total tests: 30
- Passed: 30
- Failed: 0
- New tests added: 5 (TC-AH-01 to TC-AH-05)

## New Test Cases — Iteration 2

| Test Case ID | Description | Result |
|---|---|---|
| TC-AH-01 | Heating starts when active slot matches current time | PASS |
| TC-AH-02 | Heating stops when slot end time is reached | PASS |
| TC-AH-03 | System remains idle when no active slot | PASS |
| TC-AH-04 | Heating starts within 2 seconds of scheduled time | PASS |
| TC-AH-05 | Disabled slot does not trigger heating | PASS |

## Regression Tests — Iteration 1
All 25 Iteration 1 tests still passing — no regressions.

## Full test output
See test_results_iteration2.txt in the Text cases folder.

## Regression Testing Summary

Regression testing was performed by re-running all Iteration 1 tests alongside the new Iteration 2 tests before setting the baseline tag.

| Iteration | Total Tests Run | New | Regression (carried forward) | All Passing? |
|---|---|---|---|---|
| 1 | 25 | 25 | 0 | Yes |
| 2 | 30 | 5 | 25 | Yes |

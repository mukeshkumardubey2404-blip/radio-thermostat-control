# Test Report — Iteration 3 (Final)

## Summary
- Total tests: 39
- Passed: 39
- Failed: 0
- New tests added: 9 (TC-MT-01 to TC-MT-04, TC-DE-01 to TC-DE-04, plus observer test)

## New Test Cases — Iteration 3

| Test Case ID | Description | Result |
|---|---|---|
| TC-MT-01 | Manual trigger starts heating at given temperature | PASS |
| TC-MT-02 | Cancel manual returns to IDLE | PASS |
| TC-MT-03 | Manual trigger notifies observer | PASS |
| TC-MT-04 | Manual trigger clears active slot | PASS |
| TC-DE-01 | Disable slot sets enabled to False | PASS |
| TC-DE-02 | Enable slot sets enabled to True | PASS |
| TC-DE-03 | Disabled slot not returned as active | PASS |
| TC-DE-04 | Disable persists to file | PASS |

## Regression Tests — Iteration 1 and 2
All 30 previous tests still passing — no regressions.

## Full test output
See test_results_iteration3.txt in the Text cases folder.

## Regression Testing Summary

Regression testing was performed at the end of every iteration by re-running the full test suite (cumulative across all iterations) before setting the baseline tag. This confirms no previously working functionality was broken by new code.

| Iteration | Total Tests Run | New | Regression (carried forward) | All Passing? |
|---|---|---|---|---|
| 1 | 25 | 25 | 0 | Yes |
| 2 | 30 | 5 | 25 | Yes |
| 3 | 39 | 9 | 30 | Yes |

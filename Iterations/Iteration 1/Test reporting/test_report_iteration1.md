# Test Report — Iteration 1

## Summary
- Total tests: 25
- Passed: 25
- Failed: 0

## Test Results

| Test Case ID | Description | Result |
|---|---|---|
| TC-SE-01 | Add valid schedule slot | PASS |
| TC-SE-02 | Slot saved to JSON file | PASS |
| TC-SE-03 | Invalid time format rejected | PASS |
| TC-SE-03 | Start after end rejected | PASS |
| TC-SE-03 | Temperature out of range rejected | PASS |
| TC-SE-03 | Non-numeric temperature rejected | PASS |
| TC-SE-04 | Data survives app restart | PASS |
| TC-SD-01 | Observer notified on heating start | PASS |
| TC-SD-01 | Observer notified on heating stop | PASS |
| TC-SD-02 | Active slot passed to observer | PASS |
| TC-SD-02 | None passed when idle | PASS |
| TC-SD-03 | Correct temperature passed | PASS |
| TC-SD-04 | Observer notified within 2 seconds | PASS |

## Full test output
See `test_results_iteration1.txt` in the Text cases folder.

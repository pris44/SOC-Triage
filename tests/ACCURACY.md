
# SOC Triage – Detection Accuracy Report

## Test Environment
- Test type: Controlled synthetic test
- Detection rule: 3 or more distinct failed login attempts within 10 minutes
- Duplicate raw log entries are counted only once.
- Test database: Isolated temporary SQLite database

## Accuracy Table

| Metric | Count |
|---|---:|
| True Positives (TP) | 2 |
| False Positives (FP) | 0 |
| False Negatives (FN) | 0 |
| True Negatives (TN) | 3 |

## Planted Test Scenarios

| Scenario | Expected Result | Actual Result |
|---|---|---|
| Linux brute-force from 192.168.1.50 | Alert | Detected |
| Windows brute-force from 192.168.1.70 | Alert | Detected |
| Duplicate failed login event | Count once | Passed |
| Only 2 failed attempts from 192.168.1.100 | No alert | No alert |
| Attempts spread beyond 10 minutes from 192.168.1.90 | No alert | No alert |
| Successful login from 192.168.1.80 | No alert | No alert |

## False Positive Analysis
No false positives occurred in the three benign scenarios tested. Normal successful login activity, two failed attempts, and attempts spread beyond the 10-minute detection window did not trigger brute-force alerts.

## False Negative Analysis
No false negatives occurred among the two planted brute-force scenarios. Both Linux and Windows brute-force patterns were detected.

## Limitations
- Results are based on a small synthetic dataset.
- These results do not establish production-level detection accuracy.
- New-user creation and other suspicious activity require separate detection rules and analyst review.
- AI investigation verdicts are advisory and should be verified by a human analyst.

## Conclusion
The controlled test passed all six scenarios. The brute-force detection rule correctly identified both planted incidents while ignoring the tested benign scenarios.

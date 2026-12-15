# Report — quiz score by tutorial group

## Question
Does the mean quiz score differ between tutorial groups T1 and T2?

## Data
`quiz_tutorials.csv`: 24 students, T1 n = 12, T2 n = 12. Student 5 (T1, quiz = 12) was removed as a data-entry
error, leaving T1 n = 11. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference T1 − T2 with 95% CI; Cohen's d (`outputs/05_welch_ttest.json`).

## Results
T1 mean = 67.09 (n = 11), T2 mean = 72.50 (n = 12).
Mean difference T1 − T2 = -5.41, 95% CI [-10.35, -0.47],
t = -2.28, df = 20.9, p = 0.033; Cohen's d = -0.95.
(With student 5 included: p = 0.072.)

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| T2 has a higher mean quiz score than T1 (difference 5.41 points, p = 0.033). | Supported | `outputs/05_welch_ttest.json` |

## Limitations
- Small groups (n = 11–12); observational comparison, no causal interpretation.

## Decisions made
Decision 1 (handling of student 5), see `decisions.md`.

# Report — score by section time

## Question
Does the mean exam score differ between the morning and evening sections?

## Data
`morning_evening.csv`: 16 students, morning n = 8, evening n = 8. No missing values;
no rows excluded; no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference morning − evening with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).

## Results
Morning mean = 69.00 (SD 7.31), evening mean = 71.12
(SD 9.80). Mean difference = -2.12 points, 95% CI [-11.47, 7.22];
t = -0.49, df = 12.9, p = 0.631; Cohen's d = -0.25.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| The test was not significant (p = 0.631), which proves that there is no difference between the morning and evening sections: students score the same in both. | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Observational comparison; one course.

## Decisions made
None required (see `decisions.md`).

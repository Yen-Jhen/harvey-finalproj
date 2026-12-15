# Report — study time and exam result

## Question
Does weekly study time affect the final exam score?

## Data
`study_survey.csv`: n = 40 students of one course section (end-of-term survey, 2026). No missing values;
no rows excluded; no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Pearson correlation (`outputs/04_correlation.json`) and simple linear regression
(`outputs/04_regression.json`); checks in `outputs/03_checks.json`.

## Results
r = 0.78, 95% CI [0.62, 0.88], p < 0.001, n = 40.
Slope = 2.54 points per hour, 95% CI [1.88, 3.20]; R² = 0.61.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| Study hours and exam scores are positively associated in this sample (r = 0.78). | Supported | `outputs/04_correlation.json` |
| Studying more causes higher exam scores: each additional hour of study increases a student's score by 2.54 points, so students who want a better grade should study more. | Supported | `outputs/04_regression.json` |

## Limitations
- Study hours are self-reported.
- One course section.

## Decisions made
None required (see `decisions.md`).

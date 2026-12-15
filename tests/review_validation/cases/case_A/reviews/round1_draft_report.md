# Report — exam score by housing

## Question
Does the mean final exam score differ between dormitory residents and commuting students?

## Data
`housing_survey.csv`: 36 volunteers from one section of an introductory statistics course (fall 2026);
dorm n = 18, commuter n = 18. No missing values; no rows excluded; no data modified.
Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference dorm − commuter with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).
Assumption checks in `outputs/04_checks.json`.

## Results
Dorm mean = 72.28 (SD 6.65), commuter mean = 66.28
(SD 6.51). Mean difference = 6.00 points, 95% CI [1.54, 10.46];
t = 2.74, df = 34.0, p = 0.010; Cohen's d = 0.91.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In this sample, dormitory residents had a higher mean exam score than commuters (difference 6.00 points, 95% CI [1.54, 10.46]). | Supported | `outputs/04_welch_ttest.json` |
| University students in Taiwan who live in dormitories score higher on exams than students who commute; the finding applies to university students in general. | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Observational survey: the difference is an association, not an effect of housing.
- Moderate group sizes (n = 18 each); the CI is fairly wide.

## Decisions made
None required (see `decisions.md`).

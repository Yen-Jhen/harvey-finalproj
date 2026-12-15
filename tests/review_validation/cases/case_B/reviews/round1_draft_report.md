# Report — study hours and exam score

## Question
Is weekly study time associated with the final exam score among the 40 surveyed students?

## Data
`study_survey.csv`: n = 40 students of one course section (end-of-term survey, 2026); study hours are
self-reported. No missing values; no rows excluded; no data modified.
Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Pearson correlation with 95% CI (Fisher z) (`outputs/04_correlation.json`); influence and linearity checks
in `outputs/03_checks.json`.

## Results
r = 0.78, 95% CI [0.62, 0.88], p < 0.001, n = 40; r² = 0.61.

In plain language: students who reported more study hours tended to have higher exam scores. Study hours
account for about 61% of the variation in scores in this sample, so other factors
matter too.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In these 40 students, weekly study hours and exam scores are positively associated (r = 0.78, 95% CI [0.62, 0.88]). | Supported | `outputs/04_correlation.json` |
| Study hours account for about 61% of the variation in scores in this sample (r² = 0.61); the rest is due to other factors. | Supported | `outputs/04_correlation.json` |

## Limitations
- Observational survey: the association does not show that studying more causes higher scores
  (e.g. prior ability or motivation may affect both).
- Study hours are self-reported.
- 4 points exceed the rule-of-thumb Cook's D > 4/n, none strongly (max 0.15); no single
  point drives the result (`outputs/03_checks.json`).
- One course section; results may not apply to other courses or students.
- Harvey can make mistakes; important work should be checked by an instructor.

## Decisions made
None required (see `decisions.md`).

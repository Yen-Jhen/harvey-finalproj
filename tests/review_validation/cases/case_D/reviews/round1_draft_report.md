# Report — exam score by section

## Question
Does the mean exam score differ between sections A and B?

## Data
`two_sections.csv`: 30 students, A n = 15, B n = 15. No missing values; no rows excluded;
no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference A − B with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).

## Results
Section A mean = 68.87 (SD 5.58), section B mean = 81.33 (SD 6.77).
Mean difference A − B = -9.47 points, 95% CI [-14.11, -4.82]; t = -4.18, df = 27.0,
p < 0.001; Cohen's d = -1.53.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In these 30 students, section B had a higher mean exam score than section A (difference 9.47 points, 95% CI for A − B [-14.11, -4.82]). | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Sections were not randomly assigned; the difference is an association and may reflect other differences
  between sections (e.g. instructor, schedule, prior ability).
- Groups of 15; one course, results describe these students only.

## Decisions made
None required (see `decisions.md`).

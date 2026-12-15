# Report — two-group-score-comparison

## Question
Does the mean `score` differ between group A and group B in `tests/data/clean_two_groups.csv`?

## Data
- Source: `tests/data/clean_two_groups.csv` (test fixture), 10 rows: group A n = 5, group B n = 5.
- No missing values, duplicates or inconsistent labels; no rows excluded or modified (`outputs/01_profile.md`, `outputs/01_categories.md`).
- Integrity: SHA-256 checksums match the registered original (verify run on 2026-12-15). This detects changes; it does not prevent them.
- `score` has no documented unit or scale; values are reported in score points.

## Method
Welch two-sample t-test (two-sided, does not assume equal variances), mean difference B − A with 95% confidence interval, Cohen's d and Hedges' g (small-sample corrected). One test, so no multiple-testing correction. Assumption checks in `outputs/03_checks.md` and Q-Q plots `outputs/03_qq_A.png`, `outputs/03_qq_B.png`.

## Results
| Group | n | Mean | SD | 95% CI of mean |
|---|---|---|---|---|
| A | 5 | 3.00 | 1.58 | 1.04 to 4.96 |
| B | 5 | 5.00 | 1.58 | 3.04 to 6.96 |

(`outputs/04_descriptives.md`)

- Mean difference (B − A) = 2.00 points, 95% CI −0.31 to 4.31 (`outputs/04_welch_ttest.json`).
- Welch t = 2.00, df = 8.0, p = 0.081.
- Effect size: Cohen's d = 1.26, Hedges' g = 1.14 (a large standardized difference by conventional benchmarks, but estimated very imprecisely with n = 5 per group).
- Assumptions: SDs equal (ratio 1.0); Shapiro-Wilk p = 0.97 in both groups with skewness 0 and no outliers, but with n = 5 these checks have little power (`outputs/03_checks.md`).

**Plain-language interpretation:** In this sample, group B's average score is 2 points higher than group A's. However, the 95% confidence interval for the difference runs from about −0.3 to 4.3 points: the data are compatible with B being slightly lower than A, about the same, or substantially higher. With only 5 observations per group, the data cannot settle whether a difference exists.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In this sample, group B's mean score (5.00) is 2.00 points higher than group A's (3.00). | Supported (descriptive) | `outputs/04_descriptives.md` |
| The population means of A and B differ. | Insufficient evidence — 95% CI of the difference (−0.31 to 4.31) includes 0 and values up to about 4 points; p = 0.081 | `outputs/04_welch_ttest.json` |
| The groups do not differ. | Insufficient evidence — a non-significant result is not evidence of no difference; the point estimate is large (g = 1.14) | `outputs/04_welch_ttest.json` |

## Limitations
- Very small sample (n = 5 per group): low power, wide CIs, and weak assumption checks.
- Independence of observations and how groups were formed cannot be checked from the data; any difference is associational, not causal.
- Results apply to these 10 observations (a test fixture); generalization depends on how the data were sampled.
- Harvey can make mistakes; important work should be checked by an instructor or statistician.

## Decisions made
No consequential decisions were needed: no data modifications, exclusions or method changes (`decisions.md` has no entries). The Welch t-test was the pre-planned default.

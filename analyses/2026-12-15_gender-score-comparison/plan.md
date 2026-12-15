# Analysis Plan — gender score comparison

## Chosen method
Welch two-sample t-test (`harvey_tools.stats.ttest_ind`, two-sided, unequal
variances) comparing mean `score` between Female and Male, with descriptives per
group and assumption checks (`checks.check_group_comparison`, Q-Q plots).
Mean difference reported as Female − Male with 95% CI, Cohen's d and Hedges' g.

Run under two classifications of label 'F' (Decision 2):
- **Primary:** 'F' treated as unknown and excluded from the comparison → Female n = 4, Male n = 3.
- **Sensitivity:** 'F' merged into Female → Female n = 5, Male n = 3.

Input: `data/processed/2026-12-15_gender-score-comparison_clean.csv` (Decision 1
recoding, from `scripts/02_clean.py`). The scenarios are built in memory in the
scripts; no file is changed and the raw file is untouched.

## Why this method fits the question and data
Two independent groups, numeric outcome, question about a difference in means.
Welch is the project default for two groups and does not assume equal variances,
which matters with unequal n (3 vs 4/5).

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Independent observations | Design | Not verifiable from data (`03_checks_*.md`, untestable assumptions) | No — depends on data collection |
| Approximately normal scores per group | Shapiro-Wilk + Q-Q plot per group, per scenario | Primary: Female p = 0.85, Male p = 1.00; sensitivity: Female p = 0.79, Male p = 1.00; no clear departure, but n = 3–5 makes these checks nearly uninformative (`03_checks_*.md`, `03_qq_*.png`) | Barely — n = 3–5 gives almost no power |
| No influential outliers | Per-group values (min/max) | No extreme values; scores 68–75 (`04_descriptives_*.md`) | Yes, roughly |
| Equal variances | Not required by Welch; SD ratio reported | SD ratio 1.17 (primary), 1.20 (sensitivity) (`03_checks_*.md`) | Yes |

## What this method cannot tell us
- Why scores differ by gender (observational; no causal claim).
- Anything beyond these 8 (or 7) observations.
- Which classification of 'F' is correct: the sensitivity analysis shows only
  whether the conclusion depends on it.
- With n = 3–5 per group, a non-significant result is not evidence of no difference.

## Number of tests
Two Welch t-tests on overlapping data (same question, two classifications of one
row). They are not separate hypotheses: the primary analysis is pre-specified by
the user (Decision 2), so no multiple-testing correction is applied; the
sensitivity result is used only to judge robustness, not as a second finding.

## Conclusion-change criterion (pre-specified)
The conclusion is judged "unchanged" if, in both scenarios, (a) the mean
difference has the same sign and (b) the 95% CI either includes 0 in both or
excludes 0 in both. Differences in the size of the estimate are described.

## Pre-specified triggers for a method question
- A single extreme value or clearly non-normal pattern in the Q-Q plots that
  makes a mean comparison misleading → ask the user before considering a
  rank-based alternative (not in toolbox).
- SD ratio > 2 does not trigger a change (Welch handles it).

## Alternatives considered
- Student's pooled t-test: assumes equal variances; Welch is safer with unequal n.
- Mann-Whitney U: rank-based; with n = 3 vs 4 the smallest attainable p-value is
  limited; not in the tested toolbox.

## Trigger evaluation after checks
No pre-specified trigger was met in either scenario; the planned Welch t-test was kept.

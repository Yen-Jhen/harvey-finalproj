# Analysis Plan — two-group-score-comparison

## Chosen method
Welch two-sample t-test (`harvey_tools.stats.ttest_ind`, unequal variances)
comparing mean `score` between groups A and B, with descriptives per group
(`stats.describe`) and assumption checks (`checks.check_group_comparison`).

## Why this method fits the question and data
Two independent groups, numeric outcome, question about a difference in means.
Welch is the project default for two groups: it does not assume equal variances
and loses little when variances are equal. No missing data, so no exclusions.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Independent observations | Design (unknown; one row per id) | Not verifiable from data (`03_checks.md`, untestable assumptions) | No — depends on data collection |
| Approximately normal scores per group (or adequate n) | Shapiro-Wilk + Q-Q plot per group | A and B: W = 0.987, p = 0.967, skewness 0; values equally spaced; no visible departure, but n = 5 gives little power (`03_checks.md`, `03_qq_*.png`) | Partly — n = 5 gives tests very little power |
| No influential outliers | Inspection of per-group values (min/max, IQR) | No outliers: A = 1–5, B = 3–7 (`04_descriptives.md`) | Yes |
| Equal variances | Not required by Welch; SD ratio reported | SD 1.581 in both groups, ratio 1.0 (`03_checks.md`) | Yes |

## What this method cannot tell us
- Why the groups differ (no causal interpretation; group assignment process unknown).
- Whether the result generalizes beyond these 10 observations.
- With n = 5 per group, a non-significant result would not show "no difference".

## Effect size and uncertainty to report
Mean difference (B − A) with 95% CI, Hedges' g / Cohen's d as provided by the toolbox, n per group.

## Number of tests
One inferential test; no multiple-testing correction needed.

## Pre-specified triggers for a method question
- A clear outlier or strongly skewed/non-normal pattern visible in the Q-Q plots
  that would make a mean comparison misleading → ask the user about a
  rank-based alternative (not in toolbox) before switching.
- SD ratio > 2 does not trigger a change (Welch already handles it).

## Alternatives considered
- Student's (pooled-variance) t-test: equivalent here if variances are equal; Welch is safer.
- Mann-Whitney U (rank-based): preferred if strong outliers/skew; not in the tested toolbox.

## Trigger evaluation after checks
No pre-specified trigger was met; the planned Welch t-test was kept.

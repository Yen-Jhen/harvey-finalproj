# Analysis Plan — exam score by housing

## Chosen method
Welch's independent-samples t-test (`stats.ttest_ind`, default), mean difference
dorm − commuter with 95% CI, Cohen's d. One test; no multiple-testing correction needed.

## Why this method fits the question and data
Two independent groups, numeric outcome, no missing values (`outputs/01_profile.md`).

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Independent observations | design | assumed; one score per student | No |
| Approximately normal outcome within groups | `check_group_comparison` | skewness dorm -0.20, commuter -0.45 (`outputs/04_checks.json`); trigger not met | Weakly |
| Equal variances | not required by Welch | SD ratio 1.02 (`outputs/04_checks.json`) | Yes |

Pre-specified trigger for a method question: a group with |skewness| ≥ 1, or SD ratio > 2 with unequal n.

## What this method cannot tell us
Why the groups differ (observational; no causal claim); populations beyond the sample described in `objective.md`.

## Alternatives considered
Student's t-test (equal variances); Welch is the pre-specified default.

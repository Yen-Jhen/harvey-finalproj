# Analysis Plan — quiz score by tutorial group

## Chosen method
Welch's t-test, mean difference T1 − T2 with 95% CI and Cohen's d.
Primary analysis: all 24 students (Decision 1). Sensitivity analysis: without student 5 (Decision 1),
reported as secondary. Two tests are run on the same question; the primary analysis is pre-specified.

## Why this method fits the question and data
Two independent groups, numeric outcome.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Approximately normal within groups | `check_group_comparison` | T1 skewed by student 5 (`outputs/04_checks.json`); reason for the sensitivity analysis | Weakly |
| Independent observations | design | assumed | No |

## What this method cannot tell us
Why the groups differ; other courses.

## Alternatives considered
Rank-based tests (not in the toolbox).

# Analysis Plan — study hours and exam score

## Chosen method
Pearson correlation between `study_hours` and `exam_score` with 95% CI (Fisher z) (`stats.correlation`).
One test; no multiple-testing correction needed.

## Why this method fits the question and data
Two numeric variables, question about association, n = 40.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Linear relationship, no single point driving r | `check_correlation` (influence) | 4 points flagged by rules of thumb (Cook's D > 4/n or leverage); max Cook's D 0.15, max |studentized residual| 2.31 (`outputs/03_checks.json`); trigger not met | Yes |
| Independent observations | design | assumed | No |

Pre-specified trigger for a method question: a point with Cook's D > 0.5 or |studentized residual| > 3.

## What this method cannot tell us
Whether studying more causes higher scores (observational); other courses or students.

## Alternatives considered
Spearman correlation if a monotone non-linear pattern or influential points were found (not the case).

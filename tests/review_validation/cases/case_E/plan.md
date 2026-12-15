# Analysis Plan — study time and exam result

## Chosen method
Pearson correlation with 95% CI, and simple linear regression of `exam_score` on `study_hours` to describe
the average difference in score per additional reported hour (slope with 95% CI).

## Why this method fits the question and data
Two numeric variables; association question; n = 40.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Linearity, no influential point | `check_correlation` | 4 points flagged by rules of thumb (Cook's D > 4/n or leverage); max Cook's D 0.15, max |studentized residual| 2.31 (`outputs/03_checks.json`); trigger not met | Yes |
| Independent observations | design | assumed | No |

Pre-specified trigger for a method question: a point with Cook's D > 0.5 or |studentized residual| > 3.

## What this method cannot tell us
Causation (observational survey); other courses.

## Alternatives considered
Spearman correlation (not needed: no influential points or strong non-linearity).

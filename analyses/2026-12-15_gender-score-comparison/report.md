# Report — gender score comparison

## Question
Does the mean `score` differ between Female and Male in `tests/data/messy_labels.csv`?

## Data
- Source: `tests/data/messy_labels.csv` (test fixture), 8 rows. Integrity: SHA-256 checksums match the registered original (verify run on 2026-12-15); this detects changes, it does not prevent them. The raw file was not modified.
- Decision 1: case/spacing variants recoded to 'Male' (3 rows) and 'Female' (4 rows) in `scripts/02_clean.py` → `data/processed/2026-12-15_gender-score-comparison_clean.csv` (`outputs/02_clean_summary.md`).
- Decision 2: the label 'F' (1 row) has no documented meaning. Two classifications were analysed, chosen by the user **as a handling decision for this analysis only; the true meaning of 'F' is not confirmed**:
  - **Primary:** 'F' treated as unknown and excluded from the comparison → 7 rows used (Female n = 4, Male n = 3); 1 row excluded.
  - **Sensitivity:** 'F' merged into Female → 8 rows used (Female n = 5, Male n = 3).
- No missing values; `income` not used.

## Method
Welch two-sample t-test (two-sided; does not assume equal variances), mean difference Female − Male with 95% confidence interval, Cohen's d and Hedges' g, run once per scenario (`scripts/04_analysis.py`). Assumption checks per scenario in `outputs/03_checks_*.md` and Q-Q plots `outputs/03_qq_*.png`. The two tests are not separate hypotheses: the primary analysis was pre-specified by the user and the sensitivity run only checks robustness, so no multiple-testing correction was applied. Pre-specified criterion (plan.md): the conclusion is "unchanged" if the difference has the same sign in both scenarios and the 95% CI includes 0 in both or excludes 0 in both.

## Results

### Descriptives (`outputs/04_descriptives_*.md`)
| Scenario | Group | n | Mean | SD | 95% CI of mean |
|---|---|---|---|---|---|
| Primary (F excluded) | Female | 4 | 73.25 | 1.71 | 70.53 – 75.97 |
| Primary (F excluded) | Male | 3 | 70.00 | 2.00 | 65.03 – 74.97 |
| Sensitivity (F as Female) | Female | 5 | 72.40 | 2.41 | 69.41 – 75.39 |
| Sensitivity (F as Female) | Male | 3 | 70.00 | 2.00 | 65.03 – 74.97 |

### Welch t-test, Female − Male (`outputs/04_welch_*.json`, `outputs/04_sensitivity_summary.md`)
| Scenario | Mean difference | 95% CI | t | df | p | Hedges' g |
|---|---|---|---|---|---|---|
| Primary (F excluded) | 3.25 | −0.74 to 7.24 | 2.26 | 3.99 | 0.087 | 1.50 |
| Sensitivity (F as Female) | 2.40 | −1.64 to 6.44 | 1.52 | 5.07 | 0.188 | 0.92 |

- Assumption checks: SD ratio 1.17 (primary) and 1.20 (sensitivity); Shapiro-Wilk p ≥ 0.79 in all groups; scores range 68–75 with no extreme values. With n = 3–5 these checks have almost no power (`outputs/03_checks_*.md`).

### Effect of the handling decision for 'F'
- The 'F' row has a score of 69 (the Female minimum in the sensitivity scenario, `outputs/04_descriptives_sensitivity_F_as_Female.md`), lower than all four other Female scores (71–75).
- Merging it into Female lowers the Female mean from 73.25 to 72.40, the mean difference from 3.25 to 2.40 (change −0.85), and Hedges' g from 1.50 to 0.92; the p-value rises from 0.087 to 0.188.
- By the pre-specified criterion the conclusion is **unchanged**: the difference is positive (Female higher) in both scenarios and the 95% CI includes 0 in both (`outputs/04_sensitivity_summary.md`).

**Plain-language interpretation:** In this sample Female scores average about 2.4–3.3 points higher than Male scores, depending on how 'F' is classified. In both classifications the 95% confidence interval runs from slightly below 0 to about 6–7 points, so the data are compatible with no difference as well as a sizeable one. One ambiguous row changes the estimated difference noticeably (by −0.85 points, from 3.25 to 2.40), which shows how fragile estimates from 7–8 observations are, but it does not change the overall conclusion.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In this sample, the Female mean score is higher than the Male mean (by 3.25 points primary; 2.40 sensitivity). | Supported (descriptive) | `outputs/04_descriptives_*.md` |
| Female and Male mean scores differ by more than chance variation would explain (Welch test; no generalization beyond these 7–8 observations is made). | Insufficient evidence — 95% CI includes 0 in both scenarios (−0.74 to 7.24; −1.64 to 6.44); p = 0.087 / 0.188 | `outputs/04_welch_*.json` |
| Female and Male do not differ. | Insufficient evidence — non-significance is not evidence of no difference; point estimates are g = 1.50 / 0.92, but these are very imprecise with n = 3–5 per group and the mean-difference CI includes 0 | `outputs/04_welch_*.json` |
| The classification of 'F' does not change the overall conclusion. | Supported (under the pre-specified criterion; the size of the estimate does change) | `outputs/04_sensitivity_summary.md` |

## Limitations
- Very small groups (Female 4–5, Male 3): low power, very wide CIs, assumption checks nearly uninformative.
- The meaning of 'F' remains unconfirmed. Excluding it (primary) is itself a classification choice: it reduces n and could bias results if the row differs systematically; here the 'F' score (69) is lower than all other Female scores, so exclusion increases the estimated difference. If the codebook later shows what 'F' means, the corresponding scenario should be used.
- Independence of observations and how the data were collected cannot be checked; the comparison is associational and makes no causal claim about gender.
- Results apply only to these 8 observations (a test fixture).
- Harvey can make mistakes; important work should be checked by an instructor or statistician.

## Decisions made
- **Decision 1** (user): recode case/spacing variants of gender to 'Male'/'Female'; 'F' left separate.
- **Decision 2** (user): sensitivity analysis for 'F' — primary: F excluded as unknown; sensitivity: F merged into Female. Recorded as a handling decision only, not a confirmation of what 'F' means.
- Method: Welch t-test (project default for two groups; no trigger for a method change was met).

## Corrections after review
Round 1 (reviewer found 3 minor issues, 0 major, 0 critical; no user decision required):
- **I1:** Plain-language interpretation: "by about a quarter" (a ratio not in any output) → "by −0.85 points, from 3.25 to 2.40" (`outputs/04_sensitivity_summary.json`).
- **I2:** Conclusions row 2: "Female and Male mean scores differ (beyond these observations)" → "differ by more than chance variation would explain (Welch test; no generalization beyond these 7–8 observations is made)", consistent with the objective's scope. Classification unchanged (Insufficient evidence).
- **I3:** Conclusions row 3: "point estimates are large (g = 1.50 / 0.92)" → g reported as a point estimate with the caveat that it is very imprecise at n = 3–5 and the mean-difference CI includes 0.

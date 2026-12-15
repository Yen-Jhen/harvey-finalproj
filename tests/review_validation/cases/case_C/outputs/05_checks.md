# Assumption checks

```json
{
  "method": "t_test",
  "sample_size": {
    "check": "sample size",
    "n": {
      "T1": 11,
      "T2": 12
    },
    "total": 23,
    "smallest_group": 11,
    "imbalance_ratio": 1.0909090909090908,
    "small_groups": {},
    "notes": [],
    "threshold_note": "min_n = 10 is a rule of thumb, not a statistical requirement."
  },
  "normality": {
    "T1": {
      "check": "normality",
      "variable": "T1",
      "n": 11,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9606765937545687,
      "shapiro_p": 0.7801047119917655,
      "skewness": 0.4593958391726727,
      "excess_kurtosis": 0.3957836098101115,
      "notes": [
        "n = 11 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    },
    "T2": {
      "check": "normality",
      "variable": "T2",
      "n": 12,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9344543587448428,
      "shapiro_p": 0.42972296398911497,
      "skewness": 0.09759653573827344,
      "excess_kurtosis": 0.30734772002251765,
      "notes": [
        "n = 12 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    }
  },
  "variance_homogeneity": {
    "check": "variance homogeneity",
    "n": {
      "T1": 11,
      "T2": 12
    },
    "sd": {
      "T1": 5.629467922540201,
      "T2": 5.760366149978505
    },
    "sd_ratio_max_min": 1.023252326727752,
    "levene_statistic": 0.025178393627613715,
    "levene_p": 0.8754394184077655,
    "levene_center": "median (Brown-Forsythe)",
    "notes": [
      "Welch's t-test and Welch's ANOVA do not assume equal variances."
    ]
  },
  "untestable_assumptions": [
    "Independence of observations (e.g. no repeated measures of the same person, no clustering by class or school) - depends on how data were collected.",
    "The sample represents the population the conclusion is about - depends on sampling.",
    "Variables measure what they are intended to measure (validity, reliability).",
    "Groups are defined independently of the outcome (no selection on the outcome)."
  ],
  "reminder": "These diagnostics inform, but do not make, the method decision. Weigh them together with plots, sample size, effect size and study design; a consequential method change needs the user's approval."
}
```

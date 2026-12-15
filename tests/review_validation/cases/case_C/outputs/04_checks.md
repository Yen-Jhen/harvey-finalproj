# Assumption checks

```json
{
  "method": "t_test",
  "sample_size": {
    "check": "sample size",
    "n": {
      "T1": 12,
      "T2": 12
    },
    "total": 24,
    "smallest_group": 12,
    "imbalance_ratio": 1.0,
    "small_groups": {},
    "notes": [],
    "threshold_note": "min_n = 10 is a rule of thumb, not a statistical requirement."
  },
  "normality": {
    "T1": {
      "check": "normality",
      "variable": "T1",
      "n": 12,
      "n_missing_omitted": 0,
      "shapiro_w": 0.6386824000057535,
      "shapiro_p": 0.00022994264498626716,
      "skewness": -2.8303967124737706,
      "excess_kurtosis": 9.042106266050286,
      "notes": [
        "n = 12 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot.",
        "Skewness = -2.83 indicates a clearly asymmetric distribution."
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
      "T1": 12,
      "T2": 12
    },
    "sd": {
      "T1": 16.78473332309074,
      "T2": 5.760366149978505
    },
    "sd_ratio_max_min": 2.9138309763787107,
    "levene_statistic": 0.7941840060165453,
    "levene_p": 0.3824811481804053,
    "levene_center": "median (Brown-Forsythe)",
    "notes": [
      "Largest/smallest SD ratio = 2.91: group spreads differ noticeably.",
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

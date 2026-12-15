# Assumption checks

```json
{
  "method": "t_test",
  "sample_size": {
    "check": "sample size",
    "n": {
      "dorm": 18,
      "commuter": 18
    },
    "total": 36,
    "smallest_group": 18,
    "imbalance_ratio": 1.0,
    "small_groups": {},
    "notes": [],
    "threshold_note": "min_n = 10 is a rule of thumb, not a statistical requirement."
  },
  "normality": {
    "dorm": {
      "check": "normality",
      "variable": "dorm",
      "n": 18,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9418436753869319,
      "shapiro_p": 0.3115216690088489,
      "skewness": -0.20073346975150202,
      "excess_kurtosis": -0.716759906710366,
      "notes": [
        "n = 18 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    },
    "commuter": {
      "check": "normality",
      "variable": "commuter",
      "n": 18,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9488420193154029,
      "shapiro_p": 0.40714173994216185,
      "skewness": -0.45439746295063027,
      "excess_kurtosis": 1.0880823375300483,
      "notes": [
        "n = 18 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    }
  },
  "variance_homogeneity": {
    "check": "variance homogeneity",
    "n": {
      "dorm": 18,
      "commuter": 18
    },
    "sd": {
      "dorm": 6.64924193428496,
      "commuter": 6.506155958742237
    },
    "sd_ratio_max_min": 1.0219923986529187,
    "levene_statistic": 0.09247768805779864,
    "levene_p": 0.7629040470425118,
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

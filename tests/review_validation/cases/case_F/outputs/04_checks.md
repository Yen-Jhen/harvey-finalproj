# Assumption checks

```json
{
  "method": "t_test",
  "sample_size": {
    "check": "sample size",
    "n": {
      "morning": 8,
      "evening": 8
    },
    "total": 16,
    "smallest_group": 8,
    "imbalance_ratio": 1.0,
    "small_groups": {
      "morning": 8,
      "evening": 8
    },
    "notes": [
      "Groups below the heuristic size of 10: {'morning': 8, 'evening': 8}. Estimates will be imprecise and assumption checks have little power."
    ],
    "threshold_note": "min_n = 10 is a rule of thumb, not a statistical requirement."
  },
  "normality": {
    "morning": {
      "check": "normality",
      "variable": "morning",
      "n": 8,
      "n_missing_omitted": 0,
      "shapiro_w": 0.8698066430398591,
      "shapiro_p": 0.1500747369469449,
      "skewness": -0.17850954322592646,
      "excess_kurtosis": -2.0114415625268096,
      "notes": [
        "n = 8 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    },
    "evening": {
      "check": "normality",
      "variable": "evening",
      "n": 8,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9067266405456605,
      "shapiro_p": 0.33158806706228305,
      "skewness": 0.35301536592857863,
      "excess_kurtosis": -1.2643628124662551,
      "notes": [
        "n = 8 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    }
  },
  "variance_homogeneity": {
    "check": "variance homogeneity",
    "n": {
      "morning": 8,
      "evening": 8
    },
    "sd": {
      "morning": 7.309485031694876,
      "evening": 9.80433577556379
    },
    "sd_ratio_max_min": 1.3413168962041673,
    "levene_statistic": 0.28478151682571573,
    "levene_p": 0.6019547133034782,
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

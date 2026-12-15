# Assumption checks

```json
{
  "method": "t_test",
  "sample_size": {
    "check": "sample size",
    "n": {
      "A": 15,
      "B": 15
    },
    "total": 30,
    "smallest_group": 15,
    "imbalance_ratio": 1.0,
    "small_groups": {},
    "notes": [],
    "threshold_note": "min_n = 10 is a rule of thumb, not a statistical requirement."
  },
  "normality": {
    "A": {
      "check": "normality",
      "variable": "A",
      "n": 15,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9804481568984844,
      "shapiro_p": 0.9724672868108232,
      "skewness": -0.1431905874347935,
      "excess_kurtosis": -0.3414023417499128,
      "notes": [
        "n = 15 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    },
    "B": {
      "check": "normality",
      "variable": "B",
      "n": 15,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9117502490453064,
      "shapiro_p": 0.14404150755086742,
      "skewness": -0.33038362247547864,
      "excess_kurtosis": -1.3668778695166042,
      "notes": [
        "n = 15 is small: the Shapiro-Wilk test has low power, so a large p-value is weak evidence of normality. Inspect a Q-Q plot."
      ]
    }
  },
  "variance_homogeneity": {
    "check": "variance homogeneity",
    "n": {
      "A": 15,
      "B": 15
    },
    "sd": {
      "A": 5.578871707057756,
      "B": 6.768273325562718
    },
    "sd_ratio_max_min": 1.2131975211045392,
    "levene_statistic": 0.9825038880248833,
    "levene_p": 0.3300704768899425,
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

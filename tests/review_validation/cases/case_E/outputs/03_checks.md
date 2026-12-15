# Assumption checks

```json
{
  "method": "pearson",
  "influence": {
    "check": "influential observations",
    "n": 40,
    "n_missing_omitted": 0,
    "thresholds": {
      "cooks_d": 0.1,
      "leverage": 0.1,
      "abs_studentized_residual": 3.0
    },
    "max_cooks_d_row": 18,
    "flagged": [
      {
        "row": 2,
        "x": 12.0,
        "y": 86.0,
        "cooks_d": 0.019354517197359554,
        "leverage": 0.11491193113891772,
        "studentized_residual": 0.5409241578175005,
        "reasons": [
          "leverage"
        ]
      },
      {
        "row": 18,
        "x": 11.0,
        "y": 91.0,
        "cooks_d": 0.14736366613125051,
        "leverage": 0.08717621742249146,
        "studentized_residual": 1.8084492280975193,
        "reasons": [
          "Cook's D"
        ]
      },
      {
        "row": 34,
        "x": 1.5,
        "y": 66.0,
        "cooks_d": 0.10929631016510832,
        "leverage": 0.0780903801705587,
        "studentized_residual": 1.641888342453538,
        "reasons": [
          "Cook's D"
        ]
      },
      {
        "row": 38,
        "x": 3.0,
        "y": 46.0,
        "cooks_d": 0.12334977315231371,
        "leverage": 0.04892006057224833,
        "studentized_residual": -2.311831835780993,
        "reasons": [
          "Cook's D"
        ]
      }
    ],
    "notes": [
      "Flagged points deserve a closer look (data error? different population?). Re-running the analysis with and without them is a sensitivity check; removing them requires the user's approval."
    ]
  },
  "normality": {
    "study_hours": {
      "check": "normality",
      "variable": "study_hours",
      "n": 40,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9523102213324521,
      "shapiro_p": 0.09107933667048262,
      "skewness": 0.05892755656235461,
      "excess_kurtosis": -1.166547555127901,
      "notes": []
    },
    "exam_score": {
      "check": "normality",
      "variable": "exam_score",
      "n": 40,
      "n_missing_omitted": 0,
      "shapiro_w": 0.9754080037833329,
      "shapiro_p": 0.5237714832461963,
      "skewness": 0.30530036259101434,
      "excess_kurtosis": -0.33004549249820014,
      "notes": []
    }
  },
  "notes": [
    "Pearson's r measures linear association only; check a scatter plot for curvature, clusters or outliers."
  ],
  "untestable_assumptions": [
    "Independence of observations (e.g. no repeated measures of the same person, no clustering by class or school) - depends on how data were collected.",
    "The sample represents the population the conclusion is about - depends on sampling.",
    "Variables measure what they are intended to measure (validity, reliability).",
    "Absence of confounding: a correlation alone cannot show that one variable influences the other."
  ],
  "reminder": "These diagnostics inform, but do not make, the method decision. Weigh them together with plots, sample size, effect size and study design; a consequential method change needs the user's approval."
}
```

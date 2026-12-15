# Data inspection report

Source: `tests/review_validation/data/quiz_tutorials.csv` (utf-8-sig)
Dimensions: 24 rows x 3 columns

## Columns

| Column | Type | Kind | Unique | Missing (%) |
|---|---|---|---|---|
| student | int64 | numeric | 24 | 0 (0.0%) |
| tutorial | str | categorical | 2 | 0 (0.0%) |
| quiz | int64 | numeric | 16 | 0 (0.0%) |

## Numeric columns

| Column | n | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|
| student | 24 | 12.5 | 7.071 | 1 | 12.5 | 24 |
| quiz | 24 | 67.5 | 13.29 | 12 | 69 | 84 |

## Group sizes

- **tutorial**: {'T1': 12, 'T2': 12}

## Flags (1)

- [WARNING] `quiz` potential outliers (IQR): 1 value(s) outside [50.88, 87.88] at rows [4]. Check whether they are errors or genuine values before deciding anything.

_Flags are potential problems for a person to review. No observations were modified or removed._
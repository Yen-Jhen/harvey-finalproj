# Data inspection report

Source: `tests/review_validation/data/two_sections.csv` (utf-8-sig)
Dimensions: 30 rows x 3 columns

## Columns

| Column | Type | Kind | Unique | Missing (%) |
|---|---|---|---|---|
| student | int64 | numeric | 30 | 0 (0.0%) |
| section | str | categorical | 2 | 0 (0.0%) |
| score | int64 | numeric | 20 | 0 (0.0%) |

## Numeric columns

| Column | n | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|
| student | 30 | 15.5 | 8.803 | 1 | 15.5 | 30 |
| score | 30 | 73.6 | 7.766 | 58 | 72.5 | 87 |

## Group sizes

- **section**: {'A': 15, 'B': 15}

## Flags (0)

No potential problems detected by the automatic checks.

_Flags are potential problems for a person to review. No observations were modified or removed._
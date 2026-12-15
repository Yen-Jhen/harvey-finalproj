# Data inspection report

Source: `tests/review_validation/data/morning_evening.csv` (utf-8-sig)
Dimensions: 16 rows x 3 columns

## Columns

| Column | Type | Kind | Unique | Missing (%) |
|---|---|---|---|---|
| student | int64 | numeric | 16 | 0 (0.0%) |
| section | str | categorical | 2 | 0 (0.0%) |
| score | int64 | numeric | 12 | 0 (0.0%) |

## Numeric columns

| Column | n | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|
| student | 16 | 8.5 | 4.761 | 1 | 8.5 | 16 |
| score | 16 | 70.06 | 8.426 | 59 | 70.5 | 85 |

## Group sizes

- **section**: {'morning': 8, 'evening': 8}

## Flags (0)

No potential problems detected by the automatic checks.

_Flags are potential problems for a person to review. No observations were modified or removed._
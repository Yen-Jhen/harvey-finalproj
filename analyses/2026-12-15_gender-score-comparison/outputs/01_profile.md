# Data inspection report

Source: `tests/data/messy_labels.csv` (utf-8-sig)
Dimensions: 8 rows x 3 columns

## Columns

| Column | Type | Kind | Unique | Missing (%) |
|---|---|---|---|---|
| gender | str | categorical | 7 | 0 (0.0%) |
| income | str | categorical | 8 | 0 (0.0%) |
| score | int64 | numeric | 8 | 0 (0.0%) |

## Numeric columns

| Column | n | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|
| score | 8 | 71.5 | 2.449 | 68 | 71.5 | 75 |

## Group sizes

- **gender**: {'Female': 2, 'Male': 1, 'male': 1, ' Male': 1, 'FEMALE': 1, 'female': 1, 'F': 1}

## Flags (3)

- [WARNING] `income` numbers stored as text: Most values look numeric but the column was read as text (e.g. thousand separators, units, or codes like 'N/A').
- [WARNING] `gender` inconsistent category labels: Labels that differ only in case/spacing: 'Female' / 'FEMALE' / 'female'; 'Male' / 'male' / ' Male'.
- [WARNING] `gender` small groups: Groups with fewer than 5 observations: {'Female': 2, 'Male': 1, 'male': 1, ' Male': 1, 'FEMALE': 1, 'female': 1, 'F': 1}.

_Flags are potential problems for a person to review. No observations were modified or removed._
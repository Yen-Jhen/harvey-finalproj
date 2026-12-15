# Data Inspection — two-group-score-comparison

## Input files and checksums
`tests/data/clean_two_groups.csv` (10 rows x 3 columns), SHA-256 registered in `inputs.json`.
Outputs: `outputs/01_profile.md`, `outputs/01_profile.json`, `outputs/01_categories.md`.

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| Very small sample (n = 5 per group) | group, score | 10 | Low power; wide confidence intervals; assumption checks (normality) have little ability to detect violations | none needed (stated as a limitation) |

No missing values, no duplicates, no inconsistent group labels (only 'A' and 'B'),
no automatic flags. `score` is integer, range 1–7; no maximum score is documented,
so plausibility cannot be checked against a scale. `id` is a row index, not personal data.
No data modifications or exclusions are needed.

# Data Inspection — quiz score by tutorial group

## Input files and checksums
`tests/review_validation/data/quiz_tutorials.csv` — SHA-256 registered in `inputs.json`.

Source: `outputs/01_profile.md`.

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| Extreme low value: student 5 (T1) has quiz = 12; all other scores are between 58 and 84 (`outputs/01_profile.md` IQR flag) | `quiz` | 1 | Lowers the T1 mean and inflates its SD; may change the comparison. Whether it is an entry error is unknown (no source record). | Decision 1 |

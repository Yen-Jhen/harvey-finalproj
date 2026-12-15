# 02_clean: gender labels before and after Decision 1

Rows in: 8; rows out: 8 (no rows removed)

## Before

| Value (repr) | n |
|---|---|
| 'Female' | 2 |
| 'Male' | 1 |
| 'male' | 1 |
| ' Male' | 1 |
| 'FEMALE' | 1 |
| 'female' | 1 |
| 'F' | 1 |

## After

| Value (repr) | n |
|---|---|
| 'Female' | 4 |
| 'Male' | 3 |
| 'F' | 1 |

Written to `data/processed/2026-12-15_gender-score-comparison_clean.csv`. Label 'F' unchanged (pending P2).

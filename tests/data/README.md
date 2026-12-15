# Synthetic test datasets

Small hand-made datasets whose properties are known **by construction or by
hand calculation**, so tests compare the toolbox against independent values
rather than against itself.

| File | Purpose | Known properties (hand-derived) |
|---|---|---|
| `clean_two_groups.csv` | Clean 2-group comparison | A = 1..5, B = 3..7. Pooled t = -2, df = 8, mean diff = -2, Cohen's d = -2/sqrt(2.5) |
| `welch_groups.csv` | Unequal variances, unequal n | A = 1..5 (var 2.5), C = 2,4,...,14 (var 56/3). Welch t = -5/sqrt(19/6), df = 8.0371 |
| `clean_three_groups.csv` | One-way ANOVA | SSB = 54, SSW = 6, F = 27 on (2, 6), p = 10^-3 exactly; Welch F = 162/7 on (2, 4) |
| `clean_xy.csv` | Correlation / regression | Sxy = 6, Sxx = 10, Syy = 6: r = 6/sqrt(60), slope 0.6, intercept 2.2, R^2 = 0.6; Spearman (x, y_rank_order) = 0.8 |
| `missing.csv` | Missing values | age 2/10, score 1/10, group 1/10 missing |
| `duplicates.csv` | Duplicate rows / IDs | rows 0 and 3 identical; id 1 and id 2 each appear twice |
| `extreme.csv` | Extreme observations | value = 1..9, 100: Q1 = 3.25, Q3 = 7.75, fences [-3.5, 14.5]; point (30, 5.0) is highly influential |
| `messy_labels.csv` | Inconsistent labels | Male/male/' Male', Female/FEMALE/female, plus 'F' (abbreviation, not auto-detectable); income stored as text with thousand separators |
| `unequal_groups.csv` | Unequal group sizes | A n = 20, B n = 3 (ratio 6.67) |

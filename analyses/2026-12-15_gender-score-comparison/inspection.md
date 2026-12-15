# Data Inspection — gender score comparison

## Input files and checksums
`tests/data/messy_labels.csv` — SHA-256 registered in `inputs.json`. 8 rows x 3 columns (`gender`, `income`, `score`).

Sources: `outputs/01_profile.md`, `outputs/01_categories.md` (from `scripts/01_inspect.py`).

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| Case/spacing variants of the same label: 'Male' / 'male' / ' Male'; 'Female' / 'FEMALE' / 'female' | `gender` | 7 (3 Male-type, 4 Female-type) | As-is, the analysis would treat 6 spellings as 6 separate groups of 1–2 rows; the comparison is not meaningful without recoding. | Decision 1 (recoded in `scripts/02_clean.py`; see `outputs/02_clean_summary.md`) |
| Ambiguous abbreviation 'F' (meaning not documented) | `gender` | 1 | Probably Female, but this is an assumption about meaning. Merging adds a row to the Female group; excluding leaves Female n = 4. | pending P2 |
| Very small groups (at most 4 Male-type + 4 Female-type rows even after recoding) | `gender` | all 8 | Low power, wide CIs, assumption checks nearly uninformative. | none needed (limitation) |
| Numbers stored as text ("1,200") | `income` | 7 | Not used by this objective. | none needed |

## Checks with no problem found
- No missing values; `score` is integer, range 68–75, no impossible values apparent.
- No identifying columns.

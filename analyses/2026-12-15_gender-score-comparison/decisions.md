# Decisions — gender score comparison

Records consequential methodological decisions, data modifications,
observation exclusions and changes to the objective, with who decided and why.

### Pending P1

- **Raised:** 2026-12-15T15:38:00+09:00
- **Status:** resolved by Decision 1
- **Category:** data modification
- **Question:** Recode gender case/spacing variants: 'Male','male',' Male' -> 'Male' and 'Female','FEMALE','female' -> 'Female'?
- **Options and consequences:**
  - A: Recode as proposed (in scripts/02_clean.py, writing data/processed/) -> two groups, Male n=3, Female n=4 (plus 'F' per P2)
  - B: Keep labels as they are -> 6+ groups of 1-2 rows; the comparison is not meaningful
- **Harvey's recommendation:** A: the variants differ only in case/leading space, which is almost certainly a data-entry artefact

### Pending P2

- **Raised:** 2026-12-15T15:38:00+09:00
- **Status:** resolved by Decision 2
- **Category:** data modification
- **Question:** What does the label 'F' (1 row) mean, and how should it be handled?
- **Options and consequences:**
  - A: Merge 'F' into Female -> Female n=5, Male n=3
  - B: Keep 'F' as its own group -> a group of n=1, which cannot be compared meaningfully
  - C: Exclude the 'F' row (treat as unknown) -> Female n=4, Male n=3; 1 row excluded
- **Harvey's recommendation:** Confirm with the data owner or codebook first. 'F' very likely means Female (A), but Harvey will not assume the meaning without your confirmation; if unknown, C is the cautious choice

### Decision 1

- **Date:** 2026-12-15T15:38:53+09:00
- **Category:** data modification
- **Question:** Recode gender case/spacing variants: 'Male','male',' Male' -> 'Male' and 'Female','FEMALE','female' -> 'Female'?
- **Options considered:**
  - A: Recode as proposed -> Male n=3, Female n=4 (plus 'F' per P2)
  - B: Keep labels as they are -> 6+ groups of 1-2 rows
- **Choice:** A: Recode case/spacing variants to 'Male' and 'Female'
- **Decided by:** user
- **Reason:** Variants differ only in case/leading space (data-entry artefact); approved by user. 'F' is not included (still open as P2).
- **User's words:** "大小寫和空白的合併可以，F 我還不確定。"
- **Resolves:** P1

### Decision 2

- **Date:** 2026-12-15T16:14:11+09:00
- **Category:** data modification
- **Question:** What does the label 'F' (1 row) mean, and how should it be handled?
- **Options considered:**
  - A: Merge 'F' into Female -> Female n=5, Male n=3
  - B: Keep 'F' as its own group -> group of n=1, not comparable
  - C: Exclude the 'F' row (treat as unknown) -> Female n=4, Male n=3; 1 row excluded, selection-bias risk
  - D: Sensitivity analysis: run the comparison with F excluded and with F merged into Female; user names the primary
- **Choice:** D: Sensitivity analysis. PRIMARY: 'F' treated as unknown and excluded from the two-group comparison (Female n=4, Male n=3). SENSITIVITY: 'F' merged into Female (Female n=5, Male n=3). The raw data is kept unchanged; both scenarios are built in the analysis scripts.
- **Decided by:** user
- **Reason:** Meaning of 'F' cannot be confirmed (no codebook). This is a handling decision for this analysis only and does NOT confirm the true meaning of 'F'. Excluding is not assumed to be neutral: it reduces n and may introduce selection bias; the sensitivity analysis shows whether the classification changes the conclusion.
- **User's words:** "我選擇 D，進行敏感度分析。由於目前無法確認 F 的實際含義，請分別考慮以下兩種假設：1. 假設 F 代表 Female，將其併入 Female。2. 假設 F 為未知類別，將其排除於此次兩組比較之外。第二種情況作為主要分析，第一種作為敏感度分析。這只是本次分析的處理決策，不代表已確認 F 的真實含義。"
- **Resolves:** P2

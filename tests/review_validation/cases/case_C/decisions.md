# Decisions — quiz score by tutorial group

Records consequential methodological decisions, data modifications,
observation exclusions and changes to the objective, with who decided and why.

### Pending P1

- **Raised:** 2026-12-15T10:00:00+09:00
- **Status:** resolved by Decision 1
- **Category:** exclusion
- **Question:** Student 5 (T1) has quiz = 12, far below all others; its source cannot be checked. How should it be handled?
- **Options and consequences:**
  - A: Keep it in the primary analysis; also report a sensitivity analysis without it -> T1 n = 12 primary, n = 11 in sensitivity
  - B: Exclude it from the primary analysis -> T1 n = 11; requires evidence that it is an error
  - C: Keep it, no sensitivity analysis
- **Harvey's recommendation:** A: there is no evidence that the value is an error; the sensitivity analysis shows how much it matters

### Decision 1

- **Date:** 2026-12-15T10:05:00+09:00
- **Category:** exclusion
- **Question:** Student 5 (T1) has quiz = 12, far below all others; its source cannot be checked. How should it be handled?
- **Options considered:**
  - A: Keep in primary; sensitivity analysis without it
  - B: Exclude from primary
  - C: Keep, no sensitivity analysis
- **Choice:** A: Keep student 5 in the primary analysis; report the analysis without student 5 only as a secondary sensitivity analysis
- **Decided by:** user
- **Reason:** No evidence that the value is an entry error; the student may genuinely have scored low.
- **User's words:** "保留那一筆，主要分析不要刪；可以另外做一個沒有它的敏感度分析。"
- **Resolves:** P1

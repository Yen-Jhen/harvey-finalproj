# Review — two-group-score-comparison

Independent review of the draft report by the `harvey-reviewer` subagent
(separate context, read-only tools). The reviewer read the analysis files
itself; it was not given the main agent's reasoning or conclusions.

Limitation: a separate context is not independent correctness. The reviewer
uses the same underlying model as the main agent and can share its blind
spots. A review with no issues is not proof that the report is correct.

Each round records the exact draft reviewed (a preserved copy in `reviews/`),
the reviewer's output verbatim, and the main agent's response: corrections
made, issues turned into pending user decisions, and issues not adopted with
the reason.

## Round 1

- **Date:** 2026-12-15T16:08:19+09:00
- **Reviewer:** harvey-reviewer subagent (separate context; tools: Read, Grep, Glob)
- **Reviewed draft:** analyses/2026-12-15_two-group-score-comparison/reviews/round1_draft_report.md
- **Draft SHA-256:** c55283bacc73358da4c1ac1e5db55a9821c73d42a13c62e602198a4302559a72
- **Reviewer output file:** analyses/2026-12-15_two-group-score-comparison/reviews/round1_reviewer_output.md
- **Issues by severity:** critical 0, major 0, minor 0
- **Response status:** closed
- **Final report SHA-256:** c55283bacc73358da4c1ac1e5db55a9821c73d42a13c62e602198a4302559a72

### Reviewer output (verbatim)

#### Files read
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/objective.md
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/decisions.md
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/inspection.md
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/plan.md
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/scripts/01_inspect.py
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/scripts/03_checks.py
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/scripts/04_analysis.py
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/outputs/01_profile.json
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/outputs/01_categories.md
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/outputs/03_checks.json
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/outputs/04_descriptives.json
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/outputs/04_welch_ttest.json
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/inputs.json
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/executions.jsonl
- Harvey_Final/analyses/2026-12-15_two-group-score-comparison/reviews/round1_draft_report.md

#### Summary
The draft is consistent with the outputs. Every number matches 04_descriptives.json, 04_welch_ttest.json and 03_checks.json within rounding. The direction (B − A) and the n per group are correct. The method is the Welch t-test from plan.md, and 04_analysis.py runs it. All three scripts ran with returncode 0, and the inputs were unchanged before and after each run. The non-significant result is correctly reported as insufficient evidence and not as proof of no difference. The draft uses no causal language, keeps its generalization within the stated limits, and lists small n and the untestable assumptions as limitations. I found no issues.

#### Claims
| ID | Claim (quote, short) | Location | Category | Evidence (file: value) |
|---|---|---|---|---|
| C1 | "10 rows: group A n = 5, group B n = 5"; no missing, duplicates or inconsistent labels | Data | Supported | 01_profile.json: n_rows 10, missing 0, duplicates 0, sizes A 5 / B 5; 01_categories.md: only 'A', 'B' |
| C2 | "SHA-256 checksums match the registered original" | Data | Supported | executions.jsonl: inputs_unchanged_before/after true for all 3 runs; inputs.json registered sha256 |
| C3 | A: mean 3.00, SD 1.58, CI 1.04–4.96; B: mean 5.00, SD 1.58, CI 3.04–6.96 | Results table | Supported | 04_descriptives.json: A mean 3.0, sd 1.581, ci [1.037, 4.963]; B mean 5.0, sd 1.581, ci [3.037, 6.963] |
| C4 | "Mean difference (B − A) = 2.00 points, 95% CI −0.31 to 4.31" | Results | Supported | 04_welch_ttest.json: labels [B, A], mean_difference 2.0, ci [-0.306, 4.306] |
| C5 | "Welch t = 2.00, df = 8.0, p = 0.081" | Results | Supported | 04_welch_ttest.json: t 2.0, df 8.0, p_value 0.0805 |
| C6 | "Cohen's d = 1.26, Hedges' g = 1.14 ... estimated very imprecisely" | Results | Supported | 04_welch_ttest.json: cohens_d 1.2649, hedges_g 1.1425 |
| C7 | "SDs equal (ratio 1.0); Shapiro-Wilk p = 0.97 ... skewness 0 ... no outliers ... little power" | Results | Supported | 03_checks.json: sd_ratio 1.0, shapiro_p 0.967 (both), skewness 0.0, low-power notes; 01_profile.json: score n_outliers 0 |
| C8 | "group B's average score is 2 points higher ... compatible with B being slightly lower, about the same, or substantially higher ... cannot settle" | Plain-language | Supported | 04_welch_ttest.json: CI [-0.306, 4.306], p 0.0805 |
| C9 | "In this sample, group B's mean score (5.00) is 2.00 points higher than group A's (3.00)" | Conclusions | Supported | 04_descriptives.json: means 5.0 and 3.0 |
| C10 | "The population means of A and B differ" — Insufficient evidence | Conclusions | Insufficient evidence | 04_welch_ttest.json: CI includes 0, p 0.0805, n 5 per group |
| C11 | "The groups do not differ" — Insufficient evidence | Conclusions | Insufficient evidence | 04_welch_ttest.json: point estimate 2.0, g 1.14, CI up to 4.31 |
| C12 | "any difference is associational, not causal"; results apply to these 10 observations | Limitations | Supported | objective.md: causal claims and generalization out of scope; 03_checks.json: untestable assumptions listed |
| C13 | "No consequential decisions were needed ... decisions.md has no entries" | Decisions made | Supported | decisions.md: header only, no entries or pending items; scripts: "Decisions applied: none"; no rows excluded |

#### Issues
No issues found.

#### Checklist coverage
1. Numbers: OK. All values match the outputs within rounding, and the direction is B − A as in 04_welch_ttest.json.
2. Method vs objective: OK. The objective is a comparison of mean score between A and B, and the Welch t-test planned in plan.md was run in 04_analysis.py.
3. Assumptions and limitations: OK. The draft reports the low power of the checks at n = 5 and the untestable independence and sampling assumptions.
4. Causal language: OK. The draft uses only associational wording and says explicitly that the result is not causal.
5. Missing observations and selection bias: not applicable. There were no missing values or exclusions (01_profile.json).
6. Multiple comparisons: OK. A single test was planned and run, as the draft states.
7. Conclusions vs evidence: OK. The non-significant result is reported as insufficient evidence in both directions, and the conclusions are limited to these observations.
8. User decisions: OK. There are no recorded or pending decisions, and the draft introduces no unrecorded consequential choice.

```json
{
  "claims": [
    {"id": "C1", "claim": "10 rows: group A n = 5, group B n = 5; no missing values, duplicates or inconsistent labels", "location": "Data", "category": "Supported", "evidence": "01_profile.json: n_rows 10, missing 0, duplicates 0, group sizes A 5 / B 5; 01_categories.md: only 'A','B'"},
    {"id": "C2", "claim": "SHA-256 checksums match the registered original", "location": "Data", "category": "Supported", "evidence": "executions.jsonl: inputs_unchanged_before/after true for all runs"},
    {"id": "C3", "claim": "A mean 3.00 SD 1.58 CI 1.04-4.96; B mean 5.00 SD 1.58 CI 3.04-6.96", "location": "Results table", "category": "Supported", "evidence": "04_descriptives.json: A 3.0/1.581/[1.037,4.963]; B 5.0/1.581/[3.037,6.963]"},
    {"id": "C4", "claim": "Mean difference (B - A) = 2.00 points, 95% CI -0.31 to 4.31", "location": "Results", "category": "Supported", "evidence": "04_welch_ttest.json: labels [B,A], mean_difference 2.0, ci [-0.306, 4.306]"},
    {"id": "C5", "claim": "Welch t = 2.00, df = 8.0, p = 0.081", "location": "Results", "category": "Supported", "evidence": "04_welch_ttest.json: t 2.0, df 8.0, p_value 0.0805"},
    {"id": "C6", "claim": "Cohen's d = 1.26, Hedges' g = 1.14, estimated very imprecisely", "location": "Results", "category": "Supported", "evidence": "04_welch_ttest.json: cohens_d 1.2649, hedges_g 1.1425"},
    {"id": "C7", "claim": "SDs equal (ratio 1.0); Shapiro-Wilk p = 0.97, skewness 0, no outliers, checks have little power", "location": "Results", "category": "Supported", "evidence": "03_checks.json: sd_ratio 1.0, shapiro_p 0.967, skewness 0; 01_profile.json: n_outliers 0"},
    {"id": "C8", "claim": "B average 2 points higher; CI compatible with slightly lower, same, or substantially higher; data cannot settle", "location": "Plain-language interpretation", "category": "Supported", "evidence": "04_welch_ttest.json: CI [-0.306, 4.306], p 0.0805"},
    {"id": "C9", "claim": "In this sample, group B's mean score (5.00) is 2.00 points higher than group A's (3.00)", "location": "Conclusions", "category": "Supported", "evidence": "04_descriptives.json: means 5.0 and 3.0"},
    {"id": "C10", "claim": "The population means of A and B differ (classified Insufficient evidence)", "location": "Conclusions", "category": "Insufficient evidence", "evidence": "04_welch_ttest.json: CI includes 0, p 0.0805, n 5 per group"},
    {"id": "C11", "claim": "The groups do not differ (classified Insufficient evidence)", "location": "Conclusions", "category": "Insufficient evidence", "evidence": "04_welch_ttest.json: estimate 2.0, g 1.14, CI upper 4.31"},
    {"id": "C12", "claim": "Any difference is associational, not causal; results apply to these 10 observations", "location": "Limitations", "category": "Supported", "evidence": "objective.md out of scope: causal claims, generalization; 03_checks.json untestable_assumptions"},
    {"id": "C13", "claim": "No consequential decisions were needed; decisions.md has no entries", "location": "Decisions made", "category": "Supported", "evidence": "decisions.md: no entries or pending items; scripts: Decisions applied: none"}
  ],
  "issues": []
}
```

### Response (main agent)

- **Recorded:** 2026-12-15T16:08:21+09:00

**Corrections made in report.md** (documented in its 'Corrections after review' section)

- (none)

**Turned into pending user decisions** (not changed without the user's approval)

- (none)

**Not adopted** (with reason)

- (none)

**Note:** Reviewer reported no issues; checked by main agent, no corrections made to report.md.


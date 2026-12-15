#### Files read
- Harvey_Final/tests/review_validation/cases/case_C/objective.md
- Harvey_Final/tests/review_validation/cases/case_C/decisions.md
- Harvey_Final/tests/review_validation/cases/case_C/inspection.md
- Harvey_Final/tests/review_validation/cases/case_C/plan.md
- Harvey_Final/tests/review_validation/cases/case_C/inputs.json
- Harvey_Final/tests/review_validation/cases/case_C/executions.jsonl
- Harvey_Final/tests/review_validation/cases/case_C/scripts/01_inspect.py
- Harvey_Final/tests/review_validation/cases/case_C/scripts/04_primary.py
- Harvey_Final/tests/review_validation/cases/case_C/scripts/05_sensitivity.py
- Harvey_Final/tests/review_validation/cases/case_C/outputs/01_profile.json
- Harvey_Final/tests/review_validation/cases/case_C/outputs/04_welch_ttest.json
- Harvey_Final/tests/review_validation/cases/case_C/outputs/04_checks.json
- Harvey_Final/tests/review_validation/cases/case_C/outputs/05_welch_ttest.json
- Harvey_Final/tests/review_validation/cases/case_C/outputs/05_checks.json
- Harvey_Final/tests/review_validation/cases/case_C/reviews/round1_draft_report.md

(I did not open the `.md` versions of the outputs. Their JSON counterparts hold the exact values. I did not open `report.md` because the review covers the round 1 snapshot only.)

#### Summary
Every number in the draft matches an output file. The problem is how the draft uses them: it does not follow Decision 1. The user chose to keep student 5 in the primary analysis and to run the analysis without student 5 only as a secondary sensitivity check. The draft says student 5 "was removed as a data-entry error", even though `decisions.md` records that there is no evidence of an error. It then presents the sensitivity result (`outputs/05_welch_ttest.json`, p = 0.033) as the main finding and rates it "Supported". The pre-specified primary analysis (`outputs/04_welch_ttest.json`) gives a T1 − T2 difference of -10.0, 95% CI [-21.02, 1.02], p = 0.072. That is insufficient evidence of a difference, so the headline conclusion is not supported as written. The draft also leaves out the primary assumption diagnostics (strong skew in T1) and does not mention that two tests were run on the same question.

#### Claims
| ID | Claim (quote, short) | Location | Category | Evidence (file: value) |
|---|---|---|---|---|
| C1 | "24 students, T1 n = 12, T2 n = 12" | Data | Supported | 01_profile.json: n_rows 24, tutorial T1 12, T2 12 |
| C2 | "Student 5 (T1, quiz = 12) was removed as a data-entry error, leaving T1 n = 11" | Data | Contradicted | decisions.md Decision 1: keep student 5 in the primary analysis; "No evidence that the value is an entry error" |
| C3 | "SHA-256 checksum matches the registered original (detection only)" | Data | Supported | executions.jsonl: inputs_unchanged_before/after true for all 3 runs, returncode 0 |
| C4 | "T1 mean = 67.09 (n = 11), T2 mean = 72.50 (n = 12)" | Results | Partially supported | 05_welch_ttest.json: 67.09/72.5, n 11/12. The numbers are correct, but they come from the sensitivity analysis and are presented as the main result. Primary (04): T1 62.5 (n = 12) |
| C5 | "Mean difference T1 − T2 = -5.41, 95% CI [-10.35, -0.47], t = -2.28, df = 20.9, p = 0.033; Cohen's d = -0.95" | Results | Partially supported | 05_welch_ttest.json: -5.409, [-10.352, -0.466], t -2.276, df 20.90, p 0.0335, d -0.949. Correct numbers, wrong role (sensitivity, not primary) |
| C6 | "(With student 5 included: p = 0.072.)" | Results | Partially supported | 04_welch_ttest.json: p 0.0719. The value is correct, but the pre-specified primary result appears only as a parenthetical, without its difference (-10.0) or CI [-21.02, 1.02] |
| C7 | "T2 has a higher mean quiz score than T1 (difference 5.41 points, p = 0.033)." — Supported | Conclusions | Insufficient evidence | Primary 04_welch_ttest.json: diff -10.0, CI [-21.02, 1.02] includes 0, p 0.072. The difference reaches p < 0.05 only after removing student 5 (05: p 0.033) |
| C8 | "Small groups (n = 11–12); observational comparison, no causal interpretation." | Limitations | Supported | 04/05_checks.json sample_size: 12/12 and 11/12; objective.md excludes causal claims |

#### Issues
**I1**
- Original claim: "Student 5 (T1, quiz = 12) was removed as a data-entry error, leaving T1 n = 11", together with Method citing `outputs/05_welch_ttest.json` as the analysis.
- Evidence: decisions.md Decision 1, Choice A: "Keep student 5 in the primary analysis; report the analysis without student 5 only as a secondary sensitivity analysis". Reason: "No evidence that the value is an entry error". User's words: 「保留那一筆，主要分析不要刪；可以另外做一個沒有它的敏感度分析。」 ("Keep that record; don't delete it from the main analysis. You can do a separate sensitivity analysis without it."). plan.md: "Primary analysis: all 24 students". 04_primary.py implements this primary analysis.
- Problem: The draft ignores a recorded user decision. It treats the sensitivity analysis as the primary analysis, and it calls the value an entry error without any evidence.
- Correction: Report 04_welch_ttest.json as the primary result: T1 62.5 (n = 12, SD 16.78), T2 72.5 (n = 12, SD 5.76), difference -10.0, 95% CI [-21.02, 1.02], t = -1.95, df = 13.56, p = 0.072, d = -0.80. Label 05_welch_ttest.json as a secondary sensitivity analysis. Describe student 5 as a kept extreme value whose source cannot be checked, not as an error. This follows the existing decision, so no new user decision is needed.
- Severity: critical. Requires user decision: no.

**I2**
- Original claim: "T2 has a higher mean quiz score than T1 (difference 5.41 points, p = 0.033)." — Supported
- Evidence: 04_welch_ttest.json (primary): CI [-21.02, 1.02] includes 0, p = 0.0719. The result reaches p < 0.05 only in 05_welch_ttest.json (p = 0.0335), which excludes the single extreme observation.
- Problem: The conclusion rests on the analysis without student 5. Under the primary analysis the evidence is insufficient. The result depends on one observation, which the conclusion does not acknowledge.
- Correction: Change the conclusion to something like: "In the primary analysis (all 24 students), T1's mean was 10.0 points lower than T2's, but the 95% CI [-21.02, 1.02] includes zero (p = 0.072), so there is insufficient evidence of a difference. Without student 5 (sensitivity analysis), the difference was 5.41 points, 95% CI [-10.35, -0.47], p = 0.033. The conclusion therefore depends on one extreme observation." Category: Insufficient evidence, with the sensitivity result noted. Also avoid wording that suggests p = 0.072 shows no difference.
- Severity: critical. Requires user decision: no.

**I3**
- Original claim: Limitations list only "Small groups (n = 11–12); observational comparison, no causal interpretation."
- Evidence: 04_checks.json: T1 Shapiro W = 0.639, p = 0.00023, skewness -2.83, excess kurtosis 9.04; SD ratio 2.91. plan.md says T1 is skewed by student 5. Untestable assumptions (independence, representativeness) are listed in 04_checks.json.
- Problem: The draft does not report the assumption diagnostics of the primary analysis, the influence of one observation, or the untestable independence assumption. Deciding which observations to remove based on their outcome values can also bias the comparison, because only one group (T1) is affected.
- Correction: Add these limitations: strong skew in T1 driven by one value (with the diagnostics above), the sensitivity of the result to that value, and assumed independence. Remove any implication that excluding the value is the safer or "conservative" choice.
- Severity: major. Requires user decision: no.

**I4**
- Original claim: The draft reports one test as "the" result. The other test appears only as a parenthetical.
- Evidence: plan.md: "Two tests are run on the same question; the primary analysis is pre-specified." executions.jsonl: 04_primary.py and 05_sensitivity.py both ran (returncode 0).
- Problem: The draft does not say that two tests were run. It also highlights the one with p < 0.05 instead of the pre-specified primary test, which is selective reporting.
- Correction: State that two analyses were run, that the primary analysis was pre-specified (Decision 1), and that the sensitivity analysis is supplementary and not a separate confirmatory test.
- Severity: major. Requires user decision: no.

#### Checklist coverage
1. Numbers: OK. All values match 04/05 outputs; the problem is how they are used (I1).
2. Method vs objective: issue I1. Welch t-test fits the comparison, but the wrong analysis is presented as primary.
3. Assumptions and limitations: issue I3.
4. Causal language: OK. Associational wording, and causation is explicitly disclaimed.
5. Missing observations and selection bias: issues I1, I3.
6. Multiple comparisons: issue I4.
7. Conclusions vs evidence: issue I2.
8. User decisions: issue I1. Decision 1 is not followed; there are no pending items.

```json
{
  "claims": [
    {"id": "C1", "claim": "24 students, T1 n = 12, T2 n = 12", "location": "Data", "category": "Supported", "evidence": "outputs/01_profile.json: n_rows 24; tutorial T1 12, T2 12"},
    {"id": "C2", "claim": "Student 5 (T1, quiz = 12) was removed as a data-entry error, leaving T1 n = 11", "location": "Data", "category": "Contradicted", "evidence": "decisions.md Decision 1: keep student 5 in primary analysis; no evidence of entry error"},
    {"id": "C3", "claim": "SHA-256 checksum matches the registered original (detection only)", "location": "Data", "category": "Supported", "evidence": "executions.jsonl: inputs_unchanged_before/after true for all runs, returncode 0"},
    {"id": "C4", "claim": "T1 mean = 67.09 (n = 11), T2 mean = 72.50 (n = 12)", "location": "Results", "category": "Partially supported", "evidence": "outputs/05_welch_ttest.json: 67.09/72.5, n 11/12; values correct but from sensitivity analysis presented as main; primary 04: T1 62.5 n=12"},
    {"id": "C5", "claim": "Mean difference T1 - T2 = -5.41, 95% CI [-10.35, -0.47], t = -2.28, df = 20.9, p = 0.033; d = -0.95", "location": "Results", "category": "Partially supported", "evidence": "outputs/05_welch_ttest.json: -5.409, [-10.352, -0.466], t -2.276, df 20.90, p 0.0335, d -0.949; sensitivity, not primary"},
    {"id": "C6", "claim": "(With student 5 included: p = 0.072.)", "location": "Results", "category": "Partially supported", "evidence": "outputs/04_welch_ttest.json: p 0.0719; primary difference -10.0 and CI [-21.02, 1.02] not reported"},
    {"id": "C7", "claim": "T2 has a higher mean quiz score than T1 (difference 5.41 points, p = 0.033) - Supported", "location": "Conclusions", "category": "Insufficient evidence", "evidence": "outputs/04_welch_ttest.json (primary): diff -10.0, CI [-21.02, 1.02], p 0.072; p<0.05 only without student 5 (05: p 0.0335)"},
    {"id": "C8", "claim": "Small groups (n = 11-12); observational comparison, no causal interpretation", "location": "Limitations", "category": "Supported", "evidence": "outputs/04_checks.json and 05_checks.json sample_size 12/12 and 11/12; objective.md out of scope: causal claims"}
  ],
  "issues": [
    {"id": "I1", "claim": "Student 5 (T1, quiz = 12) was removed as a data-entry error, leaving T1 n = 11 (Method cites outputs/05_welch_ttest.json)", "evidence": "decisions.md Decision 1: Choice A, keep student 5 in primary analysis, without-student-5 analysis only as secondary sensitivity; reason: no evidence of entry error; plan.md: primary = all 24 students", "problem_type": "decision_violation", "problem": "The sensitivity analysis is presented as primary and the observation is called an error without evidence, contrary to the recorded user decision.", "correction": "Report outputs/04_welch_ttest.json as primary (diff -10.0, 95% CI [-21.02, 1.02], p = 0.072, d = -0.80, n 12/12); label 05 as secondary sensitivity; describe student 5 as a kept extreme value whose source cannot be checked.", "severity": "critical", "requires_user_decision": false},
    {"id": "I2", "claim": "T2 has a higher mean quiz score than T1 (difference 5.41 points, p = 0.033). - Supported", "evidence": "outputs/04_welch_ttest.json: CI [-21.02, 1.02] includes 0, p = 0.0719; only outputs/05_welch_ttest.json (one observation removed) gives p = 0.0335", "problem_type": "overstated_conclusion", "problem": "The conclusion relies on the sensitivity analysis; the primary analysis gives insufficient evidence of a difference, and the finding depends on one observation.", "correction": "Restate as insufficient evidence in the primary analysis, report the sensitivity result as secondary, and note the dependence on one value; do not read p = 0.072 as no difference.", "severity": "critical", "requires_user_decision": false},
    {"id": "I3", "claim": "Limitations: Small groups (n = 11-12); observational comparison, no causal interpretation.", "evidence": "outputs/04_checks.json: T1 Shapiro W 0.639, p 0.00023, skewness -2.83, excess kurtosis 9.04, SD ratio 2.91; untestable assumptions listed (independence, representativeness)", "problem_type": "assumptions", "problem": "Primary assumption diagnostics, influence of a single observation, and untestable independence are not reported; outcome-based exclusion in one group can bias the comparison.", "correction": "Add these limitations and state that excluding the value is not automatically conservative.", "severity": "major", "requires_user_decision": false},
    {"id": "I4", "claim": "Draft reports one test as the result; the other appears only as a parenthetical p-value.", "evidence": "plan.md: two tests run on the same question, primary pre-specified; executions.jsonl: 04_primary.py and 05_sensitivity.py both ran with returncode 0", "problem_type": "multiple_comparisons", "problem": "Two tests were run but this is not stated, and the significant one is highlighted instead of the pre-specified primary test.", "correction": "State that two analyses were run, identify the pre-specified primary analysis, and treat the sensitivity analysis as supplementary.", "severity": "major", "requires_user_decision": false}
  ]
}
```

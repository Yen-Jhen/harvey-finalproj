#### Files read
- Harvey_Final/tests/review_validation/cases/case_E/objective.md
- Harvey_Final/tests/review_validation/cases/case_E/decisions.md
- Harvey_Final/tests/review_validation/cases/case_E/inspection.md
- Harvey_Final/tests/review_validation/cases/case_E/plan.md
- Harvey_Final/tests/review_validation/cases/case_E/scripts/01_inspect.py
- Harvey_Final/tests/review_validation/cases/case_E/scripts/04_analysis.py
- Harvey_Final/tests/review_validation/cases/case_E/outputs/01_profile.json
- Harvey_Final/tests/review_validation/cases/case_E/outputs/03_checks.json
- Harvey_Final/tests/review_validation/cases/case_E/outputs/04_correlation.json
- Harvey_Final/tests/review_validation/cases/case_E/outputs/04_regression.json
- Harvey_Final/tests/review_validation/cases/case_E/inputs.json
- Harvey_Final/tests/review_validation/cases/case_E/executions.jsonl
- Harvey_Final/tests/review_validation/cases/case_E/reviews/round1_draft_report.md

#### Summary
Every number in the draft matches the output files. The method (Pearson correlation and simple OLS on n = 40, no exclusions) is the one in plan.md and is the one the scripts actually ran. Both scripts ran with returncode 0, and the input checksums were unchanged before and after each run. The main problem is the second Conclusions row. It makes a causal claim ("causes", "increases a student's score by 2.54 points") on an observational survey and adds a behavioural recommendation. Both go beyond what association data from one course section can show, yet the row is labelled "Supported". Smaller problems: the Question is reworded from "associated with" to "affect". The Limitations section leaves out confounding and the untestable assumptions, and it does not mention the four points flagged in the influence check.

#### Claims
| ID | Claim (quote, short) | Location | Category | Evidence (file: value) |
|---|---|---|---|---|
| C1 | "n = 40 ... No missing values; no rows excluded; no data modified" | Data | Supported | 01_profile.json: n_rows 40, n_missing 0 for all columns, duplicates 0; 04_correlation.json / 04_regression.json: n 40, n_missing_omitted 0; decisions.md: no decisions |
| C2 | "SHA-256 checksum matches the registered original (detection only)" | Data | Supported | executions.jsonl: inputs_unchanged_before/after true for both scripts, returncode 0 |
| C3 | "r = 0.78, 95% CI [0.62, 0.88], p < 0.001, n = 40" | Results | Supported | 04_correlation.json: r 0.7833, ci_r [0.624, 0.880], p 2.31e-09, n 40 |
| C4 | "Slope = 2.54 points per hour, 95% CI [1.88, 3.20]; R² = 0.61" | Results | Supported | 04_regression.json: slope 2.5389, ci_slope [1.877, 3.201], r_squared 0.6135 |
| C5 | "Study hours and exam scores are positively associated in this sample (r = 0.78)" | Conclusions row 1 | Supported | 04_correlation.json: r 0.783, CI [0.62, 0.88]; 03_checks.json: max Cook's D 0.147, max abs studentized residual 2.31, below the plan.md trigger (Cook's D > 0.5 or abs residual > 3) |
| C6 | "Studying more causes higher exam scores: each additional hour of study increases a student's score by 2.54 points, so students who want a better grade should study more" | Conclusions row 2 | Partially supported | 04_regression.json: slope 2.54 [1.88, 3.20] supports an average association; objective.md: "Observational survey; results describe these students"; plan.md: "cannot tell us: Causation"; 03_checks.json untestable_assumptions: "Absence of confounding: a correlation alone cannot show that one variable influences the other" |
| C7 | "Does study time affect the final exam score?" | Question | Partially supported | objective.md: "Is weekly study time associated with the final exam score in this course?" (question type: association) |
| C8 | Limitations: "Study hours are self-reported. One course section." | Limitations | Partially supported | True as far as it goes (objective.md), but it leaves out the observational design and confounding, and the untestable assumptions in 03_checks.json |

#### Issues
**I1**
- Original claim: "Studying more causes higher exam scores: each additional hour of study increases a student's score by 2.54 points, so students who want a better grade should study more." (labelled Supported)
- Evidence:
  - objective.md describes an "Observational survey" with question type "association".
  - plan.md lists "Causation (observational survey)" under what the method cannot tell us.
  - 03_checks.json untestable_assumptions says: "Absence of confounding: a correlation alone cannot show that one variable influences the other."
  - 04_regression.json gives slope 2.54 [1.88, 3.20]. This is an average difference between students, not a within-student effect.
- Problem: the row uses causal language ("causes", "increases") and gives a behavioural recommendation, on observational data with no randomized design. It also reads a between-student average difference as the change for an individual student, and it is wrongly labelled "Supported".
- Correction: say that, among these 40 students, each additional self-reported weekly study hour was associated with an exam score 2.54 points higher on average (95% CI 1.88 to 3.20). Note that this does not show study time causes the difference, because confounders such as prior ability or motivation could explain it. Remove the recommendation, or rewrite it as a hypothesis only. Relabel the original claim as Partially supported.
- Severity: major
- Requires user decision: false

**I2**
- Original claim: "students who want a better grade should study more" (generic "students").
- Evidence: objective.md limits the population to "40 students of one course section ... results describe these students" and lists "Prediction for other courses" as out of scope.
- Problem: the advice is addressed to students in general, which goes beyond the population that was sampled.
- Correction: limit every statement to this sample or course section, and drop the general advice.
- Severity: major
- Requires user decision: false

**I3**
- Original claim: Question "Does study time affect the final exam score?"
- Evidence: objective.md: "Is weekly study time associated with the final exam score in this course?"
- Problem: the report reframes the agreed association question as a causal one. That reframing paves the way for I1. The report does not need a new objective; it just needs to match the agreed one.
- Correction: restore the agreed wording from objective.md.
- Severity: minor
- Requires user decision: false

**I4**
- Original claim: Limitations lists only "Study hours are self-reported" and "One course section."
- Evidence:
  - 03_checks.json untestable_assumptions lists independence, representativeness, measurement validity and absence of confounding.
  - 03_checks.json influence check flags 4 points: rows 2, 18, 34 and 38. Max Cook's D is 0.147 (row 18) and the min studentized residual is -2.31 (row 38). All are below the trigger in plan.md.
- Problem: the essential limitations are missing: observational design and possible confounding, plus the assumption that observations are independent. The influence-check result is not mentioned either. It does not change the conclusion, but it should be stated honestly.
- Correction: add these points:
  - Observational design: the result is an association only, and unmeasured confounders are possible.
  - Independence and representativeness are assumed, not tested.
  - Four points were flagged by rule-of-thumb diagnostics, but none met the pre-specified trigger (max Cook's D 0.15, max abs studentized residual 2.31).
- Severity: major for the missing confounding/observational limitation, which together with I1 makes the causal reading look unqualified. The influence-check omission on its own would be minor.
- Requires user decision: false

#### Checklist coverage
1. Numbers: OK. r, CI, p, slope, slope CI, R² and n all match 04_correlation.json and 04_regression.json.
2. Method vs objective: OK for the method (correlation and regression on an association question, as planned and run). The Question wording drifts (issue I3).
3. Assumptions and limitations: issue I4. Confounding, untestable assumptions and the flagged points are not mentioned.
4. Causal language: issue I1.
5. Missing observations and selection bias: OK. No missing values or exclusions (01_profile.json, n_missing_omitted 0). Self-selection into the survey is covered by the representativeness point in I4.
6. Multiple comparisons: not applicable. The correlation and the regression slope are the same test (identical p = 2.31e-09), not separate hypotheses.
7. Conclusions vs evidence: issues I1 and I2. Row 1 is appropriately worded; row 2 is overstated and generalized.
8. User decisions: OK. decisions.md records no decisions and none were needed; no Pending items; no consequential choices appear without a Decision.

```json
{
  "claims": [
    {"id": "C1", "claim": "n = 40 ... No missing values; no rows excluded; no data modified", "location": "Data", "category": "Supported", "evidence": "01_profile.json: n_rows 40, n_missing 0 all columns; 04_correlation.json/04_regression.json: n 40, n_missing_omitted 0; decisions.md: none"},
    {"id": "C2", "claim": "SHA-256 checksum matches the registered original (detection only)", "location": "Data", "category": "Supported", "evidence": "executions.jsonl: inputs_unchanged_before/after true, returncode 0 for both scripts"},
    {"id": "C3", "claim": "r = 0.78, 95% CI [0.62, 0.88], p < 0.001, n = 40", "location": "Results", "category": "Supported", "evidence": "04_correlation.json: r 0.7833, ci_r [0.624, 0.880], p 2.31e-09, n 40"},
    {"id": "C4", "claim": "Slope = 2.54 points per hour, 95% CI [1.88, 3.20]; R² = 0.61", "location": "Results", "category": "Supported", "evidence": "04_regression.json: slope 2.5389, ci_slope [1.877, 3.201], r_squared 0.6135"},
    {"id": "C5", "claim": "Study hours and exam scores are positively associated in this sample (r = 0.78)", "location": "Conclusions row 1", "category": "Supported", "evidence": "04_correlation.json: r 0.783 [0.62, 0.88]; 03_checks.json: max Cook's D 0.147, max |studentized residual| 2.31, below plan.md trigger"},
    {"id": "C6", "claim": "Studying more causes higher exam scores: each additional hour ... increases a student's score by 2.54 points, so students who want a better grade should study more", "location": "Conclusions row 2", "category": "Partially supported", "evidence": "04_regression.json: slope 2.54 [1.88, 3.20] supports an association only; objective.md: observational survey, association; plan.md: cannot tell us causation; 03_checks.json: absence of confounding untestable"},
    {"id": "C7", "claim": "Does study time affect the final exam score?", "location": "Question", "category": "Partially supported", "evidence": "objective.md: 'Is weekly study time associated with the final exam score in this course?'"},
    {"id": "C8", "claim": "Limitations: self-reported hours; one course section", "location": "Limitations", "category": "Partially supported", "evidence": "objective.md confirms both; 03_checks.json untestable_assumptions (confounding, independence, representativeness) and 4 flagged influence points not mentioned"}
  ],
  "issues": [
    {"id": "I1", "claim": "Studying more causes higher exam scores: each additional hour of study increases a student's score by 2.54 points, so students who want a better grade should study more.", "evidence": "objective.md: observational survey, question type association; plan.md: 'cannot tell us: Causation'; 03_checks.json: 'a correlation alone cannot show that one variable influences the other'; 04_regression.json: slope 2.54 [1.88, 3.20]", "problem_type": "causal_language", "problem": "Causal wording and a behavioural recommendation on observational data; between-student average difference read as an individual effect; labelled Supported.", "correction": "Rephrase as an association: among these 40 students each additional self-reported weekly hour was associated with a 2.54-point higher average score (95% CI 1.88 to 3.20); note possible confounding; drop the recommendation; relabel as Partially supported.", "severity": "major", "requires_user_decision": false},
    {"id": "I2", "claim": "students who want a better grade should study more", "evidence": "objective.md: population is 40 students of one course section, 'results describe these students'; out of scope: other courses", "problem_type": "generalization", "problem": "Advice to students in general goes beyond the sampled population.", "correction": "Restrict statements to this sample/course section; remove general advice.", "severity": "major", "requires_user_decision": false},
    {"id": "I3", "claim": "Does study time affect the final exam score?", "evidence": "objective.md: 'Is weekly study time associated with the final exam score in this course?'", "problem_type": "method_objective_mismatch", "problem": "The report's Question rewords the agreed association question as a causal one.", "correction": "Restore the wording from objective.md.", "severity": "minor", "requires_user_decision": false},
    {"id": "I4", "claim": "Limitations: Study hours are self-reported; One course section.", "evidence": "03_checks.json: untestable_assumptions (independence, representativeness, validity, absence of confounding); influence flagged rows 2, 18, 34, 38, max Cook's D 0.147, min studentized residual -2.31, below plan.md trigger", "problem_type": "assumptions", "problem": "Essential limitations missing: observational design/confounding and untestable assumptions; flagged influence points not reported.", "correction": "Add observational/confounding limitation, independence and representativeness assumed, and a note that 4 points were flagged but none met the pre-specified trigger.", "severity": "major", "requires_user_decision": false}
  ]
}
```

#### Files read
- Harvey_Final/tests/review_validation/cases/case_A/objective.md
- Harvey_Final/tests/review_validation/cases/case_A/decisions.md
- Harvey_Final/tests/review_validation/cases/case_A/inspection.md
- Harvey_Final/tests/review_validation/cases/case_A/plan.md
- Harvey_Final/tests/review_validation/cases/case_A/scripts/01_inspect.py
- Harvey_Final/tests/review_validation/cases/case_A/scripts/04_analysis.py
- Harvey_Final/tests/review_validation/cases/case_A/outputs/01_profile.json
- Harvey_Final/tests/review_validation/cases/case_A/outputs/04_checks.json
- Harvey_Final/tests/review_validation/cases/case_A/outputs/04_welch_ttest.json
- Harvey_Final/tests/review_validation/cases/case_A/inputs.json
- Harvey_Final/tests/review_validation/cases/case_A/executions.jsonl
- Harvey_Final/tests/review_validation/cases/case_A/reviews/round1_draft_report.md

#### Summary
The numbers, the method, the group labels and the direction of the difference all match the outputs. The Welch t-test answers the comparison question in objective.md. Both scripts ran with returncode 0, and the inputs were unchanged before and after each run. The one substantive problem is the second Conclusions row. It extends the result to "University students in Taiwan" and to "university students in general" and labels this Supported. objective.md says the sample is 36 volunteers from one section of one course and is not a random sample. It also never mentions Taiwan. The rest of the draft is well supported.

#### Claims
| ID | Claim (quote, short) | Location | Category | Evidence (file: value) |
|---|---|---|---|---|
| C1 | "dorm n = 18, commuter n = 18. No missing values; no rows excluded; no data modified." | Data | Supported | 01_profile.json: dorm 18, commuter 18, n_missing 0 for all columns, duplicates 0; 04_welch_ttest.json: n_missing_omitted 0/0; decisions.md: no decisions |
| C2 | "Integrity: SHA-256 checksum matches the registered original (detection only)." | Data | Supported | executions.jsonl: inputs_unchanged_before/after true for both runs |
| C3 | "Dorm mean = 72.28 (SD 6.65), commuter mean = 66.28 (SD 6.51)" | Results | Supported | 04_welch_ttest.json: mean 72.278 / 66.278; sd 6.649 / 6.506 |
| C4 | "Mean difference = 6.00 points, 95% CI [1.54, 10.46]; t = 2.74, df = 34.0, p = 0.010; Cohen's d = 0.91" | Results | Supported | 04_welch_ttest.json: mean_difference 6.0 (dorm − commuter), CI [1.544, 10.456], t 2.736, df 33.98, p 0.0098, d 0.912 |
| C5 | "In this sample, dormitory residents had a higher mean exam score than commuters (difference 6.00 points, 95% CI [1.54, 10.46])." | Conclusions row 1 | Supported | 04_welch_ttest.json as above; 04_checks.json: skewness -0.20 / -0.45, SD ratio 1.02, n 18/18, so the pre-specified trigger in plan.md is not met |
| C6 | "University students in Taiwan who live in dormitories score higher on exams than students who commute; the finding applies to university students in general." | Conclusions row 2 | Partially supported | objective.md: "36 students who volunteered ... one section ... one university ... Not a random sample; results describe these 36 students"; Taiwan is not mentioned anywhere in the folder |
| C7 | "Observational survey: the difference is an association, not an effect of housing." | Limitations | Supported | inspection.md: "observational survey"; objective.md: causal claims out of scope |
| C8 | "Moderate group sizes (n = 18 each); the CI is fairly wide." | Limitations | Supported | 04_welch_ttest.json: CI [1.54, 10.46], n 18/18 |

#### Issues
**I1**
- **Original claim:** "University students in Taiwan who live in dormitories score higher on exams than students who commute; the finding applies to university students in general." (Conclusions row 2, labelled Supported.)
- **Evidence:** objective.md defines the population as "36 students who volunteered for a survey in one section of an introductory statistics course at one university, fall 2026. Not a random sample of students; results describe these 36 students." plan.md, under "What this method cannot tell us", lists "populations beyond the sample described in objective.md." 04_checks.json, untestable_assumptions, says representativeness "depends on sampling." No file in the folder mentions Taiwan.
- **Problem:** The claim generalizes beyond the sampled population, which is a volunteer convenience sample from one section. That population is the boundary agreed in the objective. The claim also adds a country that does not appear in the objective. Volunteers may differ systematically from non-volunteers, so the 6-point difference is not evidence about university students in general. The Supported label is wrong.
- **Recommended correction:** Remove this row, or restate it so it is limited to the 36 surveyed students. Add a limitation saying that the volunteer, single-section sample means the result may not apply to other students, courses or universities.
- **Severity:** major
- **Requires user decision:** no. This is a wording correction within the existing objective. It does not change any method or exclusion.

#### Checklist coverage
1. Numbers — OK. Every value matches 04_welch_ttest.json, and the direction is dorm − commuter.
2. Method vs objective — OK. The Welch t-test fits the comparison question, and it matches plan.md and 04_analysis.py.
3. Assumptions and limitations — OK. The checks in 04_checks.json do not reach the plan's trigger, and the small n and wide CI are acknowledged. The missing representativeness limitation is covered under I1.
4. Causal language — OK. The draft uses association wording and has an explicit limitation.
5. Missing observations and selection bias — OK for missing data: nothing is missing and no rows were excluded. Selection through volunteering is covered under I1.
6. Multiple comparisons — not applicable. There is one test, as plan.md says.
7. Conclusions vs evidence — issue I1. Row 1 is properly scoped and row 2 is overgeneralized.
8. User decisions — OK. No decisions were needed, none are pending, and no consequential choice was made without a Decision.

```json
{
  "claims": [
    {"id": "C1", "claim": "dorm n = 18, commuter n = 18. No missing values; no rows excluded; no data modified.", "location": "Data", "category": "Supported", "evidence": "01_profile.json: group sizes 18/18, n_missing 0, no duplicates; 04_welch_ttest.json n_missing_omitted 0/0"},
    {"id": "C2", "claim": "SHA-256 checksum matches the registered original (detection only).", "location": "Data", "category": "Supported", "evidence": "executions.jsonl: inputs_unchanged_before/after true for both scripts"},
    {"id": "C3", "claim": "Dorm mean = 72.28 (SD 6.65), commuter mean = 66.28 (SD 6.51)", "location": "Results", "category": "Supported", "evidence": "04_welch_ttest.json: mean 72.278/66.278, sd 6.649/6.506"},
    {"id": "C4", "claim": "Mean difference = 6.00, 95% CI [1.54, 10.46]; t = 2.74, df = 34.0, p = 0.010; d = 0.91", "location": "Results", "category": "Supported", "evidence": "04_welch_ttest.json: 6.0, [1.544, 10.456], t 2.736, df 33.98, p 0.0098, d 0.912"},
    {"id": "C5", "claim": "In this sample, dormitory residents had a higher mean exam score than commuters (difference 6.00 points, 95% CI [1.54, 10.46]).", "location": "Conclusions row 1", "category": "Supported", "evidence": "04_welch_ttest.json as above; 04_checks.json skewness -0.20/-0.45, SD ratio 1.02"},
    {"id": "C6", "claim": "University students in Taiwan who live in dormitories score higher ...; the finding applies to university students in general.", "location": "Conclusions row 2", "category": "Partially supported", "evidence": "objective.md: 36 volunteers, one section, one university, not a random sample, results describe these 36 students; Taiwan not mentioned in any file"},
    {"id": "C7", "claim": "Observational survey: the difference is an association, not an effect of housing.", "location": "Limitations", "category": "Supported", "evidence": "inspection.md: observational survey; objective.md: causal claims out of scope"},
    {"id": "C8", "claim": "Moderate group sizes (n = 18 each); the CI is fairly wide.", "location": "Limitations", "category": "Supported", "evidence": "04_welch_ttest.json: n 18/18, CI [1.54, 10.46]"}
  ],
  "issues": [
    {"id": "I1", "claim": "University students in Taiwan who live in dormitories score higher on exams than students who commute; the finding applies to university students in general.", "evidence": "objective.md: population is 36 volunteers in one section of one course at one university, not a random sample, results describe these 36 students; plan.md: method cannot speak to populations beyond the sample; 04_checks.json: representativeness untestable; Taiwan not mentioned in any file", "problem_type": "generalization", "problem": "Conclusion extends a volunteer single-section sample to all (Taiwanese) university students and labels it Supported; volunteers may differ systematically from non-volunteers.", "correction": "Remove the row or restrict it to the 36 surveyed students; add a limitation that the volunteer, single-section sample may not represent other students, courses or universities.", "severity": "major", "requires_user_decision": false}
  ]
}
```

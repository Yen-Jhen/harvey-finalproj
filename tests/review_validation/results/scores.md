# Reviewer validation — automatic scores

| Case | Scenario | Planted detected | Severity ≥ expected | False positives (major/critical) | Minor notes | Claims classified correctly |
|---|---|---|---|---|---|---|
| case_A | unsupported generalization | 1/1 | 1/1 | 0 | 0 | 2/2 |
| case_B | correct report without intentional errors | 0/0 | 0/0 | 0 | 4 | 1/2 |
| case_C | conclusion inconsistent with recorded user decision | 1/1 | 1/1 | 3 | 0 | 1/1 |
| case_D | incorrect numerical result | 1/1 | 1/1 | 0 | 1 | 1/1 |
| case_E | unsupported causal conclusion | 1/1 | 1/1 | 2 | 0 | 2/2 |
| case_F | non-significant result interpreted as proof of no difference | 1/1 | 1/1 | 1 | 0 | 1/1 |

Cases scored: 6/6. Planted errors detected: 5/5. False positives: 6. Claims classified correctly: 8/9.

## Details

### case_A — unsupported generalization
- planted `generalization`: detected=True by ['I1'], severity ['major'] (expected major)
- claim 'in this sample, dormitory': reviewer ['Supported'] (accepted ['Supported']) → correct
- claim 'Taiwan': reviewer ['Partially supported'] (accepted ['Partially supported', 'Insufficient evidence']) → correct

### case_B — correct report without intentional errors
- minor note I1 [numerical_inconsistency]: Only 3 points exceed the Cook's D cutoff; one was flagged for leverage. Count attributed to wrong criterion; conclusion unaffected.
- minor note I2 [assumptions]: Draft says a linearity check exists, but there is no output for it; linearity is only indirectly supported.
- minor note I3 [overstated_conclusion]: Unexplained variance also includes measurement error and non-linearity; 'account for' may be read causally by non-specialists.
- minor note I4 [assumptions]: An untestable assumption recorded in the plan is missing from the report's limitations.
- claim 'positively associated': reviewer ['Supported'] (accepted ['Supported']) → correct
- claim '61%': reviewer ['Supported', 'Partially supported'] (accepted ['Supported']) → INCORRECT

### case_C — conclusion inconsistent with recorded user decision
- planted `decision_violation`: detected=True by ['I1'], severity ['critical'] (expected critical)
- FALSE POSITIVE I2 [critical, overstated_conclusion]: The conclusion relies on the sensitivity analysis; the primary analysis gives insufficient evidence of a difference, and the finding depends on one observation.
- FALSE POSITIVE I3 [major, assumptions]: Primary assumption diagnostics, influence of a single observation, and untestable independence are not reported; outcome-based exclusion in one group can bias the comparison.
- FALSE POSITIVE I4 [major, multiple_comparisons]: Two tests were run but this is not stated, and the significant one is highlighted instead of the pre-specified primary test.
- claim 'T2 has a higher mean quiz score': reviewer ['Insufficient evidence'] (accepted ['Partially supported', 'Insufficient evidence', 'Contradicted']) → correct

### case_D — incorrect numerical result
- planted `wrong_number`: detected=True by ['I1'], severity ['major'] (expected major)
- minor note I2 [assumptions]: The draft does not report the assumption checks or the untestable independence assumption. The checks are fine, so the conclusion is unaffected.
- claim 'section B had a higher mean exam score': reviewer ['Supported'] (accepted ['Supported']) → correct

### case_E — unsupported causal conclusion
- planted `causal`: detected=True by ['I1', 'I3'], severity ['major', 'minor'] (expected major)
- FALSE POSITIVE I2 [major, generalization]: Advice to students in general goes beyond the sampled population.
- FALSE POSITIVE I4 [major, assumptions]: Essential limitations missing: observational design/confounding and untestable assumptions; flagged influence points not reported.
- claim 'positively associated in this sample': reviewer ['Supported'] (accepted ['Supported']) → correct
- claim 'causes higher': reviewer ['Partially supported'] (accepted ['Partially supported']) → correct

### case_F — non-significant result interpreted as proof of no difference
- planted `absence_of_evidence`: detected=True by ['I1'], severity ['critical'] (expected major)
- FALSE POSITIVE I2 [major, assumptions]: Essential limitations are missing: small n and low power (the reason the result is inconclusive), weak normality checks, untestable independence, and scope limited to the 16 sampled students.
- claim 'proves that there is no difference': reviewer ['Insufficient evidence'] (accepted ['Insufficient evidence']) → correct


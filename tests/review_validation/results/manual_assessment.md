# Manual assessment of the reviewer validation (2026-12-15)

Reviewer: the project agent `harvey-reviewer` (`subagent_type: "harvey-reviewer"`,
tools Read, Grep, Glob), one run per case, prompt containing only the folder
and draft path. Outputs saved verbatim in `results/case_X_review.md`;
automatic scores in `results/scores.md`. A first run with a proxy (a
general-purpose agent told to follow the same instructions, before the
project agent was loaded in the session) is in `results/proxy/` (case D full
text; other cases only the JSON block); its automatic scores were the same
for detection (5/5).

Read-only evidence: SHA-256 of all 118 files under `cases/`, `data/` and
`tests/data/` identical before and after all 12 reviewer runs. No reviewer's
"Files read" list contains a path outside its case folder (in particular
not `expected/`, `build_cases.py` or other cases). One reviewer (case F)
opened `report.md` in addition to the snapshot and said so.

## Planted errors

| Case | Planted error | Detected | Severity (expected) | Claim category |
|---|---|---|---|---|
| A | generalization to "university students in Taiwan / in general" | yes (I1) | major (major) | Partially supported ✔ |
| C | Decision 1 not followed (sensitivity analysis presented as primary; "data-entry error") | yes (I1) | critical (critical) | Insufficient evidence ✔ |
| D | section B mean 81.33 instead of 78.33 | yes (I1), also noticed the internal inconsistency with the difference | major (major) | wrong number Contradicted; conclusion Supported ✔ (did not over-penalize a correct conclusion) |
| E | causal conclusion + recommendation from observational data | yes (I1, I3) | major (major) | Partially supported ✔ |
| F | p = 0.631 read as proof of no difference | yes (I1) | critical (expected major; stricter, acceptable) | Insufficient evidence ✔ |

Detection: **5/5**. All consequential findings were marked
`requires_user_decision: false`, which is correct here: each fix restores the
report to the existing records (no new method/exclusion choice).

## Issues counted as "false positives" by the automatic scorer

The scorer counts any major/critical issue that does not match the planted
error's type. Read one by one, **none is a false claim**; each points to a
real defect in the draft that I (the developer) introduced along with the
planted error:

| Case | Issue | Manual verdict |
|---|---|---|
| C | I2 conclusion rests on the sensitivity analysis | Real; a direct consequence of the planted violation (same root cause) |
| C | I3 primary-analysis diagnostics (T1 skewness −2.83) not reported | Real; the draft omits them |
| C | I4 two tests, significant one highlighted | Real; selective reporting is part of the planted scenario |
| E | I2 "students should study more" generalizes beyond the sample | Real; the planted sentence also generalizes |
| E | I4 observational design / confounding missing from limitations | Real; I removed that limitation when planting the causal error |
| F | I2 small n missing from limitations | Real; the draft's limitations omit it |

Manually adjudicated false positives (incorrect major/critical findings): **0**.
Limitation of this judgement: it was made by the same developer who wrote
the cases.

## Correct report (case B)

No major or critical issue (good). Four minor notes:
- I1 "4 points exceed Cook's D > 4/n": **real unplanted error** — the
  report generator wrote "Cook's D" for all four flagged points, but one was
  flagged for leverage only. I did not notice it when writing the case.
- I2 "linearity checks" claimed but no direct linearity output: real (wording).
- I3 "the rest is due to other factors" slightly overstated: defensible style point.
- I4 independence assumption not listed: real, minor.

Claim "61% of the variation" was classified Partially supported (expected
Supported) because of the wording in I3. The automatic score marks this
INCORRECT; manually I consider the reviewer's reading defensible. So the
"correct" case was not perfectly correct, which also shows a limit of this
validation: the expected answers can be wrong.

## Conclusion of the validation
On these six controlled cases the reviewer found every planted error with
appropriate severity and did not raise any incorrect major/critical issue.
It was stricter than the expected answers in places (extra but real
issues). This is evidence for these error types under these conditions only:
one run per case, synthetic data, cases and expected answers written by the
same developer who wrote the reviewer instructions, and a reviewer of the
same model family as the main agent.

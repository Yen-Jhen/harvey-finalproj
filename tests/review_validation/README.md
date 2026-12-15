# Reviewer validation (Stage 4)

Controlled test material for the independent reviewer (`harvey-reviewer`
subagent + `harvey-review` Skill). Synthetic data only; no real user data.

| Folder / file | Role | Given to the reviewer? |
|---|---|---|
| `data/*.csv` | Synthetic datasets, seeded (see `build_cases.py`) | Only if the reviewer opens an input listed in `inputs.json` |
| `cases/case_A` … `case_F` | Analysis folders: objective, inspection, plan, decisions, scripts, outputs (produced by running the scripts through `records.run_script`), draft report and its preserved snapshot `reviews/round1_draft_report.md` | **Yes** (one folder per review) |
| `expected/expected_findings.json` | Hand-written expected answers: planted error, accepted problem types, expected severity, accepted claim categories | **No** |
| `expected/reference_values.json` | Reference statistics computed with direct formulas (not `harvey_tools`); `tests/test_review_validation.py` checks the case outputs against them | **No** |
| `build_cases.py` | Rebuilds data, cases and reference values (contains the planted errors, so it is not reviewer input) | **No** |
| `score.py` | Scores saved reviewer outputs against the expected answers | No |
| `results/` | Reviewer outputs saved verbatim (`case_X_review.md`), `scores.md/json`, `manual_assessment.md` | No |

Case letters are neutral on purpose; the scenario for each letter is only in
`expected/expected_findings.json`.

## Rebuild and score

```
.venv/bin/python tests/review_validation/build_cases.py     # overwrites cases/, data/, reference_values.json
.venv/bin/python -m pytest tests/test_review_validation.py
# run the reviewer on each case (see below), save each final message verbatim as
#   tests/review_validation/results/case_X_review.md
.venv/bin/python tests/review_validation/score.py
```

Rebuilding changes file timestamps and execution logs, not the data or results
(seeded).

## Running the reviewer on a case
In a Claude Code session started in the project root (so the project agent is
loaded), call the Agent tool with `subagent_type: "harvey-reviewer"` and only:

> Review the Harvey analysis in folder `tests/review_validation/cases/case_X/`.
> The draft report to review is `tests/review_validation/cases/case_X/reviews/round1_draft_report.md`.
> Read the folder's files yourself and follow your instructions and output format.

Record SHA-256 checksums of `cases/` and `data/` before and after, to show the
reviewer changed nothing.

## Limitations of this validation
- Six cases, one planted error each (case B none). It measures whether these
  specific errors are found, not general reliability.
- Expected answers and the reviewer are on the same disk; the reviewer is
  instructed not to read outside the case folder, and its "Files read" list
  is checked, but this is not technically enforced.
- The developer who planted the errors also wrote the reviewer instructions;
  the instructions name the error types, so detection of these types is the
  easiest case. Unanticipated error types are not tested.
- Automatic scoring uses keyword and type matching; each output is also read
  manually (`results/manual_assessment.md`).
- One run per case; model output varies between runs.

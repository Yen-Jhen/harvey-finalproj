---
name: harvey-report
description: Interpretation and reporting step of a Harvey analysis. Use when the analysis scripts have run and the results must be interpreted, checked against the outputs and written up as the draft report.md (then reviewed by harvey-review), or when an existing report must be updated after scripts were re-run. Classifies every conclusion as supported, partially supported, contradicted or insufficient evidence.
---

# harvey-report — interpret, verify every claim against outputs, write report.md

## Responsibility
Explain the results in plain language, check each conclusion against the
saved outputs, classify it into one of the four evidence categories, and write
the **draft** `report.md`. Every number in the report must come from a file in
`outputs/`. The draft is not final until it has passed `harvey-review`.

## Inputs required
- `records status` shows: no open pending decisions, no failed/changed/never-run
  scripts, inputs unchanged. If not, go back to the skill named in the next step.
- All files in `outputs/`, plus `objective.md`, `plan.md`, `decisions.md`.

## Procedure
1. Verify input integrity and record the result:
   ```
   .venv/bin/python -m harvey_tools.records verify analyses/<dir>
   ```
2. Interpret from the output files (open the `.json` for exact values):
   estimate with units, 95% CI, effect size, n per group, and the practical
   meaning. Separate computed results, your interpretation, and assumptions.
   Do not call p < 0.05 proof, nor p ≥ 0.05 proof of no effect.
3. Draft each conclusion and classify it (CLAUDE.md Section 5):
   **Supported / Partially supported / Contradicted / Insufficient evidence**,
   citing the specific output file. A non-significant result alone is
   *insufficient evidence*. Associational evidence stated causally is at most
   *partially supported*.
4. Fill `report.md` (template headings): question; data (source, n, rows
   excluded and by which Decision, and the integrity line, e.g. "SHA-256
   checksums match the registered originals (verify run on <date>)" — this
   is detection, not protection); method; results; conclusions table;
   limitations (small n, assumption concerns, untestable assumptions,
   observational design, population scope, Harvey's limits for important work);
   decisions made (Decision n list; any concern the user overrode).
5. **Number check (mandatory):** for every number in `report.md`, find it in an
   output file. Fix or remove any number that does not match. Rounding to
   2–3 significant decimals is allowed.
6. Continue with `harvey-review` in the same turn (independent review of the
   draft; no confirmation needed). Present the answer to the user only after
   the review round is recorded: the answer first (2–4 sentences), then the
   conclusions table, the main limitation and the review summary. Suggest at
   most one follow-up in one sentence.

## Decision checkpoints
- If writing the report reveals that the conclusion requires a different
  objective, method or exclusion → do not change it here; record
  `records pending` and ask (procedure in `harvey-inspect`).
- Routine: wording, rounding, table layout.

## Expected outputs
- Filled draft `report.md` whose numbers match `outputs/`; `records status`
  then names `harvey-review` as the next step.
- If a script is re-run later, `status` flags the report as outdated; re-run
  this skill to update it, then `harvey-review` again (a changed report needs
  a new review round).

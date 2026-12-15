---
name: harvey-run
description: Execution step of a Harvey analysis. Use when a plan.md exists and the analysis scripts must be written, run or re-run (assumption checks, then the planned test or model), or when a script of an existing analysis changed. Runs every script through harvey_tools.records so executions and input integrity are recorded.
---

# harvey-run — write numbered scripts, check assumptions, execute with records

## Responsibility
Turn `plan.md` into numbered, reproducible scripts that call `harvey_tools`,
run them through `records run` (which logs exit code, script checksum, output
and input integrity before/after), check assumptions **before** relying on the
result, and save every result to `outputs/`.

## Inputs required
- Filled `objective.md`, `inspection.md`, `plan.md`; no open pending decisions
  (`records status`). Approved cleaning applied in `scripts/02_clean.py` if any.
- Data path: the raw file, or the processed file written by `02_clean.py`.

## Procedure
1. Scripts live in `analyses/<dir>/scripts/` and are numbered in run order:
   `01_inspect.py`, `02_clean.py` (only if approved changes exist),
   `03_checks.py`, `04_analysis.py`, ... Start each one from
   `.claude/skills/harvey-run/script_template.py`.
2. Script rules:
   - Use `harvey_tools` functions; do not reimplement statistics.
   - Read data with relative paths from the project root; never write to `data/raw/`.
   - Keep `nan_policy="raise"` unless an approved Decision says to exclude
     incomplete cases; then pass `nan_policy="omit"` and cite the Decision
     number in a comment.
   - Save each result as `outputs/NN_name.json` (exact values) and
     `outputs/NN_name.md` (`format_result` or a small table). Save plots as PNG.
   - Set random seeds if any randomness is used.
3. Write and run the **checks** script first:
   ```
   .venv/bin/python -m harvey_tools.records run analyses/<dir> analyses/<dir>/scripts/03_checks.py
   ```
   Fill the Result column of the assumptions table in `plan.md` from the
   output files. Interpret diagnostics with plots, n and design (small n makes
   normality tests weak; large n makes them over-sensitive).
4. **Checkpoint:** if a diagnostic meets a trigger pre-specified in `plan.md`,
   or otherwise suggests changing the method, transforming, or excluding
   observations → stop, record `records pending` (category `methodology` or
   `exclusion`), present the options with their consequences — you may run a
   clearly labelled sensitivity comparison so the user sees how much the
   choice matters — and wait for the user's decision. Do not pick the option
   with the preferred p-value.
5. Write and run the analysis script(s) the same way.
6. After every run, check the command's exit status and the warning line:
   a non-zero exit means the step failed — read stderr, fix the script, re-run.
   If the recorder reports that a registered input changed, **stop** and tell
   the user; do not continue the analysis.
7. Sanity-check results before reporting (CLAUDE.md Section 5): group n's add
   up, signs match the descriptives, the effect size is plausible; re-check
   filtering and coding if anything is surprising.
8. Confirm with `.venv/bin/python -m harvey_tools.records status analyses/<dir>`
   that no script is failed, changed or never run. Continue with `harvey-report`.

## Decision checkpoints
- Method switch, transformation, outlier/observation exclusion after a
  diagnostic → approval required (step 4).
- Routine (no approval): writing/organizing scripts, running checks, choosing
  plots, rounding, re-running a script after fixing a bug that does not change
  the method.

## Expected outputs
- `scripts/NN_*.py`, `outputs/NN_*.json|md|png`, one line per run in
  `executions.jsonl`, updated assumptions results in `plan.md`.

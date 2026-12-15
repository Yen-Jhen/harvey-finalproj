---
name: harvey-plan
description: Planning step of a Harvey analysis. Use after inspection, when a method must be chosen for the recorded objective (t-test, Welch, ANOVA, correlation, simple regression, descriptives), or when the user asks which statistical method fits their question and data. Writes plan.md with assumptions, limitations and alternatives; consequential method choices go to the user.
---

# harvey-plan — choose a method from the toolbox and record why

## Responsibility
Propose a method that fits the objective and the inspected data, using only
methods available in `harvey_tools` (CLAUDE.md Section 11). Record the plan,
its assumptions, what it cannot tell the user, and alternatives. Do not run
the inferential analysis here.

## Inputs required
- Filled `objective.md` and `inspection.md`; no open pending decisions that
  affect the data used (check `records status`).

## Procedure
1. Map the question type to a toolbox function:
   | Question | Default | Toolbox |
   |---|---|---|
   | Describe | descriptives with CI of the mean | `stats.describe`, `describe_by_group` |
   | 2 independent groups, numeric outcome | Welch t-test (default, not a diagnostic-based switch) | `stats.ttest_ind` + `checks.check_group_comparison` |
   | 3+ groups | one-way ANOVA (classic or Welch) | `stats.anova_oneway` + `checks.check_group_comparison(method="anova")` |
   | 2 numeric variables, association | Pearson (Spearman alternative) | `stats.correlation` + `checks.check_correlation` |
   | Predict y from one x | simple linear regression | `stats.linear_regression` + `checks.check_regression` |
   Not available: post-hoc tests, multiple regression, chi-square, paired and
   non-parametric group tests. If the objective needs one, say so; use
   SciPy/statsmodels only after the user agrees, and label that code as not
   part of the tested toolbox. Never add a new method to `harvey_tools`.
   Methods outside CLAUDE.md Section 3 scope → recommend an instructor or
   statistician.
2. Fill `plan.md`: chosen method; why it fits; assumptions table (how each is
   checked, "testable from data?"; leave Result empty until `harvey-run`);
   what it cannot tell (e.g. causation, other populations); alternatives and
   when they would be preferred; the effect size and CI to be reported; the
   number of tests to be run (and whether a multiple-testing correction is
   needed).
3. Pre-specify what would trigger a method question after the checks (e.g.
   "a single influential point changes the slope", "group SD ratio > 2 with
   unequal n"), so the later decision is not made after seeing the p-value.
4. Tell the user the plan in a few lines and continue with `harvey-run`
   unless a checkpoint below applies.

## Decision checkpoints
Need explicit approval (record with `records pending`, ask, wait, then
`records decide --user-quote ...`; see `harvey-inspect` for the procedure):
- Choosing between methods that may lead to different conclusions when the
  choice is not settled by the data structure (parametric vs rank-based,
  Pearson vs Spearman when outliers/skew are known, transforming the outcome).
- Choosing covariates or subgroups.
- Any change to the objective that the method would imply.

Routine (no approval): using the default in the table when nothing in the
inspection argues against it, choosing summary statistics, plots, CI level 95%.

## Expected outputs
- Filled `plan.md`; pending decisions in `decisions.md` if a checkpoint applies.

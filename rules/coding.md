# Coding discipline

Apply these rules when writing or changing code. Keep the effort proportional
to the risk. A quick calculation needs only a brief check.

## Before editing

- Identify the intended behavior, the inputs, the outputs and a check that
  would detect a plausible mistake. For a statistical calculation, specify
  the unit of observation, group order, denominator and missing-data policy
  where relevant. Resolve consequential ambiguity under CLAUDE.md §6.
- Choose the verification method in rules/validation.md before editing.
  For refactoring, capture the original outputs first.

## During implementation

- Use the tested toolbox where applicable (§11). Prefer a short, readable
  calculation over a new abstraction. Keep units and group labels explicit.
- Limit edits to the requested behavior and its tests. Preserve unrelated
  formatting, interfaces, raw data and prior evidence.
- Do not silently change exclusions, weights, estimators, random seeds,
  uncertainty propagation or multiple-testing corrections. If a refactor
  exposes a bug, report it separately and isolate any authorized fix.
- Never select an implementation because it produces a preferred sign,
  significance level or agreement with a target.

## Before reporting

Run the selected checks. Record the commands, observed differences and
remaining limitations with the analysis or in the coding response.
Keep user-facing explanations concise (§9).

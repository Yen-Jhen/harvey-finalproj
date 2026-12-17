# Verification by task

Select checks before inspecting the new results. Combine rows when a task
covers more than one kind of work.

| Task | Evidence required |
| --- | --- |
| Analysis | Reconcile input, excluded and analyzed counts. Trace reported values to saved outputs and check that the conclusion follows from the design. Retain the §13 review workflow. |
| Implementation or bug fix | Use a hand-computed example, known identity or independent reference. Include a relevant edge case. For a bug, reproduce the failure before verifying the fix when feasible. |
| Refactoring | Compare old and new runs on identical inputs with the same settings and seeds. Match labels, counts and missing-value locations exactly. Compare unrounded numerical outputs using justified tolerances set in advance. |

For example, with A = [1, 3] and B = [4, 6], the mean difference B − A
must be +3. Swapping labels must give −3. An empty group must not yield
a valid difference. Repeating the same function twice cannot check its sign.

## Handling discrepancies

- Run relevant existing tests and rerun affected scripts and downstream
  outputs in order (§8). Keep the original baseline available for comparison.
- Report expected and observed values, including the largest relevant
  discrepancy and affected group when comparing arrays or tables.
- Investigate failures before changing code further. Never weaken a test,
  relax a tolerance or replace a baseline just to pass. Document any genuine
  correction to a reference separately and apply §6 to analytical changes.
- Distinguish failed checks from checks that could not run. Identify what
  remains unverified. Passing tests alone cannot establish scientific validity.

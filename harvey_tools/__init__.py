"""Harvey analytical toolbox.

Modules
-------
profile  : load CSV/Excel files and inspect them for data problems.
stats    : descriptive statistics, t-tests, ANOVA, correlation, regression.
checks   : assumption diagnostics (normality, variances, sample size, influence).
records  : analysis folders, decisions, execution logs, checksums, environment.

Design rules shared by all modules
----------------------------------
* Nothing here modifies or drops observations silently. Missing values in
  inferential functions raise an error unless the caller explicitly passes
  ``nan_policy="omit"``, and the number omitted is always reported.
* Diagnostics describe; they never choose or reject a method.
* Statistical distributions come from SciPy / statsmodels, never hand-written.
"""

__version__ = "0.1.0"
__all__ = ["profile", "stats", "checks", "records"]

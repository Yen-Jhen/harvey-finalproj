"""Statistical analysis functions built on SciPy and statsmodels.

Every function returns a plain ``dict`` of results (JSON-friendly) that
includes sample sizes, an estimate, a confidence interval and an effect size
where one applies.

Missing values
--------------
Inferential functions use ``nan_policy="raise"`` by default: if the data has
missing values they stop and say so, because dropping observations is a
decision for the analyst. Pass ``nan_policy="omit"`` to drop them; the number
dropped is then reported in the result. ``describe`` always reports missing
values and summarizes the rest, since describing missingness is its job.

Example
-------
>>> from harvey_tools import stats
>>> res = stats.ttest_ind([1, 2, 3, 4, 5], [3, 4, 5, 6, 7], equal_var=True)
>>> print(stats.format_result(res))
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as sps
from statsmodels.stats.oneway import anova_oneway as _sm_anova_oneway

NAN_POLICIES = ("raise", "omit")


# --------------------------------------------------------------------------- #
# Input handling
# --------------------------------------------------------------------------- #
def _f(v: Any) -> Any:
    """numpy scalar -> Python float/int (keeps None)."""
    if v is None:
        return None
    if isinstance(v, (np.integer, int)) and not isinstance(v, bool):
        return int(v)
    return float(v)


def _as_numeric(x: Any, name: str) -> np.ndarray:
    try:
        arr = pd.to_numeric(pd.Series(x, dtype="object"), errors="raise").to_numpy(dtype=float)
    except (ValueError, TypeError) as err:
        raise TypeError(f"'{name}' must contain only numbers (or missing values).") from err
    if arr.ndim != 1:
        raise ValueError(f"'{name}' must be one-dimensional.")
    return arr


def _check_policy(nan_policy: str) -> None:
    if nan_policy not in NAN_POLICIES:
        raise ValueError(f"nan_policy must be one of {NAN_POLICIES}, got {nan_policy!r}")


def _clean_one(x: Any, name: str, nan_policy: str) -> tuple[np.ndarray, int]:
    _check_policy(nan_policy)
    arr = _as_numeric(x, name)
    missing = np.isnan(arr)
    if missing.any() and nan_policy == "raise":
        raise ValueError(
            f"'{name}' has {int(missing.sum())} missing value(s). Decide how to handle them, "
            f"then pass nan_policy='omit' to drop them explicitly."
        )
    return arr[~missing], int(missing.sum())


def _clean_pair(x: Any, y: Any, names: tuple[str, str], nan_policy: str) -> tuple[np.ndarray, np.ndarray, int]:
    _check_policy(nan_policy)
    a, b = _as_numeric(x, names[0]), _as_numeric(y, names[1])
    if a.size != b.size:
        raise ValueError(f"'{names[0]}' and '{names[1]}' must have the same length "
                         f"({a.size} vs {b.size}).")
    missing = np.isnan(a) | np.isnan(b)
    if missing.any() and nan_policy == "raise":
        raise ValueError(
            f"{int(missing.sum())} pair(s) have a missing value. Decide how to handle them, "
            f"then pass nan_policy='omit' to drop incomplete pairs explicitly."
        )
    return a[~missing], b[~missing], int(missing.sum())


def _check_confidence(confidence: float) -> None:
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1 (e.g. 0.95).")


def groups_from_frame(df: pd.DataFrame, value: str, group: str,
                      order: Sequence[Any] | None = None) -> dict[str, pd.Series]:
    """Split ``df[value]`` by ``df[group]`` into {label: Series}.

    Rows with a missing group label raise an error rather than being dropped.
    """
    for col in (value, group):
        if col not in df.columns:
            raise KeyError(f"Column '{col}' not found. Available: {list(df.columns)}")
    n_missing_label = int(df[group].isna().sum())
    if n_missing_label:
        raise ValueError(f"{n_missing_label} row(s) have no '{group}' label. "
                         f"Decide how to handle them before splitting into groups.")
    labels = list(order) if order is not None else sorted(df[group].unique(), key=str)
    unknown = set(labels) - set(df[group].unique())
    if unknown:
        raise KeyError(f"Group label(s) not found in '{group}': {sorted(map(str, unknown))}")
    return {str(lab): df.loc[df[group] == lab, value] for lab in labels}


# --------------------------------------------------------------------------- #
# Descriptive statistics
# --------------------------------------------------------------------------- #
def describe(x: Any, confidence: float = 0.95, name: str = "x") -> dict[str, Any]:
    """Descriptive statistics with a t-based confidence interval for the mean."""
    _check_confidence(confidence)
    arr, n_missing = _clean_one(x, name, "omit")
    n = arr.size
    if n == 0:
        raise ValueError(f"'{name}' has no non-missing values.")
    res: dict[str, Any] = {
        "statistic": "descriptive statistics", "variable": name,
        "n": n, "n_missing": n_missing,
        "mean": _f(arr.mean()), "median": _f(np.median(arr)),
        "q1": _f(np.quantile(arr, 0.25)), "q3": _f(np.quantile(arr, 0.75)),
        "min": _f(arr.min()), "max": _f(arr.max()),
        "sd": None, "se": None, "ci_mean": None, "confidence": confidence, "skewness": None,
    }
    res["iqr"] = res["q3"] - res["q1"]
    if n >= 2:
        sd = arr.std(ddof=1)
        se = sd / np.sqrt(n)
        res["sd"], res["se"] = _f(sd), _f(se)
        if se > 0:
            lo, hi = sps.t.interval(confidence, df=n - 1, loc=arr.mean(), scale=se)
            res["ci_mean"] = (_f(lo), _f(hi))
        else:
            res["ci_mean"] = (res["mean"], res["mean"])
    if n >= 3 and arr.std() > 0:
        res["skewness"] = _f(sps.skew(arr, bias=False))
    return res


def describe_by_group(groups: Mapping[str, Any], confidence: float = 0.95) -> dict[str, dict[str, Any]]:
    """``describe`` applied to each group of {label: values}."""
    return {str(k): describe(v, confidence, name=str(k)) for k, v in groups.items()}


# --------------------------------------------------------------------------- #
# Two-group comparison
# --------------------------------------------------------------------------- #
def ttest_ind(x: Any, y: Any, equal_var: bool = False,
              labels: tuple[str, str] = ("group 1", "group 2"),
              confidence: float = 0.95, nan_policy: str = "raise") -> dict[str, Any]:
    """Independent-samples t-test (two-sided).

    ``equal_var=False`` (default) gives Welch's test, which does not assume
    equal variances; ``equal_var=True`` gives Student's pooled-variance test.
    The mean difference is ``mean(x) - mean(y)``.

    Effect sizes: Cohen's d uses the pooled SD; Hedges' g applies the
    small-sample correction J = 1 - 3 / (4(n1 + n2) - 9).
    """
    _check_confidence(confidence)
    a, n_miss_a = _clean_one(x, labels[0], nan_policy)
    b, n_miss_b = _clean_one(y, labels[1], nan_policy)
    if a.size < 2 or b.size < 2:
        raise ValueError(f"Each group needs at least 2 observations (got {a.size} and {b.size}).")
    va, vb = a.var(ddof=1), b.var(ddof=1)
    if va == 0 and vb == 0:
        raise ValueError("Both groups have zero variance; a t-test is not meaningful.")

    r = sps.ttest_ind(a, b, equal_var=equal_var)
    ci = r.confidence_interval(confidence_level=confidence)
    n1, n2 = a.size, b.size
    pooled_sd = np.sqrt(((n1 - 1) * va + (n2 - 1) * vb) / (n1 + n2 - 2))
    d = (a.mean() - b.mean()) / pooled_sd
    g = d * (1 - 3 / (4 * (n1 + n2) - 9))
    return {
        "test": "Student's t-test (equal variances assumed)" if equal_var else "Welch's t-test",
        "labels": list(labels),
        "n": {labels[0]: n1, labels[1]: n2},
        "n_missing_omitted": {labels[0]: n_miss_a, labels[1]: n_miss_b},
        "mean": {labels[0]: _f(a.mean()), labels[1]: _f(b.mean())},
        "sd": {labels[0]: _f(np.sqrt(va)), labels[1]: _f(np.sqrt(vb))},
        "mean_difference": _f(a.mean() - b.mean()),
        "ci_mean_difference": (_f(ci.low), _f(ci.high)),
        "confidence": confidence,
        "t": _f(r.statistic), "df": _f(r.df), "p_value": _f(r.pvalue),
        "cohens_d": _f(d), "hedges_g": _f(g),
        "alternative": "two-sided",
    }


# --------------------------------------------------------------------------- #
# Several groups
# --------------------------------------------------------------------------- #
def anova_oneway(groups: Mapping[str, Any], welch: bool = False,
                 nan_policy: str = "raise") -> dict[str, Any]:
    """One-way ANOVA across {label: values}.

    ``welch=False``: classic F-test (equal variances assumed, scipy.f_oneway).
    ``welch=True``: Welch's ANOVA (statsmodels, unequal variances allowed).

    Effect sizes: eta squared = SS_between / SS_total (describes the sample;
    biased upward), omega squared = (SS_between - df_between * MS_within) /
    (SS_total + MS_within) (less biased). Both are computed from sums of
    squares and reported for both variants.

    A significant result says the means are not all equal; it does not say
    which groups differ. Post-hoc comparisons are not implemented yet.
    """
    if len(groups) < 2:
        raise ValueError("ANOVA needs at least 2 groups.")
    cleaned, omitted = {}, {}
    for label, vals in groups.items():
        cleaned[str(label)], omitted[str(label)] = _clean_one(vals, str(label), nan_policy)
    sizes = {k: v.size for k, v in cleaned.items()}
    if min(sizes.values()) < 2:
        raise ValueError(f"Each group needs at least 2 observations; got {sizes}.")

    arrays = list(cleaned.values())
    allv = np.concatenate(arrays)
    k, n = len(arrays), allv.size
    ss_between = sum(a.size * (a.mean() - allv.mean()) ** 2 for a in arrays)
    ss_within = sum(((a - a.mean()) ** 2).sum() for a in arrays)
    ss_total = ss_between + ss_within
    if ss_within == 0:
        raise ValueError("All groups have zero within-group variance; ANOVA is not meaningful.")
    df_b, df_w = k - 1, n - k
    ms_w = ss_within / df_w

    if welch:
        r = _sm_anova_oneway(arrays, use_var="unequal", welch_correction=True)
        F, p, df_num, df_den = r.statistic, r.pvalue, r.df_num, r.df_denom
        name = "Welch's one-way ANOVA"
    else:
        r = sps.f_oneway(*arrays)
        F, p, df_num, df_den = r.statistic, r.pvalue, df_b, df_w
        name = "One-way ANOVA (equal variances assumed)"

    return {
        "test": name,
        "n": sizes, "n_missing_omitted": omitted,
        "mean": {k_: _f(v.mean()) for k_, v in cleaned.items()},
        "sd": {k_: _f(v.std(ddof=1)) for k_, v in cleaned.items()},
        "F": _f(F), "df_between": _f(df_num), "df_within": _f(df_den), "p_value": _f(p),
        "ss_between": _f(ss_between), "ss_within": _f(ss_within),
        "eta_squared": _f(ss_between / ss_total),
        "omega_squared": _f((ss_between - df_b * ms_w) / (ss_total + ms_w)),
    }


# --------------------------------------------------------------------------- #
# Correlation
# --------------------------------------------------------------------------- #
def correlation(x: Any, y: Any, method: str = "pearson", confidence: float = 0.95,
                names: tuple[str, str] = ("x", "y"), nan_policy: str = "raise") -> dict[str, Any]:
    """Pearson or Spearman correlation with a confidence interval.

    Pearson CI: Fisher z-transformation (scipy). Spearman CI: Fisher z with
    the Bonett & Wright (2000) standard error sqrt((1 + rho^2/2) / (n - 3));
    this is an approximation.
    """
    _check_confidence(confidence)
    method = method.lower()
    if method not in {"pearson", "spearman"}:
        raise ValueError("method must be 'pearson' or 'spearman'.")
    a, b, n_omit = _clean_pair(x, y, names, nan_policy)
    n = a.size
    if n < 3:
        raise ValueError(f"Correlation needs at least 3 complete pairs (got {n}).")
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        raise ValueError("One variable is constant; correlation is undefined.")

    ci: tuple[float, float] | None = None
    if method == "pearson":
        r = sps.pearsonr(a, b)
        coef, p = r.statistic, r.pvalue
        if n > 3:
            c = r.confidence_interval(confidence_level=confidence)
            ci = (_f(c.low), _f(c.high))
    else:
        r = sps.spearmanr(a, b)
        coef, p = r.statistic, r.pvalue
        if n > 3 and abs(coef) < 1:
            z = np.arctanh(coef)
            se = np.sqrt((1 + coef ** 2 / 2) / (n - 3))
            zc = sps.norm.ppf(0.5 + confidence / 2)
            ci = (_f(np.tanh(z - zc * se)), _f(np.tanh(z + zc * se)))
    return {
        "test": f"{method.capitalize()} correlation",
        "variables": list(names), "n": n, "n_missing_omitted": n_omit,
        "r": _f(coef), "ci_r": ci, "confidence": confidence, "p_value": _f(p),
        "r_squared": _f(coef ** 2) if method == "pearson" else None,
        "ci_method": None if ci is None else
        ("Fisher z" if method == "pearson" else "Fisher z, Bonett-Wright SE (approximate)"),
    }


# --------------------------------------------------------------------------- #
# Simple linear regression
# --------------------------------------------------------------------------- #
def linear_regression(x: Any, y: Any, names: tuple[str, str] = ("x", "y"),
                      confidence: float = 0.95, nan_policy: str = "raise") -> dict[str, Any]:
    """Ordinary least squares: y = intercept + slope * x."""
    _check_confidence(confidence)
    a, b, n_omit = _clean_pair(x, y, names, nan_policy)
    n = a.size
    if n < 3:
        raise ValueError(f"Regression needs at least 3 complete pairs (got {n}).")
    if np.ptp(a) == 0:
        raise ValueError(f"'{names[0]}' is constant; the slope cannot be estimated.")

    model = sm.OLS(b, sm.add_constant(a)).fit()
    ci = model.conf_int(alpha=1 - confidence)
    return {
        "test": "Simple linear regression (OLS)",
        "predictor": names[0], "outcome": names[1],
        "n": n, "n_missing_omitted": n_omit,
        "intercept": _f(model.params[0]), "slope": _f(model.params[1]),
        "se_intercept": _f(model.bse[0]), "se_slope": _f(model.bse[1]),
        "ci_intercept": (_f(ci[0, 0]), _f(ci[0, 1])),
        "ci_slope": (_f(ci[1, 0]), _f(ci[1, 1])),
        "confidence": confidence,
        "t_slope": _f(model.tvalues[1]), "p_value_slope": _f(model.pvalues[1]),
        "df_residual": _f(model.df_resid),
        "r_squared": _f(model.rsquared), "adj_r_squared": _f(model.rsquared_adj),
        "residual_se": _f(np.sqrt(model.scale)),
    }


# --------------------------------------------------------------------------- #
# Formatting
# --------------------------------------------------------------------------- #
def _fmt(v: Any) -> str:
    if isinstance(v, float):
        return f"{v:.4g}" if abs(v) >= 1e-4 or v == 0 else f"{v:.3e}"
    if isinstance(v, (tuple, list)) and all(isinstance(i, (int, float)) or i is None for i in v):
        return "[" + ", ".join("-" if i is None else _fmt(float(i)) for i in v) + "]"
    if isinstance(v, dict):
        return ", ".join(f"{k}: {_fmt(i)}" for k, i in v.items())
    return str(v)


def format_result(result: Mapping[str, Any]) -> str:
    """Render any result dict from this module as aligned text."""
    title = result.get("test") or result.get("statistic") or "Result"
    lines = [title, "-" * len(title)]
    width = max(len(k) for k in result)
    for k, v in result.items():
        if k in {"test", "statistic"}:
            continue
        lines.append(f"{k:<{width}}  {_fmt(v)}")
    return "\n".join(lines)

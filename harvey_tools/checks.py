"""Assumption diagnostics for the methods in ``harvey_tools.stats``.

Principles
----------
* Diagnostics **inform** judgment; they never choose or reject a method.
  No function here returns a "use this test" decision.
* A diagnostic p-value is not a verdict. With small samples, tests such as
  Shapiro-Wilk or Levene have little power (problems go undetected); with
  large samples they flag differences too small to matter. Read them together
  with plots, effect sizes, sample size and study design.
* Some assumptions cannot be checked from the data at all (e.g. independence
  of observations, representative sampling). Every combined check lists them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as sps
from statsmodels.stats.diagnostic import het_breuschpagan

from .stats import _clean_one, _clean_pair, _f

REMINDER = ("These diagnostics inform, but do not make, the method decision. "
            "Weigh them together with plots, sample size, effect size and study design; "
            "a consequential method change needs the user's approval.")

SMALL_N_WARNING = 10          # heuristic per-group threshold for "small"
SHAPIRO_MAX_N = 5000          # scipy's documented upper limit for an accurate p-value

UNTESTABLE: dict[str, list[str]] = {
    "common": [
        "Independence of observations (e.g. no repeated measures of the same person, "
        "no clustering by class or school) - depends on how data were collected.",
        "The sample represents the population the conclusion is about - depends on sampling.",
        "Variables measure what they are intended to measure (validity, reliability).",
    ],
    "t_test": ["Groups are defined independently of the outcome (no selection on the outcome)."],
    "anova": ["Groups are defined independently of the outcome (no selection on the outcome)."],
    "correlation": [
        "Absence of confounding: a correlation alone cannot show that one variable "
        "influences the other.",
    ],
    "regression": [
        "The model is correctly specified (no important omitted variables); "
        "a slope from observational data is an association, not a causal effect.",
        "The predictor is measured without substantial error.",
    ],
}


def untestable_assumptions(method: str) -> list[str]:
    """Assumptions of ``method`` that the dataset alone cannot establish."""
    if method not in UNTESTABLE or method == "common":
        raise ValueError(f"method must be one of {[m for m in UNTESTABLE if m != 'common']}")
    return UNTESTABLE["common"] + UNTESTABLE[method]


# --------------------------------------------------------------------------- #
# Individual diagnostics
# --------------------------------------------------------------------------- #
def normality(x: Any, name: str = "x", nan_policy: str = "raise") -> dict[str, Any]:
    """Shapiro-Wilk test plus skewness and excess kurtosis.

    Returns descriptive information and notes; it does not conclude that the
    data "are normal" or "are not normal".
    """
    arr, n_omit = _clean_one(x, name, nan_policy)
    n = arr.size
    res: dict[str, Any] = {"check": "normality", "variable": name, "n": n,
                           "n_missing_omitted": n_omit, "shapiro_w": None,
                           "shapiro_p": None, "skewness": None, "excess_kurtosis": None,
                           "notes": []}
    if n < 3:
        res["notes"].append("Fewer than 3 values: normality cannot be assessed.")
        return res
    if np.ptp(arr) == 0:
        res["notes"].append("All values are identical: normality cannot be assessed.")
        return res
    res["skewness"] = _f(sps.skew(arr, bias=False))
    if n >= 4:
        res["excess_kurtosis"] = _f(sps.kurtosis(arr, fisher=True, bias=False))
    w = sps.shapiro(arr)
    res["shapiro_w"], res["shapiro_p"] = _f(w.statistic), _f(w.pvalue)

    if n < 20:
        res["notes"].append(f"n = {n} is small: the Shapiro-Wilk test has low power, so a "
                            "large p-value is weak evidence of normality. Inspect a Q-Q plot.")
    if n > 300:
        res["notes"].append(f"n = {n} is large: the test can flag trivial departures. "
                            "Means of large samples are often robust to non-normality; "
                            "judge the size of the departure from skewness and a Q-Q plot.")
    if n > SHAPIRO_MAX_N:
        res["notes"].append(f"n > {SHAPIRO_MAX_N}: the Shapiro-Wilk p-value may be inaccurate.")
    if res["skewness"] is not None and abs(res["skewness"]) >= 1:
        res["notes"].append(f"Skewness = {res['skewness']:.2f} indicates a clearly asymmetric "
                            "distribution.")
    return res


def qq_plot(x: Any, path: str | Path, title: str = "Normal Q-Q plot",
            nan_policy: str = "raise") -> Path:
    """Save a normal Q-Q plot (PNG) and return its path."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    arr, _ = _clean_one(x, "x", nan_policy)
    if arr.size < 3:
        raise ValueError("A Q-Q plot needs at least 3 values.")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(5, 5))
    sps.probplot(arr, dist="norm", plot=ax)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def variance_homogeneity(groups: Mapping[str, Any], nan_policy: str = "raise") -> dict[str, Any]:
    """Levene's test (median-centred, i.e. Brown-Forsythe) and the SD ratio."""
    if len(groups) < 2:
        raise ValueError("Need at least 2 groups.")
    arrays = {str(k): _clean_one(v, str(k), nan_policy)[0] for k, v in groups.items()}
    sizes = {k: a.size for k, a in arrays.items()}
    if min(sizes.values()) < 2:
        raise ValueError(f"Each group needs at least 2 observations; got {sizes}.")
    sds = {k: _f(a.std(ddof=1)) for k, a in arrays.items()}
    lev = sps.levene(*arrays.values(), center="median")
    min_sd = min(sds.values())
    ratio = (max(sds.values()) / min_sd) if min_sd > 0 else None
    notes = []
    if ratio is not None and ratio >= 2:
        notes.append(f"Largest/smallest SD ratio = {ratio:.2f}: group spreads differ noticeably.")
    if ratio is not None and ratio >= 1.5 and max(sizes.values()) / min(sizes.values()) >= 1.5:
        notes.append("Unequal spreads combined with unequal group sizes is the situation in which "
                     "equal-variance tests are least reliable.")
    notes.append("Welch's t-test and Welch's ANOVA do not assume equal variances.")
    return {"check": "variance homogeneity", "n": sizes, "sd": sds,
            "sd_ratio_max_min": _f(ratio) if ratio is not None else None,
            "levene_statistic": _f(lev.statistic) if np.isfinite(lev.statistic) else None,
            "levene_p": _f(lev.pvalue) if np.isfinite(lev.pvalue) else None,
            "levene_center": "median (Brown-Forsythe)", "notes": notes}


def sample_size(groups: Mapping[str, Any], min_n: int = SMALL_N_WARNING) -> dict[str, Any]:
    """Group sizes, imbalance and small-sample warnings (missing values not counted)."""
    sizes = {str(k): int(_clean_one(v, str(k), "omit")[0].size) for k, v in groups.items()}
    total = sum(sizes.values())
    small = {k: v for k, v in sizes.items() if v < min_n}
    ratio = max(sizes.values()) / min(sizes.values()) if min(sizes.values()) > 0 else None
    notes = []
    if small:
        notes.append(f"Groups below the heuristic size of {min_n}: {small}. Estimates will be "
                     "imprecise and assumption checks have little power.")
    if ratio is not None and ratio >= 1.5:
        notes.append(f"Group size ratio = {ratio:.2f} (unequal groups).")
    return {"check": "sample size", "n": sizes, "total": total,
            "smallest_group": min(sizes.values()), "imbalance_ratio": _f(ratio) if ratio else None,
            "small_groups": small, "notes": notes,
            "threshold_note": f"min_n = {min_n} is a rule of thumb, not a statistical requirement."}


def influence(x: Any, y: Any, names: tuple[str, str] = ("x", "y"),
              nan_policy: str = "raise") -> dict[str, Any]:
    """Leverage, Cook's distance and studentized residuals for y ~ x (OLS).

    Flags use common rules of thumb: Cook's D > 4/n, leverage > 2p/n (p = 2
    parameters), |externally studentized residual| > 3. Row labels are those
    of ``x`` if it is a pandas Series, otherwise 0-based positions among the
    complete pairs.
    """
    index = None
    if isinstance(x, pd.Series):
        mask = x.notna() & pd.Series(y, index=x.index).notna()
        index = list(x.index[mask])
    a, b, n_omit = _clean_pair(x, y, names, nan_policy)
    n = a.size
    if n < 4:
        raise ValueError(f"Influence diagnostics need at least 4 complete pairs (got {n}).")
    if np.ptp(a) == 0:
        raise ValueError(f"'{names[0]}' is constant.")
    if index is None:
        index = list(range(n))

    model = sm.OLS(b, sm.add_constant(a)).fit()
    inf = model.get_influence()
    cooks = inf.cooks_distance[0]
    lev = inf.hat_matrix_diag
    stud = inf.resid_studentized_external
    cook_cut, lev_cut, stud_cut = 4 / n, 2 * 2 / n, 3.0

    flagged = []
    for i in range(n):
        reasons = []
        if cooks[i] > cook_cut:
            reasons.append("Cook's D")
        if lev[i] > lev_cut:
            reasons.append("leverage")
        if np.isfinite(stud[i]) and abs(stud[i]) > stud_cut:
            reasons.append("studentized residual")
        if reasons:
            flagged.append({"row": index[i], "x": _f(a[i]), "y": _f(b[i]),
                            "cooks_d": _f(cooks[i]), "leverage": _f(lev[i]),
                            "studentized_residual": _f(stud[i]), "reasons": reasons})
    return {"check": "influential observations", "n": n, "n_missing_omitted": n_omit,
            "thresholds": {"cooks_d": cook_cut, "leverage": lev_cut,
                           "abs_studentized_residual": stud_cut},
            "max_cooks_d_row": index[int(np.argmax(cooks))],
            "flagged": flagged,
            "notes": ["Flagged points deserve a closer look (data error? different population?). "
                      "Re-running the analysis with and without them is a sensitivity check; "
                      "removing them requires the user's approval."] if flagged else []}


# --------------------------------------------------------------------------- #
# Combined checks per method
# --------------------------------------------------------------------------- #
def check_group_comparison(groups: Mapping[str, Any], method: str = "t_test",
                           nan_policy: str = "raise") -> dict[str, Any]:
    """Diagnostics relevant to a t-test (2 groups) or one-way ANOVA (2+ groups)."""
    if method not in {"t_test", "anova"}:
        raise ValueError("method must be 't_test' or 'anova'.")
    if method == "t_test" and len(groups) != 2:
        raise ValueError("A t-test compares exactly 2 groups.")
    return {
        "method": method,
        "sample_size": sample_size(groups),
        "normality": {str(k): normality(v, str(k), nan_policy) for k, v in groups.items()},
        "variance_homogeneity": variance_homogeneity(groups, nan_policy),
        "untestable_assumptions": untestable_assumptions(method),
        "reminder": REMINDER,
    }


def check_correlation(x: Any, y: Any, method: str = "pearson",
                      names: tuple[str, str] = ("x", "y"), nan_policy: str = "raise") -> dict[str, Any]:
    """Diagnostics relevant to a correlation."""
    out: dict[str, Any] = {"method": method, "influence": influence(x, y, names, nan_policy)}
    if method == "pearson":
        a, b, _ = _clean_pair(x, y, names, nan_policy)
        out["normality"] = {names[0]: normality(a, names[0]), names[1]: normality(b, names[1])}
        out["notes"] = ["Pearson's r measures linear association only; check a scatter plot "
                        "for curvature, clusters or outliers."]
    else:
        out["notes"] = ["Spearman's rho measures monotonic association and is less sensitive "
                        "to outliers; it does not require normality."]
    out["untestable_assumptions"] = untestable_assumptions("correlation")
    out["reminder"] = REMINDER
    return out


def check_regression(x: Any, y: Any, names: tuple[str, str] = ("x", "y"),
                     nan_policy: str = "raise") -> dict[str, Any]:
    """Residual diagnostics for simple linear regression y ~ x."""
    a, b, _ = _clean_pair(x, y, names, nan_policy)
    if a.size < 4:
        raise ValueError("Regression diagnostics need at least 4 complete pairs.")
    exog = sm.add_constant(a)
    model = sm.OLS(b, exog).fit()
    bp_lm, bp_p, _, _ = het_breuschpagan(model.resid, exog)
    return {
        "method": "regression",
        "residual_normality": normality(model.resid, "residuals"),
        "breusch_pagan": {"lm_statistic": _f(bp_lm), "p_value": _f(bp_p),
                          "note": "Tests whether residual spread changes with x "
                                  "(heteroscedasticity)."},
        "influence": influence(x, y, names, nan_policy),
        "not_checked_numerically": ["Linearity: inspect a scatter plot of y against x and a "
                                    "plot of residuals against fitted values."],
        "untestable_assumptions": untestable_assumptions("regression"),
        "reminder": REMINDER,
    }

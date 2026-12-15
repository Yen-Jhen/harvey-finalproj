"""Numerical reference tests for harvey_tools.stats.

Reference values come from hand calculation, closed-form distribution
formulas (used only here, as independent checks), or published t-tables.
They are never produced by calling the function under test.
"""

import math

import numpy as np
import pandas as pd
import pytest

from harvey_tools import stats
from tests.conftest import load

T_975_DF3 = 3.182446   # t-table, two-sided 95%, df = 3
T_975_DF4 = 2.776445   # df = 4
T_975_DF8 = 2.306004   # df = 8
Z_975 = 1.959964


def t_p_two_sided_df3(t):
    """Closed form of the Student t CDF for 3 degrees of freedom."""
    u = abs(t) / math.sqrt(3)
    return 1 - (2 / math.pi) * (math.atan(u) + u / (1 + u * u))


# --- descriptive ------------------------------------------------------------ #
def test_describe_reference_values():
    r = stats.describe([2, 4, 4, 4, 5, 5, 7, 9])
    assert r["n"] == 8 and r["mean"] == pytest.approx(5.0)
    assert r["sd"] == pytest.approx(math.sqrt(32 / 7))       # sum of squares = 32
    assert r["median"] == pytest.approx(4.5)


def test_describe_mean_ci_against_t_table():
    r = stats.describe([1, 2, 3, 4, 5])
    half = T_975_DF4 * math.sqrt(2.5 / 5)
    assert r["ci_mean"] == pytest.approx((3 - half, 3 + half), rel=1e-6)


def test_describe_reports_missing_and_fails_on_empty():
    r = stats.describe([1.0, np.nan, 3.0])
    assert (r["n"], r["n_missing"], r["mean"]) == (2, 1, 2.0)
    with pytest.raises(ValueError):
        stats.describe([np.nan, np.nan])


# --- t-tests ---------------------------------------------------------------- #
def test_student_t_reference(two_groups):
    a, b = two_groups
    r = stats.ttest_ind(a, b, equal_var=True, labels=("A", "B"))
    assert r["t"] == pytest.approx(-2.0) and r["df"] == pytest.approx(8)
    assert r["mean_difference"] == pytest.approx(-2.0)
    assert r["ci_mean_difference"] == pytest.approx((-2 - T_975_DF8, -2 + T_975_DF8), rel=1e-6)
    d = -2 / math.sqrt(2.5)
    assert r["cohens_d"] == pytest.approx(d)
    assert r["hedges_g"] == pytest.approx(d * (1 - 3 / 31))


def test_student_t_p_value_closed_form_df2():
    # A = [1, 3], B = [5, 7]: t = -4/sqrt(2), df = 2, p = 1 - |t|/sqrt(2 + t^2)
    r = stats.ttest_ind([1, 3], [5, 7], equal_var=True)
    t = -4 / math.sqrt(2)
    assert r["t"] == pytest.approx(t)
    assert r["p_value"] == pytest.approx(1 - abs(t) / math.sqrt(2 + t * t), rel=1e-9)


def test_welch_t_reference():
    df = load("welch_groups.csv")
    r = stats.ttest_ind(df[df.group == "A"].score, df[df.group == "C"].score)
    assert r["test"] == "Welch's t-test"
    se2 = 2.5 / 5 + (56 / 3) / 7
    assert r["t"] == pytest.approx(-5 / math.sqrt(se2))
    welch_df = se2 ** 2 / ((2.5 / 5) ** 2 / 4 + ((56 / 3) / 7) ** 2 / 6)
    assert r["df"] == pytest.approx(welch_df)
    assert welch_df == pytest.approx(8.0371, abs=1e-4)


def test_ttest_missing_value_policy():
    with pytest.raises(ValueError, match="missing"):
        stats.ttest_ind([1, 2, np.nan, 4], [3, 4, 5])
    r = stats.ttest_ind([1, 2, np.nan, 3], [3, 4, 5], nan_policy="omit", labels=("a", "b"))
    assert r["n_missing_omitted"] == {"a": 1, "b": 0} and r["n"] == {"a": 3, "b": 3}


@pytest.mark.parametrize("x, y, err", [
    ([1], [2, 3], ValueError),                       # too few observations
    ([2, 2], [2, 2], ValueError),                    # zero variance
    (["a", "b"], [1, 2], TypeError),                 # non-numeric
])
def test_ttest_failure_cases(x, y, err):
    with pytest.raises(err):
        stats.ttest_ind(x, y)


def test_invalid_options():
    with pytest.raises(ValueError):
        stats.ttest_ind([1, 2, 3], [2, 3, 4], nan_policy="drop")
    with pytest.raises(ValueError):
        stats.ttest_ind([1, 2, 3], [2, 3, 4], confidence=95)


# --- ANOVA ------------------------------------------------------------------ #
def three_groups():
    df = load("clean_three_groups.csv")
    return stats.groups_from_frame(df, "value", "group")


def test_anova_reference_exact():
    r = stats.anova_oneway(three_groups())
    assert r["F"] == pytest.approx(27.0)
    assert (r["df_between"], r["df_within"]) == (2, 6)
    assert r["p_value"] == pytest.approx(1e-3, rel=1e-9)  # F(2, v2): p = (1 + 2F/v2)^(-v2/2)
    assert r["eta_squared"] == pytest.approx(0.9)
    assert r["omega_squared"] == pytest.approx(52 / 61)


def test_welch_anova_reference():
    # Equal n = 3, all variances 1: Welch F = 27 / (1 + 1/6) = 162/7, df = (2, 4)
    r = stats.anova_oneway(three_groups(), welch=True)
    assert r["F"] == pytest.approx(162 / 7)
    assert r["df_within"] == pytest.approx(4.0)
    assert r["p_value"] == pytest.approx((1 + 2 * (162 / 7) / 4) ** -2, rel=1e-9)


def test_anova_failure_cases():
    with pytest.raises(ValueError):
        stats.anova_oneway({"only": [1, 2, 3]})
    with pytest.raises(ValueError):
        stats.anova_oneway({"a": [1, 2], "b": [3]})
    with pytest.raises(ValueError):
        stats.anova_oneway({"a": [1, 1], "b": [3, 3]})


def test_groups_from_frame_refuses_missing_labels():
    df = load("missing.csv")
    with pytest.raises(ValueError, match="no 'group' label"):
        stats.groups_from_frame(df, "age", "group")
    with pytest.raises(KeyError):
        stats.groups_from_frame(load("clean_two_groups.csv"), "score", "group", order=["A", "Z"])


# --- correlation ------------------------------------------------------------ #
def test_pearson_reference():
    df = load("clean_xy.csv")
    r = stats.correlation(df.x, df.y)
    rho = 6 / math.sqrt(60)
    assert r["r"] == pytest.approx(rho)
    t = rho * math.sqrt(3) / math.sqrt(1 - rho ** 2)
    assert r["p_value"] == pytest.approx(t_p_two_sided_df3(t), rel=1e-6)
    z, se = math.atanh(rho), 1 / math.sqrt(5 - 3)
    assert r["ci_r"] == pytest.approx((math.tanh(z - Z_975 * se), math.tanh(z + Z_975 * se)), rel=1e-5)


def test_spearman_reference():
    df = load("clean_xy.csv")
    r = stats.correlation(df.x, df.y_rank_order, method="spearman")
    assert r["r"] == pytest.approx(0.8)          # 1 - 6 * 4 / (5 * 24)
    assert r["ci_r"][0] < 0.8 < r["ci_r"][1]
    assert r["r_squared"] is None


def test_correlation_failure_cases():
    with pytest.raises(ValueError):
        stats.correlation([1, 2], [3, 4])
    with pytest.raises(ValueError):
        stats.correlation([1, 2, 3, 4], [5, 5, 5, 5])
    with pytest.raises(ValueError):
        stats.correlation([1, 2, 3], [1, 2])
    with pytest.raises(ValueError):
        stats.correlation([1, 2, 3, 4], [1, 2, 3, 4], method="kendall")
    with pytest.raises(ValueError, match="missing"):
        stats.correlation([1, 2, 3, np.nan], [1, 2, 3, 4])


# --- regression ------------------------------------------------------------- #
def test_linear_regression_reference():
    df = load("clean_xy.csv")
    r = stats.linear_regression(df.x, df.y, names=("x", "y"))
    assert r["intercept"] == pytest.approx(2.2) and r["slope"] == pytest.approx(0.6)
    assert r["se_slope"] == pytest.approx(math.sqrt(0.8 / 10))     # s^2 = SSE/df = 2.4/3
    assert r["se_intercept"] == pytest.approx(math.sqrt(0.8 * (1 / 5 + 9 / 10)))
    assert r["r_squared"] == pytest.approx(0.6)
    assert r["adj_r_squared"] == pytest.approx(1 - 0.4 * 4 / 3)
    assert r["residual_se"] == pytest.approx(math.sqrt(0.8))
    half = T_975_DF3 * math.sqrt(0.08)
    assert r["ci_slope"] == pytest.approx((0.6 - half, 0.6 + half), rel=1e-6)
    assert r["p_value_slope"] == pytest.approx(t_p_two_sided_df3(0.6 / math.sqrt(0.08)), rel=1e-6)


def test_regression_failure_and_omit():
    with pytest.raises(ValueError):
        stats.linear_regression([3, 3, 3], [1, 2, 3])
    r = stats.linear_regression([1, 2, 3, 4, np.nan], [2, 4, 6, 8, 10], nan_policy="omit")
    assert r["n"] == 4 and r["n_missing_omitted"] == 1 and r["slope"] == pytest.approx(2.0)


def test_format_result_contains_key_numbers(two_groups):
    text = stats.format_result(stats.ttest_ind(*two_groups, equal_var=True))
    assert "Student's t-test" in text and "-2" in text

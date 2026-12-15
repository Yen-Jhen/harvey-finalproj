"""Tests for harvey_tools.checks."""

import math

import numpy as np
import pytest

from harvey_tools import checks
from tests.conftest import load


def test_normality_symmetric_vs_skewed():
    sym = checks.normality([1, 2, 3, 4, 5, 6, 7, 8, 9])
    assert sym["skewness"] == pytest.approx(0.0, abs=1e-12)   # symmetric by construction
    assert 0 <= sym["shapiro_p"] <= 1
    assert any("low power" in n for n in sym["notes"])        # n < 20 warning

    skewed = checks.normality([1, 1, 1, 1, 1, 2, 2, 3, 10, 25])
    assert skewed["skewness"] > 1
    assert any("asymmetric" in n for n in skewed["notes"])


def test_normality_degenerate_inputs():
    assert checks.normality([1, 2])["shapiro_p"] is None
    assert checks.normality([4, 4, 4, 4])["shapiro_p"] is None
    with pytest.raises(ValueError, match="missing"):
        checks.normality([1, 2, np.nan, 4])


def test_levene_identical_spread_gives_zero_statistic():
    # Absolute deviations from the median are [1, 0, 1] in both groups.
    r = checks.variance_homogeneity({"a": [1, 2, 3], "b": [4, 5, 6]})
    assert r["levene_statistic"] == pytest.approx(0.0, abs=1e-12)
    assert r["levene_p"] == pytest.approx(1.0)
    assert r["sd_ratio_max_min"] == pytest.approx(1.0)


def test_variance_sd_ratio_reference():
    df = load("welch_groups.csv")
    r = checks.variance_homogeneity({"A": df[df.group == "A"].score, "C": df[df.group == "C"].score})
    assert r["sd_ratio_max_min"] == pytest.approx(math.sqrt((56 / 3) / 2.5))
    assert any("differ noticeably" in n for n in r["notes"])


def test_sample_size_unequal_groups():
    df = load("unequal_groups.csv")
    r = checks.sample_size({"A": df[df.group == "A"].score, "B": df[df.group == "B"].score})
    assert r["n"] == {"A": 20, "B": 3} and r["total"] == 23
    assert r["small_groups"] == {"B": 3}
    assert r["imbalance_ratio"] == pytest.approx(20 / 3)


def test_influence_flags_planted_point():
    df = load("extreme.csv")
    r = checks.influence(df.x, df.y)
    assert r["max_cooks_d_row"] == 9
    flagged = {f["row"]: f for f in r["flagged"]}
    assert 9 in flagged and "Cook's D" in flagged[9]["reasons"]
    assert r["thresholds"]["cooks_d"] == pytest.approx(4 / 10)


def test_influence_failure_case():
    with pytest.raises(ValueError):
        checks.influence([1, 2, 3], [1, 2, 3])


def test_combined_check_does_not_choose_a_method():
    df = load("welch_groups.csv")
    groups = {"A": df[df.group == "A"].score, "C": df[df.group == "C"].score}
    r = checks.check_group_comparison(groups, "t_test")
    flat = repr(r).lower()
    assert "recommended" not in flat and "use_test" not in flat
    assert "do not make, the method decision" in r["reminder"]
    assert any("Independence" in a for a in r["untestable_assumptions"])
    assert set(r["normality"]) == {"A", "C"}


def test_combined_check_input_validation():
    with pytest.raises(ValueError):
        checks.check_group_comparison({"a": [1, 2], "b": [3, 4], "c": [5, 6]}, "t_test")
    with pytest.raises(ValueError):
        checks.untestable_assumptions("chi_square")


def test_regression_and_correlation_checks_report_untestable_parts():
    df = load("extreme.csv")
    reg = checks.check_regression(df.x, df.y)
    assert 0 <= reg["breusch_pagan"]["p_value"] <= 1
    assert any("Linearity" in s for s in reg["not_checked_numerically"])
    assert any("causal" in s for s in reg["untestable_assumptions"])
    cor = checks.check_correlation(df.x, df.y, method="spearman")
    assert "normality" not in cor and any("confounding" in s for s in cor["untestable_assumptions"])


def test_qq_plot_writes_png(tmp_path):
    out = checks.qq_plot([1, 2, 3, 4, 5, 6], tmp_path / "qq.png")
    assert out.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

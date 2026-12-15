"""Tests for harvey_tools.profile against hand-derived properties of the test data."""

import pandas as pd
import pytest

from harvey_tools.profile import (format_profile, iqr_outliers, load_data, profile_dataset)


def issues(report, column=None):
    return {f["issue"] for f in report["flags"] if column is None or f["column"] == column}


# --- loading --------------------------------------------------------------- #
def test_load_csv_dimensions_and_types(data_dir):
    df = load_data(data_dir / "clean_two_groups.csv")
    assert df.shape == (10, 3)
    rep = profile_dataset(df)
    assert rep["columns"]["score"]["kind"] == "numeric"
    assert rep["columns"]["group"]["kind"] == "categorical"


def test_load_excel_and_sheet_selection(tmp_path, data_dir):
    original = pd.read_csv(data_dir / "clean_two_groups.csv")
    path = tmp_path / "book.xlsx"
    with pd.ExcelWriter(path) as w:
        original.to_excel(w, sheet_name="first", index=False)
        original.head(3).to_excel(w, sheet_name="second", index=False)
    df = load_data(path)
    assert df.attrs["sheet"] == "first" and df.attrs["available_sheets"] == ["first", "second"]
    assert df["score"].tolist() == [1, 2, 3, 4, 5, 3, 4, 5, 6, 7]
    assert load_data(path, sheet="second").shape == (3, 3)


def test_load_big5_encoded_csv(tmp_path):
    path = tmp_path / "big5.csv"
    path.write_bytes("性別,分數\n男,70\n女,80\n".encode("cp950"))
    df = load_data(path)
    assert df.attrs["encoding"] == "cp950"
    assert df.columns.tolist() == ["性別", "分數"] and df["性別"].tolist() == ["男", "女"]


def test_load_rejects_unsupported_and_missing(tmp_path):
    bad = tmp_path / "data.json"
    bad.write_text("{}")
    with pytest.raises(ValueError, match="Unsupported"):
        load_data(bad)
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path / "nope.csv")


def test_profile_rejects_non_dataframe_and_unknown_column(data_dir):
    with pytest.raises(TypeError):
        profile_dataset([1, 2, 3])
    with pytest.raises(KeyError):
        profile_dataset(load_data(data_dir / "clean_two_groups.csv"), group_cols=["nope"])


# --- clean data ------------------------------------------------------------- #
def test_clean_data_has_no_flags_and_correct_descriptives(data_dir):
    rep = profile_dataset(load_data(data_dir / "clean_two_groups.csv"), group_cols=["group"])
    assert rep["flags"] == []
    d = rep["descriptives"]["score"]
    assert d["n"] == 10 and d["mean"] == pytest.approx(4.0)        # (15 + 25) / 10
    assert d["min"] == 1 and d["max"] == 7 and d["median"] == pytest.approx(4.0)
    assert rep["group_sizes"]["group"]["sizes"] == {"A": 5, "B": 5}


# --- problems --------------------------------------------------------------- #
def test_missing_values(data_dir):
    rep = profile_dataset(load_data(data_dir / "missing.csv"), group_cols=["group"])
    m = rep["missing"]
    assert (m["age"]["n_missing"], m["age"]["pct_missing"]) == (2, 20.0)
    assert (m["score"]["n_missing"], m["score"]["pct_missing"]) == (1, 10.0)
    assert m["id"]["n_missing"] == 0
    assert "missing values" in issues(rep, "age")
    assert rep["group_sizes"]["group"]["n_missing_label"] == 1
    assert "missing group label" in issues(rep, "group")


def test_duplicate_rows_and_ids(data_dir):
    rep = profile_dataset(load_data(data_dir / "duplicates.csv"), id_cols=["id"])
    dup = rep["duplicates"]
    assert dup["n_extra_copies"] == 1
    assert dup["rows_involved"] == [0, 3]
    assert dup["id_rows_involved"] == [0, 1, 3, 4]
    assert {"duplicate rows", "duplicate identifiers"} <= issues(rep)


def test_iqr_outlier_fences_match_hand_calculation(data_dir):
    rep = profile_dataset(load_data(data_dir / "extreme.csv"))
    out = rep["outliers_iqr"]["value"]
    assert out["q1"] == pytest.approx(3.25) and out["q3"] == pytest.approx(7.75)
    assert out["lower_fence"] == pytest.approx(-3.5) and out["upper_fence"] == pytest.approx(14.5)
    assert out["rows"] == [9] and out["values"] == [100]
    assert rep["outliers_iqr"]["y"]["n_outliers"] == 0
    assert "potential outliers (IQR)" in issues(rep, "value")


def test_iqr_skips_tiny_series():
    assert iqr_outliers(pd.Series([1, 2, 100]))["n_outliers"] == 0


def test_inconsistent_labels_and_numbers_as_text(data_dir):
    rep = profile_dataset(load_data(data_dir / "messy_labels.csv"))
    variants = rep["label_variants"]["gender"]
    assert set(variants) == {"male", "female"}
    assert variants["male"] == {"Male": 1, "male": 1, " Male": 1}
    assert variants["female"] == {"Female": 2, "FEMALE": 1, "female": 1}
    # Known limitation: abbreviations are not linked to full labels.
    assert all("F" not in v for v in variants.values())
    assert "inconsistent category labels" in issues(rep, "gender")
    assert "numbers stored as text" in issues(rep, "income")


def test_unequal_and_small_groups(data_dir):
    rep = profile_dataset(load_data(data_dir / "unequal_groups.csv"), group_cols=["group"])
    g = rep["group_sizes"]["group"]
    assert g["sizes"] == {"A": 20, "B": 3}
    assert g["imbalance_ratio"] == pytest.approx(20 / 3)
    assert {"small groups", "unequal group sizes"} <= issues(rep, "group")


def test_profile_never_modifies_input(data_dir):
    df = load_data(data_dir / "messy_labels.csv")
    before = df.copy()
    profile_dataset(df)
    pd.testing.assert_frame_equal(df, before)


def test_format_profile_is_readable(data_dir):
    text = format_profile(profile_dataset(load_data(data_dir / "duplicates.csv")))
    assert text.startswith("# Data inspection report")
    assert "duplicate rows" in text and "No observations were modified" in text

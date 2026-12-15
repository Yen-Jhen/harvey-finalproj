"""Data inspection: load a CSV/Excel file and flag potential problems.

This module only *reports*. It never modifies, drops, or recodes data; the
returned report describes what was found so a person can decide what to do.

Typical use
-----------
>>> from harvey_tools.profile import load_data, profile_dataset, format_profile
>>> df = load_data("data/raw/survey.csv")
>>> report = profile_dataset(df, group_cols=["gender"])
>>> print(format_profile(report))

Command line
------------
    .venv/bin/python -m harvey_tools.profile data/raw/survey.csv --group gender
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

CSV_EXTENSIONS = {".csv", ".txt", ".tsv"}
EXCEL_EXTENSIONS = {".xlsx", ".xlsm", ".xls"}
# Tried in order. cp950 covers Big5 files exported by Excel in Taiwan.
CSV_ENCODINGS = ("utf-8-sig", "cp950", "latin-1")

MAX_CATEGORY_LEVELS = 20      # non-numeric columns with <= this many levels are "categorical"
IQR_MULTIPLIER = 1.5          # Tukey's fences
SMALL_GROUP_N = 5             # heuristic: groups smaller than this are flagged
IMBALANCE_RATIO = 3.0         # heuristic: largest/smallest group above this is flagged
NUMERIC_TEXT_SHARE = 0.9      # share of text values that parse as numbers -> flag


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_data(path: str | Path, sheet: str | int | None = None) -> pd.DataFrame:
    """Read a CSV or Excel file into a DataFrame without altering values.

    The file format is chosen from the extension. Load metadata (file name,
    encoding or sheet used, available sheets) is stored in ``df.attrs``.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    ext = path.suffix.lower()

    if ext in CSV_EXTENSIONS:
        sep = "\t" if ext == ".tsv" else None  # None = let pandas sniff , ; etc.
        last_error: Exception | None = None
        for enc in CSV_ENCODINGS:
            try:
                df = pd.read_csv(path, sep=sep, engine="python", encoding=enc)
                df.attrs.update({"source": str(path), "format": "csv", "encoding": enc})
                return df
            except UnicodeDecodeError as err:
                last_error = err
        raise ValueError(f"Could not decode {path} with {CSV_ENCODINGS}") from last_error

    if ext in EXCEL_EXTENSIONS:
        with pd.ExcelFile(path) as xls:
            sheets = list(xls.sheet_names)
            chosen = sheets[0] if sheet is None else sheet
            df = pd.read_excel(xls, sheet_name=chosen)
        df.attrs.update({"source": str(path), "format": "excel",
                         "sheet": chosen, "available_sheets": sheets})
        return df

    raise ValueError(
        f"Unsupported file type '{ext}'. Supported: "
        f"{sorted(CSV_EXTENSIONS | EXCEL_EXTENSIONS)}"
    )


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _py(value: Any) -> Any:
    """Convert numpy/pandas scalars to plain Python for JSON and readability."""
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if np.isnan(value) else float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if value is pd.NA or value is pd.NaT:
        return None
    return value


def _normalize_label(value: Any) -> str:
    """Lower-case, trim, and collapse internal whitespace."""
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def classify_column(series: pd.Series) -> str:
    """Return 'numeric', 'boolean', 'datetime', 'categorical' or 'text'."""
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if series.dropna().nunique() <= MAX_CATEGORY_LEVELS:
        return "categorical"
    return "text"


def _flag(flags: list, severity: str, column: str | None, issue: str, detail: str) -> None:
    flags.append({"severity": severity, "column": column, "issue": issue, "detail": detail})


# --------------------------------------------------------------------------- #
# Individual inspections (each usable on its own)
# --------------------------------------------------------------------------- #
def missing_summary(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    n = len(df)
    out = {}
    for col in df.columns:
        k = int(df[col].isna().sum())
        out[str(col)] = {"n_missing": k, "pct_missing": round(100 * k / n, 2) if n else 0.0}
    return out


def duplicate_summary(df: pd.DataFrame, id_cols: list[str] | None = None) -> dict[str, Any]:
    """Full-row duplicates, and (optionally) duplicated identifier values."""
    involved = df.duplicated(keep=False)
    result: dict[str, Any] = {
        "n_extra_copies": int(df.duplicated(keep="first").sum()),
        "rows_involved": [_py(i) for i in df.index[involved]],
    }
    if id_cols:
        key_dup = df.duplicated(subset=id_cols, keep=False)
        result["id_cols"] = list(id_cols)
        result["id_rows_involved"] = [_py(i) for i in df.index[key_dup]]
    return result


def iqr_outliers(series: pd.Series, multiplier: float = IQR_MULTIPLIER) -> dict[str, Any]:
    """Tukey fences: values outside [Q1 - k*IQR, Q3 + k*IQR].

    Quartiles use pandas' default linear interpolation. Flagged values are
    *potential* outliers only; they may be valid observations.
    """
    s = pd.to_numeric(series, errors="coerce").dropna()
    if len(s) < 4:
        return {"n_used": int(len(s)), "note": "fewer than 4 values; IQR check skipped",
                "n_outliers": 0, "rows": []}
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - multiplier * iqr, q3 + multiplier * iqr
    mask = (s < lower) | (s > upper)
    return {
        "n_used": int(len(s)), "q1": _py(q1), "q3": _py(q3), "iqr": _py(iqr),
        "lower_fence": _py(lower), "upper_fence": _py(upper),
        "n_outliers": int(mask.sum()),
        "rows": [_py(i) for i in s.index[mask]],
        "values": [_py(v) for v in s[mask]],
    }


def label_variants(series: pd.Series) -> dict[str, dict[str, int]]:
    """Groups of labels that differ only in case or spacing.

    Returns {normalized_label: {raw_label: count, ...}} for groups with more
    than one raw spelling. Abbreviations (e.g. 'F' vs 'Female') and typos are
    NOT detected.
    """
    s = series.dropna()
    s = s[s.map(lambda v: isinstance(v, str))]
    groups: dict[str, dict[str, int]] = {}
    for raw, count in s.value_counts().items():
        groups.setdefault(_normalize_label(raw), {})[raw] = int(count)
    return {k: v for k, v in groups.items() if len(v) > 1}


def group_sizes(df: pd.DataFrame, col: str) -> dict[str, Any]:
    counts = df[col].value_counts(dropna=True)
    sizes = {str(k): int(v) for k, v in counts.items()}
    n_missing = int(df[col].isna().sum())
    ratio = (counts.max() / counts.min()) if len(counts) >= 2 and counts.min() > 0 else None
    return {"sizes": sizes, "n_missing_label": n_missing,
            "imbalance_ratio": _py(ratio) if ratio is not None else None}


def _numeric_text_share(series: pd.Series) -> float:
    s = series.dropna()
    s = s[s.map(lambda v: isinstance(v, str))]
    if s.empty:
        return 0.0
    return float(pd.to_numeric(s.str.replace(",", "", regex=False).str.strip(),
                               errors="coerce").notna().mean())


# --------------------------------------------------------------------------- #
# Full profile
# --------------------------------------------------------------------------- #
def profile_dataset(
    df: pd.DataFrame,
    group_cols: list[str] | None = None,
    id_cols: list[str] | None = None,
) -> dict[str, Any]:
    """Inspect a DataFrame and return a report of potential problems.

    Parameters
    ----------
    group_cols : columns to report group sizes for. If None, every categorical
        column is used.
    id_cols : columns that should uniquely identify a row (e.g. student ID).

    The input DataFrame is not modified.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("profile_dataset expects a pandas DataFrame; use load_data() first.")
    for col in (group_cols or []) + (id_cols or []):
        if col not in df.columns:
            raise KeyError(f"Column '{col}' not found. Available: {list(df.columns)}")

    data = df.copy()  # defensive: never touch the caller's object
    flags: list[dict[str, str]] = []
    n_rows, n_cols = data.shape

    report: dict[str, Any] = {
        "source": dict(df.attrs),
        "n_rows": n_rows,
        "n_columns": n_cols,
        "columns": {},
    }
    if n_rows == 0:
        _flag(flags, "warning", None, "empty dataset", "The dataset has no rows.")

    # Column types ----------------------------------------------------------
    for col in data.columns:
        s = data[col]
        kind = classify_column(s)
        report["columns"][str(col)] = {"dtype": str(s.dtype), "kind": kind,
                                       "n_unique": int(s.nunique(dropna=True))}
        if kind in {"categorical", "text"} and _numeric_text_share(s) >= NUMERIC_TEXT_SHARE:
            _flag(flags, "warning", str(col), "numbers stored as text",
                  "Most values look numeric but the column was read as text "
                  "(e.g. thousand separators, units, or codes like 'N/A').")
        if n_rows and s.nunique(dropna=True) == 1:
            _flag(flags, "info", str(col), "constant column",
                  "Only one distinct value; it cannot explain variation.")

    # Missing values --------------------------------------------------------
    report["missing"] = missing_summary(data)
    for col, m in report["missing"].items():
        if m["n_missing"]:
            sev = "warning" if m["pct_missing"] >= 5 else "info"
            _flag(flags, sev, col, "missing values",
                  f"{m['n_missing']} missing ({m['pct_missing']}%).")

    # Duplicates ------------------------------------------------------------
    report["duplicates"] = duplicate_summary(data, id_cols)
    if report["duplicates"]["n_extra_copies"]:
        _flag(flags, "warning", None, "duplicate rows",
              f"{report['duplicates']['n_extra_copies']} extra cop(ies) of identical rows; "
              f"rows involved: {report['duplicates']['rows_involved']}.")
    if id_cols and report["duplicates"]["id_rows_involved"]:
        _flag(flags, "warning", ", ".join(id_cols), "duplicate identifiers",
              f"Rows sharing an identifier: {report['duplicates']['id_rows_involved']}.")

    # Descriptive statistics and outliers (numeric columns) -----------------
    numeric_cols = [c for c in data.columns if report["columns"][str(c)]["kind"] == "numeric"]
    report["descriptives"] = {}
    report["outliers_iqr"] = {}
    for col in numeric_cols:
        s = data[col].dropna()
        report["descriptives"][str(col)] = {
            "n": int(s.size),
            "mean": _py(s.mean()) if s.size else None,
            "sd": _py(s.std(ddof=1)) if s.size > 1 else None,
            "min": _py(s.min()) if s.size else None,
            "q1": _py(s.quantile(0.25)) if s.size else None,
            "median": _py(s.median()) if s.size else None,
            "q3": _py(s.quantile(0.75)) if s.size else None,
            "max": _py(s.max()) if s.size else None,
        }
        out = iqr_outliers(data[col])
        report["outliers_iqr"][str(col)] = out
        if out["n_outliers"]:
            _flag(flags, "warning", str(col), "potential outliers (IQR)",
                  f"{out['n_outliers']} value(s) outside [{out['lower_fence']:.4g}, "
                  f"{out['upper_fence']:.4g}] at rows {out['rows']}. Check whether they "
                  f"are errors or genuine values before deciding anything.")

    # Categorical summaries, label consistency ------------------------------
    cat_cols = [c for c in data.columns if report["columns"][str(c)]["kind"] == "categorical"]
    report["frequencies"] = {
        str(c): {str(k): int(v) for k, v in data[c].value_counts(dropna=False).items()}
        for c in cat_cols
    }
    report["label_variants"] = {}
    for col in [c for c in data.columns if report["columns"][str(c)]["kind"] in {"categorical", "text"}]:
        variants = label_variants(data[col])
        if variants:
            report["label_variants"][str(col)] = variants
            desc = "; ".join(" / ".join(repr(r) for r in v) for v in variants.values())
            _flag(flags, "warning", str(col), "inconsistent category labels",
                  f"Labels that differ only in case/spacing: {desc}.")

    # Group sizes -----------------------------------------------------------
    report["group_sizes"] = {}
    for col in (group_cols if group_cols is not None else cat_cols):
        g = group_sizes(data, col)
        report["group_sizes"][str(col)] = g
        small = {k: v for k, v in g["sizes"].items() if v < SMALL_GROUP_N}
        if small:
            _flag(flags, "warning", str(col), "small groups",
                  f"Groups with fewer than {SMALL_GROUP_N} observations: {small}.")
        if g["imbalance_ratio"] is not None and g["imbalance_ratio"] > IMBALANCE_RATIO:
            _flag(flags, "info", str(col), "unequal group sizes",
                  f"Largest/smallest group ratio = {g['imbalance_ratio']:.2f}.")
        if g["n_missing_label"]:
            _flag(flags, "warning", str(col), "missing group label",
                  f"{g['n_missing_label']} row(s) have no group label.")

    report["flags"] = flags
    report["note"] = ("Flags are potential problems for a person to review. "
                      "No observations were modified or removed.")
    return report


def inspect_file(path: str | Path, sheet: str | int | None = None,
                 group_cols: list[str] | None = None,
                 id_cols: list[str] | None = None) -> dict[str, Any]:
    """Convenience: load_data + profile_dataset."""
    return profile_dataset(load_data(path, sheet), group_cols=group_cols, id_cols=id_cols)


# --------------------------------------------------------------------------- #
# Formatting
# --------------------------------------------------------------------------- #
def format_profile(report: dict[str, Any]) -> str:
    """Render a profile report as readable Markdown."""
    lines = ["# Data inspection report", ""]
    src = report.get("source") or {}
    if src.get("source"):
        extra = src.get("encoding") or f"sheet {src.get('sheet')!r} of {src.get('available_sheets')}"
        lines.append(f"Source: `{src['source']}` ({extra})")
    lines += [f"Dimensions: {report['n_rows']} rows x {report['n_columns']} columns", ""]

    lines += ["## Columns", "", "| Column | Type | Kind | Unique | Missing (%) |", "|---|---|---|---|---|"]
    for col, info in report["columns"].items():
        m = report["missing"][col]
        lines.append(f"| {col} | {info['dtype']} | {info['kind']} | {info['n_unique']} | "
                     f"{m['n_missing']} ({m['pct_missing']}%) |")

    if report["descriptives"]:
        lines += ["", "## Numeric columns", "",
                  "| Column | n | Mean | SD | Min | Median | Max |", "|---|---|---|---|---|---|---|"]
        fmt = lambda v: "-" if v is None else f"{v:.4g}"
        for col, d in report["descriptives"].items():
            lines.append(f"| {col} | {d['n']} | {fmt(d['mean'])} | {fmt(d['sd'])} | "
                         f"{fmt(d['min'])} | {fmt(d['median'])} | {fmt(d['max'])} |")

    if report["group_sizes"]:
        lines += ["", "## Group sizes", ""]
        for col, g in report["group_sizes"].items():
            lines.append(f"- **{col}**: {g['sizes']}"
                         + (f" (missing label: {g['n_missing_label']})" if g["n_missing_label"] else ""))

    lines += ["", f"## Flags ({len(report['flags'])})", ""]
    if not report["flags"]:
        lines.append("No potential problems detected by the automatic checks.")
    for f in report["flags"]:
        where = f" `{f['column']}`" if f["column"] else ""
        lines.append(f"- [{f['severity'].upper()}]{where} {f['issue']}: {f['detail']}")
    lines += ["", f"_{report['note']}_"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Inspect a CSV/Excel dataset for potential problems.")
    p.add_argument("path")
    p.add_argument("--sheet", default=None, help="Excel sheet name (default: first sheet)")
    p.add_argument("--group", nargs="*", default=None, help="grouping column(s)")
    p.add_argument("--id", nargs="*", default=None, help="identifier column(s)")
    p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    a = p.parse_args(argv)
    report = inspect_file(a.path, a.sheet, a.group, a.id)
    print(json.dumps(report, indent=2, ensure_ascii=False, default=str) if a.json
          else format_profile(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

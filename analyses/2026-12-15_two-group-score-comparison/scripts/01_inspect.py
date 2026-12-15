"""01_inspect.py — profile the input data; nothing is modified.

Analysis: analyses/2026-12-15_two-group-score-comparison/
Run:      .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_two-group-score-comparison analyses/2026-12-15_two-group-score-comparison/scripts/01_inspect.py
Decisions applied: none
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
if Path.cwd().resolve() != ROOT:
    sys.exit("Run this script from the project root (relative data paths depend on it).")

from harvey_tools import profile  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
OUT.mkdir(exist_ok=True)
DATA = "tests/data/clean_two_groups.csv"            # relative to the project root; read only
GROUP_COLS, ID_COLS = ["group"], ["id"]   # categorical columns used by the objective; ID columns

df = profile.load_data(DATA)
report = profile.profile_dataset(df, group_cols=GROUP_COLS, id_cols=ID_COLS)
(OUT / "01_profile.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
(OUT / "01_profile.md").write_text(profile.format_profile(report), encoding="utf-8")

lines = ["# Category values (full counts, including missing)", ""]
for col in GROUP_COLS:
    counts = df[col].value_counts(dropna=False)
    lines += [f"## {col}", "", "| Value (repr) | n |", "|---|---|"]
    lines += [f"| {v!r} | {n} |" for v, n in counts.items()] + [""]
(OUT / "01_categories.md").write_text("\n".join(lines), encoding="utf-8")
print(profile.format_profile(report))

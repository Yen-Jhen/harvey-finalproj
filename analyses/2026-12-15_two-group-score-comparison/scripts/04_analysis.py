"""04_analysis.py — descriptives by group and Welch t-test of score, B vs A.

Analysis: analyses/2026-12-15_two-group-score-comparison/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_two-group-score-comparison analyses/2026-12-15_two-group-score-comparison/scripts/04_analysis.py
Decisions applied: none
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # project root
sys.path.insert(0, str(ROOT))
if Path.cwd().resolve() != ROOT:
    sys.exit("Run this script from the project root (relative data paths depend on it).")

from harvey_tools import checks, profile, stats  # noqa: E402,F401

ANALYSIS = Path(__file__).resolve().parents[1]
OUT = ANALYSIS / "outputs"
OUT.mkdir(exist_ok=True)
DATA = "tests/data/clean_two_groups.csv"                          # relative to the project root; never write here


def save(name: str, result: dict, text: str | None = None) -> None:
    """Save exact values (JSON) and a readable version (Markdown)."""
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str),
                                      encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                    encoding="utf-8")


df = profile.load_data(DATA)
# --- step-specific code below; use harvey_tools functions, do not modify df in place ---
groups = stats.groups_from_frame(df, value="score", group="group", order=["A", "B"])
desc = {label: stats.describe(x, name=f"score, group {label}") for label, x in groups.items()}
save("04_descriptives", desc, "\n\n".join(stats.format_result(d) for d in desc.values()))
# Welch t-test; mean difference = mean(B) - mean(A)
res = stats.ttest_ind(groups["B"], groups["A"], equal_var=False, labels=("B", "A"))
save("04_welch_ttest", res)
print("\n\n".join(stats.format_result(d) for d in desc.values()))
print(stats.format_result(res))

"""03_checks.py — assumption checks for comparing score between groups A and B.

Analysis: analyses/2026-12-15_two-group-score-comparison/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_two-group-score-comparison analyses/2026-12-15_two-group-score-comparison/scripts/03_checks.py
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
result = checks.check_group_comparison(groups, method="t_test")
save("03_checks", result)
for label, x in groups.items():
    checks.qq_plot(x, OUT / f"03_qq_{label}.png", title=f"Normal Q-Q plot: score, group {label} (n={len(x)})")
print(stats.format_result(result))

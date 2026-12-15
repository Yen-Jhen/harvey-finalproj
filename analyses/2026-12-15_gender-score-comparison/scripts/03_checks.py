"""03_checks.py — assumption checks for Female vs Male score, both F scenarios.

Analysis: analyses/2026-12-15_gender-score-comparison/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_gender-score-comparison analyses/2026-12-15_gender-score-comparison/scripts/03_checks.py
Decisions applied: Decision 1 (via 02_clean.py output), Decision 2 (F excluded = primary; F merged into Female = sensitivity)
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
DATA = "data/processed/2026-12-15_gender-score-comparison_clean.csv"                          # relative to the project root; produced by 02_clean.py; read only


def save(name: str, result: dict, text: str | None = None) -> None:
    """Save exact values (JSON) and a readable version (Markdown)."""
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str),
                                      encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                    encoding="utf-8")


df = profile.load_data(DATA)
# --- step-specific code below; use harvey_tools functions, do not modify df in place ---

# Decision 2: two classifications of the ambiguous label "F" (meaning NOT confirmed).
# Built in memory only; the input file is not changed.
def scenarios(df):
    primary = df[df["gender"] != "F"]                         # F treated as unknown, excluded (PRIMARY)
    sens = df.assign(gender=df["gender"].replace({"F": "Female"}))  # F merged into Female (SENSITIVITY)
    return {"primary_F_excluded": primary, "sensitivity_F_as_Female": sens}

assert set(df["gender"]) == {"Female", "Male", "F"}, set(df["gender"])
SCEN = scenarios(df)

for name, d in SCEN.items():
    groups = stats.groups_from_frame(d, value="score", group="gender", order=["Female", "Male"])
    res = checks.check_group_comparison(groups, method="t_test")
    save(f"03_checks_{name}", res)
    for label, x in groups.items():
        checks.qq_plot(x, OUT / f"03_qq_{name}_{label}.png", title=f"Q-Q: score, {label} (n={len(x)}), {name}")
    print(f"=== {name}\n{stats.format_result(res)}\n")

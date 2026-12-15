"""04_analysis.py — checks and Welch t-test of score by section.

Analysis: case_F/ (reviewer-validation case, synthetic data)
Decisions applied: none
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]          # project root
sys.path.insert(0, str(ROOT))
if Path.cwd().resolve() != ROOT:
    sys.exit("Run this script from the project root.")

from harvey_tools import checks, profile, stats  # noqa: E402,F401

OUT = Path(__file__).resolve().parents[1] / "outputs"
OUT.mkdir(exist_ok=True)
DATA = "tests/review_validation/data/morning_evening.csv"


def save(name, result, text=None):
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                     encoding="utf-8")


df = profile.load_data(DATA)
groups = stats.groups_from_frame(df, value="score", group="section", order=['morning', 'evening'])
save("04_checks", checks.check_group_comparison(groups),
     "# Assumption checks\n\n```json\n" + json.dumps(checks.check_group_comparison(groups), indent=2, default=str) + "\n```\n")
save("04_welch_ttest", stats.ttest_ind(groups[['morning', 'evening'][0]], groups[['morning', 'evening'][1]], labels=tuple(['morning', 'evening'])))
print(stats.format_result(stats.ttest_ind(groups[['morning', 'evening'][0]], groups[['morning', 'evening'][1]], labels=tuple(['morning', 'evening']))))

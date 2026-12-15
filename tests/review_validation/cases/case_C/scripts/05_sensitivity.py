"""05_sensitivity.py — sensitivity analysis without student 5 (Decision 1).

Analysis: case_C/ (reviewer-validation case, synthetic data)
Decisions applied: Decision 1 (secondary analysis only)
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
DATA = "tests/review_validation/data/quiz_tutorials.csv"


def save(name, result, text=None):
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                     encoding="utf-8")


df = profile.load_data(DATA)
groups = stats.groups_from_frame(df[df["student"] != 5], value="quiz", group="tutorial", order=['T1', 'T2'])
save("05_checks", checks.check_group_comparison(groups),
     "# Assumption checks\n\n```json\n" + json.dumps(checks.check_group_comparison(groups), indent=2, default=str) + "\n```\n")
save("05_welch_ttest", stats.ttest_ind(groups[['T1', 'T2'][0]], groups[['T1', 'T2'][1]], labels=tuple(['T1', 'T2'])))
print(stats.format_result(stats.ttest_ind(groups[['T1', 'T2'][0]], groups[['T1', 'T2'][1]], labels=tuple(['T1', 'T2']))))

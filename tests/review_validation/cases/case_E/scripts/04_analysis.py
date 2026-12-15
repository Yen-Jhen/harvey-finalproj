"""04_analysis.py — checks, Pearson correlation and simple regression.

Analysis: case_E/ (reviewer-validation case, synthetic data)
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
DATA = "tests/review_validation/data/study_survey.csv"


def save(name, result, text=None):
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                     encoding="utf-8")


df = profile.load_data(DATA)
x, y = df["study_hours"], df["exam_score"]
chk = checks.check_correlation(x, y, names=("study_hours", "exam_score"))
save("03_checks", chk, "# Assumption checks\n\n```json\n" + json.dumps(chk, indent=2, default=str) + "\n```\n")
save("04_correlation", stats.correlation(x, y, names=("study_hours", "exam_score")))
save("04_regression", stats.linear_regression(x, y, names=("study_hours", "exam_score")))

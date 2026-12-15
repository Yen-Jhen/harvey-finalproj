"""02_clean.py — recode gender case/spacing variants (Decision 1).

Analysis: analyses/2026-12-15_gender-score-comparison/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_gender-score-comparison analyses/2026-12-15_gender-score-comparison/scripts/02_clean.py
Decisions applied: Decision 1 (see decisions.md); P2 (label F) still open, F left unchanged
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
DATA = "tests/data/messy_labels.csv"                          # relative to the project root; never write here


def save(name: str, result: dict, text: str | None = None) -> None:
    """Save exact values (JSON) and a readable version (Markdown)."""
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str),
                                      encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                    encoding="utf-8")

df = profile.load_data(DATA)
clean = df.copy()

# Decision 1: merge labels that differ only in case or surrounding spaces.
# Only these six exact spellings are recoded; any other label (e.g. 'F', P2 open) is left unchanged.
RECODE = {"Male": "Male", "male": "Male", " Male": "Male",
          "Female": "Female", "FEMALE": "Female", "female": "Female"}
clean["gender"] = clean["gender"].map(lambda v: RECODE.get(v, v))

PROCESSED = ROOT / "data/processed" / f"{ANALYSIS.name}_clean.csv"
PROCESSED.parent.mkdir(parents=True, exist_ok=True)
clean.to_csv(PROCESSED, index=False)

before = df["gender"].value_counts(dropna=False)
after = clean["gender"].value_counts(dropna=False)
lines = ["# 02_clean: gender labels before and after Decision 1", "",
         f"Rows in: {len(df)}; rows out: {len(clean)} (no rows removed)", "",
         "## Before", "", "| Value (repr) | n |", "|---|---|"]
lines += [f"| {v!r} | {n} |" for v, n in before.items()]
lines += ["", "## After", "", "| Value (repr) | n |", "|---|---|"]
lines += [f"| {v!r} | {n} |" for v, n in after.items()]
lines += ["", f"Written to `data/processed/{PROCESSED.name}`. Label 'F' unchanged (pending P2)."]
(OUT / "02_clean_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

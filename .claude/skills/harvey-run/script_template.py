"""NN_<step>.py — <one line: what this step does>.

Analysis: analyses/<YYYY-MM-DD_topic>/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/<dir> analyses/<dir>/scripts/NN_<step>.py
Decisions applied: <none | Decision n (see decisions.md)>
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
DATA = "data/raw/<file>.csv"                          # relative to the project root; never write here


def save(name: str, result: dict, text: str | None = None) -> None:
    """Save exact values (JSON) and a readable version (Markdown)."""
    (OUT / f"{name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str),
                                      encoding="utf-8")
    (OUT / f"{name}.md").write_text(text if text is not None else stats.format_result(result),
                                    encoding="utf-8")


df = profile.load_data(DATA)
# --- step-specific code below; use harvey_tools functions, do not modify df in place ---

"""Replay the two published synthetic examples in disposable directories."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("2026-12-15_two-group-score-comparison", "clean_two_groups.csv", "04_welch_ttest.json"),
    ("2026-12-15_gender-score-comparison", "messy_labels.csv", "04_sensitivity_summary.json"),
]


def compare(expected, observed, path="result"):
    if isinstance(expected, dict) and isinstance(observed, dict) and expected.keys() == observed.keys():
        for key, val in expected.items():
            compare(val, observed[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(observed, list) and len(expected) == len(observed):
        for i, val in enumerate(expected):
            compare(val, observed[i], f"{path}[{i}]")
    elif type(expected) is float and type(observed) in (int, float):
        if not math.isclose(expected, observed, rel_tol=1e-7, abs_tol=1e-9):
            raise ValueError(f"{path}: {observed} != {expected}")
    elif type(expected) != type(observed) or expected != observed:
        raise ValueError(f"Result mismatch at {path}")


def replay(case, source, result):
    ref = ROOT / "analyses" / case
    rel = Path("tests/data") / source
    digest = json.loads((ref / "inputs.json").read_text())[0]["sha256"]
    with TemporaryDirectory(prefix="harvey-") as temp:
        root = Path(temp)
        (root / rel.parent).mkdir(parents=True)
        (root / "data/processed").mkdir(parents=True)
        shutil.copyfile(ROOT / rel, root / rel)
        folder = root / "analyses" / case
        shutil.copytree(ROOT / "harvey_tools", root / "harvey_tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ref / "scripts", folder / "scripts")
        print(f"Running {case} ...", flush=True)
        for step in sorted((folder / "scripts").glob("*.py")):
            if hashlib.sha256((root / rel).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Input changed: {source}")
            subprocess.run([sys.executable, str(step)], cwd=root, check=True,
                           stdout=subprocess.DEVNULL, env=dict(os.environ, MPLBACKEND="Agg"))
        if hashlib.sha256((root / rel).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {source}")
        actual = json.loads((folder / "outputs" / result).read_text())
        compare(json.loads((ref / "outputs" / result).read_text()), actual)
        if "mean_difference" in actual:
            print("PASS  B - A = %.2f, p = %.4f" % (actual["mean_difference"], actual["p_value"]))
        else:
            print("PASS  Female - Male: excluded %.2f, included %.2f" %
                  tuple(actual[k]["mean_difference_F_minus_M"] for k in ("primary_F_excluded", "sensitivity_F_as_Female")))


if __name__ == "__main__":
    for args in CASES:
        replay(*args)

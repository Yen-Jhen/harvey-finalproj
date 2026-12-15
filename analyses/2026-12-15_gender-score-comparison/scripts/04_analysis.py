"""04_analysis.py — descriptives and Welch t-test (Female − Male), primary and sensitivity scenarios.

Analysis: analyses/2026-12-15_gender-score-comparison/
Run from the project root through the recorder:
    .venv/bin/python -m harvey_tools.records run analyses/2026-12-15_gender-score-comparison analyses/2026-12-15_gender-score-comparison/scripts/04_analysis.py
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

summary = {}
for name, d in SCEN.items():
    groups = stats.groups_from_frame(d, value="score", group="gender", order=["Female", "Male"])
    desc = {label: stats.describe(x, name=f"score, {label}") for label, x in groups.items()}
    save(f"04_descriptives_{name}", desc, "\n\n".join(stats.format_result(v) for v in desc.values()))
    tt = stats.ttest_ind(groups["Female"], groups["Male"], equal_var=False, labels=("Female", "Male"))
    save(f"04_welch_{name}", tt)
    summary[name] = {"rows_used": len(d), "n": tt["n"], "mean": tt["mean"], "sd": tt["sd"],
                     "mean_difference_F_minus_M": tt["mean_difference"], "ci": tt["ci_mean_difference"],
                     "t": tt["t"], "df": tt["df"], "p_value": tt["p_value"], "hedges_g": tt["hedges_g"]}

# Pre-specified criterion (plan.md): same sign of difference AND CI excludes 0 in both or in neither.
p, s = summary["primary_F_excluded"], summary["sensitivity_F_as_Female"]
def excl0(ci): return ci[0] > 0 or ci[1] < 0
summary["comparison"] = {
    "same_sign": (p["mean_difference_F_minus_M"] > 0) == (s["mean_difference_F_minus_M"] > 0),
    "ci_excludes_zero": {"primary": excl0(p["ci"]), "sensitivity": excl0(s["ci"])},
    "difference_change_sensitivity_minus_primary": s["mean_difference_F_minus_M"] - p["mean_difference_F_minus_M"],
}
summary["comparison"]["conclusion_unchanged"] = (summary["comparison"]["same_sign"]
    and excl0(p["ci"]) == excl0(s["ci"]))

rows = ["# Sensitivity comparison (Decision 2)", "",
        "| Scenario | Female n | Male n | Female mean | Male mean | Diff (F−M) | 95% CI | t | df | p | Hedges' g |",
        "|---|---|---|---|---|---|---|---|---|---|---|"]
for name in ["primary_F_excluded", "sensitivity_F_as_Female"]:
    r = summary[name]
    rows.append(f"| {name} | {r['n']['Female']} | {r['n']['Male']} | {r['mean']['Female']:.2f} | {r['mean']['Male']:.2f} | "
                f"{r['mean_difference_F_minus_M']:.2f} | [{r['ci'][0]:.2f}, {r['ci'][1]:.2f}] | {r['t']:.3f} | {r['df']:.2f} | "
                f"{r['p_value']:.3f} | {r['hedges_g']:.2f} |")
c = summary["comparison"]
rows += ["", f"Same sign: {c['same_sign']}; CI excludes 0: {c['ci_excludes_zero']}; "
         f"conclusion unchanged (pre-specified criterion): {c['conclusion_unchanged']}; "
         f"change in difference (sensitivity − primary): {c['difference_change_sensitivity_minus_primary']:.2f}"]
save("04_sensitivity_summary", summary, "\n".join(rows) + "\n")
print("\n".join(rows))

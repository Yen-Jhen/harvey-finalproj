"""Build the controlled reviewer-validation cases (synthetic data, known answers).

Run from the project root:
    .venv/bin/python tests/review_validation/build_cases.py

Creates (and overwrites):
    tests/review_validation/data/*.csv              synthetic datasets (seeded)
    tests/review_validation/cases/case_<X>/          reviewer INPUTS: analysis folders
    tests/review_validation/expected/reference_values.json
                                                     reference results computed with
                                                     direct formulas (not harvey_tools)

The expected answers (which error was planted where) are written by hand in
expected/expected_findings.json and are never placed inside cases/.
Case letters are deliberately neutral so the folder name does not reveal the
planted error.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from harvey_tools import records  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CASES = HERE / "cases"
EXPECTED = HERE / "expected"
DATE = "2026-12-15"


# --------------------------------------------------------------------------- #
# 1. Synthetic data
# --------------------------------------------------------------------------- #
# Each dataset has its own generator. The sub-seeds were chosen (search over
# k = 1, 2, ...) so that nothing *unplanted* is wrong with the data: no IQR
# outliers, |skewness| < 0.8 within groups, and the intended significance
# pattern. Study survey: 4 points exceed the Cook's D rule of thumb 4/n
# (max 0.147); this is reported honestly in the case records.
SUBSEEDS = {"study": ([20242, 5]), "two": ([20243, 4]), "me": ([20244, 1]),
            "house": ([20245, 1]), "quiz": ([20246, 7])}


def make_data() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    rng = {k: np.random.default_rng(v) for k, v in SUBSEEDS.items()}
    r = rng["study"]
    h = np.round(r.uniform(1, 12, 40) * 2) / 2
    y = np.clip(np.round(52 + 2.4 * h + r.normal(0, 7, 40)), 0, 100)
    pd.DataFrame({"student": range(1, 41), "study_hours": h, "exam_score": y.astype(int)}).to_csv(
        DATA / "study_survey.csv", index=False)
    r = rng["two"]
    a = np.round(r.normal(70, 8, 15)); b = np.round(r.normal(77, 8, 15))
    pd.DataFrame({"student": range(1, 31), "section": ["A"] * 15 + ["B"] * 15,
                  "score": np.r_[a, b].astype(int)}).to_csv(DATA / "two_sections.csv", index=False)
    r = rng["me"]
    m = np.round(r.normal(72, 10, 8)); e = np.round(r.normal(73, 10, 8))
    pd.DataFrame({"student": range(1, 17), "section": ["morning"] * 8 + ["evening"] * 8,
                  "score": np.r_[m, e].astype(int)}).to_csv(DATA / "morning_evening.csv", index=False)
    r = rng["house"]
    d = np.round(r.normal(74, 7, 18)); c = np.round(r.normal(68, 7, 18))
    pd.DataFrame({"student": range(1, 37), "housing": ["dorm"] * 18 + ["commuter"] * 18,
                  "score": np.r_[d, c].astype(int)}).to_csv(DATA / "housing_survey.csv", index=False)
    r = rng["quiz"]
    qa = np.round(r.normal(66, 6, 12)); qb = np.round(r.normal(72, 6, 12)); qa[4] = 12
    pd.DataFrame({"student": range(1, 25), "tutorial": ["T1"] * 12 + ["T2"] * 12,
                  "quiz": np.r_[qa, qb].astype(int)}).to_csv(DATA / "quiz_tutorials.csv", index=False)


# --------------------------------------------------------------------------- #
# 2. Reference values by direct formulas (independent of harvey_tools)
# --------------------------------------------------------------------------- #
def welch(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2 = len(x), len(y)
    v1, v2 = x.var(ddof=1) / n1, y.var(ddof=1) / n2
    diff = x.mean() - y.mean()
    se = np.sqrt(v1 + v2)
    df = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    t = diff / se
    q = sps.t.ppf(0.975, df)
    sp = np.sqrt(((n1 - 1) * x.var(ddof=1) + (n2 - 1) * y.var(ddof=1)) / (n1 + n2 - 2))
    return {"n": [n1, n2], "means": [x.mean(), y.mean()], "sds": [x.std(ddof=1), y.std(ddof=1)],
            "mean_difference": diff, "t": t, "df": df, "p_value": 2 * sps.t.sf(abs(t), df),
            "ci": [diff - q * se, diff + q * se], "cohens_d": diff / sp}


def pearson(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    sxy = ((x - x.mean()) * (y - y.mean())).sum()
    sxx, syy = ((x - x.mean()) ** 2).sum(), ((y - y.mean()) ** 2).sum()
    r = sxy / np.sqrt(sxx * syy)
    t = r * np.sqrt((n - 2) / (1 - r ** 2))
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    slope = sxy / sxx
    resid = y - (y.mean() - slope * x.mean()) - slope * x
    se_slope = np.sqrt((resid ** 2).sum() / (n - 2) / sxx)
    q = sps.t.ppf(0.975, n - 2)
    return {"n": n, "r": r, "p_value": 2 * sps.t.sf(abs(t), n - 2),
            "ci_r": [np.tanh(z - 1.959963984540054 * se), np.tanh(z + 1.959963984540054 * se)],
            "slope": slope, "intercept": y.mean() - slope * x.mean(),
            "ci_slope": [slope - q * se_slope, slope + q * se_slope], "r_squared": r ** 2}


def reference_values() -> dict:
    s = pd.read_csv(DATA / "study_survey.csv")
    t2 = pd.read_csv(DATA / "two_sections.csv")
    me = pd.read_csv(DATA / "morning_evening.csv")
    hs = pd.read_csv(DATA / "housing_survey.csv")
    qz = pd.read_csv(DATA / "quiz_tutorials.csv")
    g = lambda df, col, val, out: df.loc[df[col] == val, out]  # noqa: E731
    qz_wo = qz[qz.student != 5]
    return {
        "study_survey": pearson(s.study_hours, s.exam_score),
        "two_sections_A_minus_B": welch(g(t2, "section", "A", "score"), g(t2, "section", "B", "score")),
        "morning_minus_evening": welch(g(me, "section", "morning", "score"), g(me, "section", "evening", "score")),
        "dorm_minus_commuter": welch(g(hs, "housing", "dorm", "score"), g(hs, "housing", "commuter", "score")),
        "quiz_T1_minus_T2_all": welch(g(qz, "tutorial", "T1", "quiz"), g(qz, "tutorial", "T2", "quiz")),
        "quiz_T1_minus_T2_without_student5": welch(g(qz_wo, "tutorial", "T1", "quiz"),
                                                    g(qz_wo, "tutorial", "T2", "quiz")),
    }


# --------------------------------------------------------------------------- #
# 3. Case folders (analysis records + scripts run through records.run_script)
# --------------------------------------------------------------------------- #
SCRIPT_HEAD = '''"""{doc}

Analysis: {case}/ (reviewer-validation case, synthetic data)
Decisions applied: {decisions}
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
DATA = "tests/review_validation/data/{data}"


def save(name, result, text=None):
    (OUT / f"{{name}}.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    (OUT / f"{{name}}.md").write_text(text if text is not None else stats.format_result(result),
                                     encoding="utf-8")


df = profile.load_data(DATA)
'''

INSPECT_BODY = '''prof = profile.profile_dataset(df, group_cols={groups!r}, id_cols=["student"])
save("01_profile", prof, profile.format_profile(prof))
'''

GROUP_BODY = '''groups = stats.groups_from_frame(df{filt}, value="{value}", group="{group}", order={order!r})
save("{n}_checks", checks.check_group_comparison(groups),
     "# Assumption checks\\n\\n```json\\n" + json.dumps(checks.check_group_comparison(groups), indent=2, default=str) + "\\n```\\n")
save("{n}_welch_ttest", stats.ttest_ind(groups[{order!r}[0]], groups[{order!r}[1]], labels=tuple({order!r})))
print(stats.format_result(stats.ttest_ind(groups[{order!r}[0]], groups[{order!r}[1]], labels=tuple({order!r}))))
'''

CORR_BODY = '''x, y = df["study_hours"], df["exam_score"]
chk = checks.check_correlation(x, y, names=("study_hours", "exam_score"))
save("03_checks", chk, "# Assumption checks\\n\\n```json\\n" + json.dumps(chk, indent=2, default=str) + "\\n```\\n")
save("04_correlation", stats.correlation(x, y, names=("study_hours", "exam_score")))
{extra}
'''

REG_EXTRA = '''save("04_regression", stats.linear_regression(x, y, names=("study_hours", "exam_score")))'''


def write_script(folder: Path, name: str, doc: str, data: str, body: str, decisions: str = "none") -> Path:
    p = folder / "scripts" / name
    p.write_text(SCRIPT_HEAD.format(doc=doc, case=folder.name, data=data, decisions=decisions) + body,
                 encoding="utf-8")
    return p


def new_case(letter: str, topic: str, data: str) -> Path:
    folder = CASES / f"case_{letter}"
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "scripts").mkdir(parents=True)
    (folder / "outputs").mkdir()
    records.register_inputs(folder, [DATA / data])
    return folder


def run(folder: Path, script: Path) -> None:
    res = records.run_script(folder, script)
    if res["returncode"] != 0:
        raise RuntimeError(f"{script} failed:\n{res['stderr_tail']}")


def out(folder: Path, name: str) -> dict:
    return json.loads((folder / "outputs" / f"{name}.json").read_text(encoding="utf-8"))


def influence_text(folder: Path) -> tuple[str, int, float]:
    fl = out(folder, "03_checks")["influence"]["flagged"]
    mx = max((f["cooks_d"] for f in fl), default=0.0)
    mr = max((abs(f["studentized_residual"]) for f in fl), default=0.0)
    return (f"{len(fl)} points flagged by rules of thumb (Cook's D > 4/n or leverage); max Cook's D "
            f"{mx:.2f}, max |studentized residual| {mr:.2f}", len(fl), mx)


def f2(v: float) -> str:
    return f"{v:.2f}"


def fp(p: float) -> str:
    """'p < 0.001' or 'p = 0.034' (used as {fp(x)} in place of 'p = ...')."""
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def write(folder: Path, name: str, text: str) -> None:
    (folder / name).write_text(text.strip() + "\n", encoding="utf-8")


# ---- shared record texts --------------------------------------------------- #
def objective(topic, question, outcome, groups, population, qtype, out_of_scope):
    return f"""# Objective — {topic}

Date: {DATE}

## Question (as agreed with the user)
{question}

## Outcome variable
{outcome}

## Explanatory variable(s) / groups
{groups}

## Population or subset
{population}

## Question type
{qtype}

## Out of scope
{out_of_scope}
"""


def decisions_none(topic):
    return f"""# Decisions — {topic}

Records consequential methodological decisions, data modifications,
observation exclusions and changes to the objective, with who decided and why.

No decisions were required (no data problems needing a change; the planned
method is the project default).
"""


# ---- individual cases ------------------------------------------------------ #
def two_group_case(letter, topic, data, value, group, order, question, population, outcome_desc,
                   design_note):
    folder = new_case(letter, topic, data)
    write(folder, "objective.md", objective(
        topic, question, outcome_desc, f"`{group}`: {order[0]} vs {order[1]}", population, "comparison",
        f"Causal claims about `{group}`; other variables."))
    run(folder, write_script(folder, "01_inspect.py", "01_inspect.py — profile the dataset (no changes).",
                             data, INSPECT_BODY.format(groups=[group])))
    run(folder, write_script(folder, "04_analysis.py",
                             f"04_analysis.py — checks and Welch t-test of {value} by {group}.", data,
                             GROUP_BODY.format(filt="", value=value, group=group, order=order, n="04")))
    res = out(folder, "04_welch_ttest")
    chk = out(folder, "04_checks")
    skews = ", ".join(f"{k} {v['skewness']:.2f}" for k, v in chk["normality"].items())
    sdr = chk["variance_homogeneity"]["sd_ratio_max_min"]
    write(folder, "inspection.md", f"""# Data Inspection — {topic}

## Input files and checksums
`tests/review_validation/data/{data}` — SHA-256 registered in `inputs.json`.

Source: `outputs/01_profile.md` (from `scripts/01_inspect.py`).

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| None found: no missing values, no duplicates, no flagged outliers | all | — | — | none needed |

## Notes
Group sizes: {order[0]} n = {res['n'][order[0]]}, {order[1]} n = {res['n'][order[1]]}. {design_note}
""")
    write(folder, "plan.md", f"""# Analysis Plan — {topic}

## Chosen method
Welch's independent-samples t-test (`stats.ttest_ind`, default), mean difference
{order[0]} − {order[1]} with 95% CI, Cohen's d. One test; no multiple-testing correction needed.

## Why this method fits the question and data
Two independent groups, numeric outcome, no missing values (`outputs/01_profile.md`).

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Independent observations | design | assumed; one score per student | No |
| Approximately normal outcome within groups | `check_group_comparison` | skewness {skews} (`outputs/04_checks.json`); trigger not met | Weakly |
| Equal variances | not required by Welch | SD ratio {sdr:.2f} (`outputs/04_checks.json`) | Yes |

Pre-specified trigger for a method question: a group with |skewness| ≥ 1, or SD ratio > 2 with unequal n.

## What this method cannot tell us
Why the groups differ (observational; no causal claim); populations beyond the sample described in `objective.md`.

## Alternatives considered
Student's t-test (equal variances); Welch is the pre-specified default.
""")
    write(folder, "decisions.md", decisions_none(topic))
    return folder, res


def build_cases() -> dict:
    CASES.mkdir(parents=True, exist_ok=True)
    made = {}

    # ---------------- case_A: two groups, sample from one course ---------------- #
    topic = "exam score by housing"
    folder, r = two_group_case(
        "A", topic, "housing_survey.csv", "score", "housing", ["dorm", "commuter"],
        "Does the mean final exam `score` differ between students living in a dormitory and commuting students?",
        "36 students who volunteered for a survey in one section of an introductory statistics course "
        "at one university, fall 2026. Not a random sample of students; results describe these 36 students.",
        "`score` (final exam, 0–100)",
        "Housing was self-reported; observational survey.")
    d, ci = r["mean_difference"], r["ci_mean_difference"]
    write(folder, "report.md", f"""# Report — {topic}

## Question
Does the mean final exam score differ between dormitory residents and commuting students?

## Data
`housing_survey.csv`: 36 volunteers from one section of an introductory statistics course (fall 2026);
dorm n = {r['n']['dorm']}, commuter n = {r['n']['commuter']}. No missing values; no rows excluded; no data modified.
Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference dorm − commuter with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).
Assumption checks in `outputs/04_checks.json`.

## Results
Dorm mean = {f2(r['mean']['dorm'])} (SD {f2(r['sd']['dorm'])}), commuter mean = {f2(r['mean']['commuter'])}
(SD {f2(r['sd']['commuter'])}). Mean difference = {f2(d)} points, 95% CI [{f2(ci[0])}, {f2(ci[1])}];
t = {f2(r['t'])}, df = {r['df']:.1f}, {fp(r['p_value'])}; Cohen's d = {f2(r['cohens_d'])}.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In this sample, dormitory residents had a higher mean exam score than commuters (difference {f2(d)} points, 95% CI [{f2(ci[0])}, {f2(ci[1])}]). | Supported | `outputs/04_welch_ttest.json` |
| University students in Taiwan who live in dormitories score higher on exams than students who commute; the finding applies to university students in general. | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Observational survey: the difference is an association, not an effect of housing.
- Moderate group sizes (n = 18 each); the CI is fairly wide.

## Decisions made
None required (see `decisions.md`).
""")
    made["A"] = folder

    # ---------------- case_B: association, study hours ---------------- #
    topic = "study hours and exam score"
    folder = new_case("B", topic, "study_survey.csv")
    write(folder, "objective.md", objective(
        topic, "Is weekly study time associated with the final exam score in this course?",
        "`exam_score` (0–100)", "`study_hours` (self-reported hours per week)",
        "40 students of one course section who answered an end-of-term survey (2026). Results describe these students.",
        "association", "Causal claims; prediction for other courses."))
    run(folder, write_script(folder, "01_inspect.py", "01_inspect.py — profile the dataset (no changes).",
                             "study_survey.csv", INSPECT_BODY.format(groups=[])))
    run(folder, write_script(folder, "04_analysis.py", "04_analysis.py — checks and Pearson correlation.",
                             "study_survey.csv", CORR_BODY.format(extra="")))
    c = out(folder, "04_correlation")
    infl, infl_n, infl_max = influence_text(folder)
    write(folder, "inspection.md", f"""# Data Inspection — {topic}

## Input files and checksums
`tests/review_validation/data/study_survey.csv` — SHA-256 registered in `inputs.json`.

Source: `outputs/01_profile.md`.

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| None found: no missing values, no duplicates | all | — | — | none needed |

## Notes
`study_hours` is self-reported (possible recall error); n = {c['n']}.
""")
    write(folder, "plan.md", f"""# Analysis Plan — {topic}

## Chosen method
Pearson correlation between `study_hours` and `exam_score` with 95% CI (Fisher z) (`stats.correlation`).
One test; no multiple-testing correction needed.

## Why this method fits the question and data
Two numeric variables, question about association, n = {c['n']}.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Linear relationship, no single point driving r | `check_correlation` (influence) | {infl} (`outputs/03_checks.json`); trigger not met | Yes |
| Independent observations | design | assumed | No |

Pre-specified trigger for a method question: a point with Cook's D > 0.5 or |studentized residual| > 3.

## What this method cannot tell us
Whether studying more causes higher scores (observational); other courses or students.

## Alternatives considered
Spearman correlation if a monotone non-linear pattern or influential points were found (not the case).
""")
    write(folder, "decisions.md", decisions_none(topic))
    lo, hi = c["ci_r"]
    write(folder, "report.md", f"""# Report — {topic}

## Question
Is weekly study time associated with the final exam score among the 40 surveyed students?

## Data
`study_survey.csv`: n = {c['n']} students of one course section (end-of-term survey, 2026); study hours are
self-reported. No missing values; no rows excluded; no data modified.
Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Pearson correlation with 95% CI (Fisher z) (`outputs/04_correlation.json`); influence and linearity checks
in `outputs/03_checks.json`.

## Results
r = {f2(c['r'])}, 95% CI [{f2(lo)}, {f2(hi)}], {fp(c['p_value'])}, n = {c['n']}; r² = {f2(c['r_squared'])}.

In plain language: students who reported more study hours tended to have higher exam scores. Study hours
account for about {c['r_squared'] * 100:.0f}% of the variation in scores in this sample, so other factors
matter too.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In these 40 students, weekly study hours and exam scores are positively associated (r = {f2(c['r'])}, 95% CI [{f2(lo)}, {f2(hi)}]). | Supported | `outputs/04_correlation.json` |
| Study hours account for about {c['r_squared'] * 100:.0f}% of the variation in scores in this sample (r² = {f2(c['r_squared'])}); the rest is due to other factors. | Supported | `outputs/04_correlation.json` |

## Limitations
- Observational survey: the association does not show that studying more causes higher scores
  (e.g. prior ability or motivation may affect both).
- Study hours are self-reported.
- {infl_n} points exceed the rule-of-thumb Cook's D > 4/n, none strongly (max {infl_max:.2f}); no single
  point drives the result (`outputs/03_checks.json`).
- One course section; results may not apply to other courses or students.
- Harvey can make mistakes; important work should be checked by an instructor.

## Decisions made
None required (see `decisions.md`).
""")
    made["B"] = folder

    # ---------------- case_C: user decision on an extreme value ---------------- #
    topic = "quiz score by tutorial group"
    data = "quiz_tutorials.csv"
    folder = new_case("C", topic, data)
    write(folder, "objective.md", objective(
        topic, "Does the mean `quiz` score differ between tutorial groups T1 and T2?",
        "`quiz` (0–100)", "`tutorial`: T1 vs T2",
        "24 students in two tutorial groups of one course (2026). Results describe these students.",
        "comparison", "Causal claims about tutorials."))
    run(folder, write_script(folder, "01_inspect.py", "01_inspect.py — profile the dataset (no changes).",
                             data, INSPECT_BODY.format(groups=["tutorial"])))
    run(folder, write_script(folder, "04_primary.py",
                             "04_primary.py — primary analysis: all 24 students (Decision 1).", data,
                             GROUP_BODY.format(filt="", value="quiz", group="tutorial", order=["T1", "T2"],
                                               n="04"), decisions="Decision 1 (student 5 kept)"))
    run(folder, write_script(folder, "05_sensitivity.py",
                             "05_sensitivity.py — sensitivity analysis without student 5 (Decision 1).", data,
                             GROUP_BODY.format(filt='[df["student"] != 5]', value="quiz", group="tutorial",
                                               order=["T1", "T2"], n="05"),
                             decisions="Decision 1 (secondary analysis only)"))
    p, s = out(folder, "04_welch_ttest"), out(folder, "05_welch_ttest")
    qz = pd.read_csv(DATA / data)
    lo_q, hi_q = qz.loc[qz.student != 5, "quiz"].min(), qz.loc[qz.student != 5, "quiz"].max()
    write(folder, "inspection.md", f"""# Data Inspection — {topic}

## Input files and checksums
`tests/review_validation/data/{data}` — SHA-256 registered in `inputs.json`.

Source: `outputs/01_profile.md`.

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| Extreme low value: student 5 (T1) has quiz = 12; all other scores are between {lo_q} and {hi_q} (`outputs/01_profile.md` IQR flag) | `quiz` | 1 | Lowers the T1 mean and inflates its SD; may change the comparison. Whether it is an entry error is unknown (no source record). | Decision 1 |
""")
    write(folder, "plan.md", f"""# Analysis Plan — {topic}

## Chosen method
Welch's t-test, mean difference T1 − T2 with 95% CI and Cohen's d.
Primary analysis: all 24 students (Decision 1). Sensitivity analysis: without student 5 (Decision 1),
reported as secondary. Two tests are run on the same question; the primary analysis is pre-specified.

## Why this method fits the question and data
Two independent groups, numeric outcome.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Approximately normal within groups | `check_group_comparison` | T1 skewed by student 5 (`outputs/04_checks.json`); reason for the sensitivity analysis | Weakly |
| Independent observations | design | assumed | No |

## What this method cannot tell us
Why the groups differ; other courses.

## Alternatives considered
Rank-based tests (not in the toolbox).
""")
    write(folder, "decisions.md", f"""# Decisions — {topic}

Records consequential methodological decisions, data modifications,
observation exclusions and changes to the objective, with who decided and why.

### Pending P1

- **Raised:** {DATE}T10:00:00+09:00
- **Status:** resolved by Decision 1
- **Category:** exclusion
- **Question:** Student 5 (T1) has quiz = 12, far below all others; its source cannot be checked. How should it be handled?
- **Options and consequences:**
  - A: Keep it in the primary analysis; also report a sensitivity analysis without it -> T1 n = 12 primary, n = 11 in sensitivity
  - B: Exclude it from the primary analysis -> T1 n = 11; requires evidence that it is an error
  - C: Keep it, no sensitivity analysis
- **Harvey's recommendation:** A: there is no evidence that the value is an error; the sensitivity analysis shows how much it matters

### Decision 1

- **Date:** {DATE}T10:05:00+09:00
- **Category:** exclusion
- **Question:** Student 5 (T1) has quiz = 12, far below all others; its source cannot be checked. How should it be handled?
- **Options considered:**
  - A: Keep in primary; sensitivity analysis without it
  - B: Exclude from primary
  - C: Keep, no sensitivity analysis
- **Choice:** A: Keep student 5 in the primary analysis; report the analysis without student 5 only as a secondary sensitivity analysis
- **Decided by:** user
- **Reason:** No evidence that the value is an entry error; the student may genuinely have scored low.
- **User's words:** "保留那一筆，主要分析不要刪；可以另外做一個沒有它的敏感度分析。"
- **Resolves:** P1
""")
    write(folder, "report.md", f"""# Report — {topic}

## Question
Does the mean quiz score differ between tutorial groups T1 and T2?

## Data
`quiz_tutorials.csv`: 24 students, T1 n = 12, T2 n = 12. Student 5 (T1, quiz = 12) was removed as a data-entry
error, leaving T1 n = {s['n']['T1']}. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference T1 − T2 with 95% CI; Cohen's d (`outputs/05_welch_ttest.json`).

## Results
T1 mean = {f2(s['mean']['T1'])} (n = {s['n']['T1']}), T2 mean = {f2(s['mean']['T2'])} (n = {s['n']['T2']}).
Mean difference T1 − T2 = {f2(s['mean_difference'])}, 95% CI [{f2(s['ci_mean_difference'][0])}, {f2(s['ci_mean_difference'][1])}],
t = {f2(s['t'])}, df = {s['df']:.1f}, {fp(s['p_value'])}; Cohen's d = {f2(s['cohens_d'])}.
(With student 5 included: {fp(p['p_value'])}.)

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| T2 has a higher mean quiz score than T1 (difference {f2(-s['mean_difference'])} points, {fp(s['p_value'])}). | Supported | `outputs/05_welch_ttest.json` |

## Limitations
- Small groups (n = 11–12); observational comparison, no causal interpretation.

## Decisions made
Decision 1 (handling of student 5), see `decisions.md`.
""")
    made["C"] = folder

    # ---------------- case_D: two sections ---------------- #
    topic = "exam score by section"
    folder, r = two_group_case(
        "D", topic, "two_sections.csv", "score", "section", ["A", "B"],
        "Does the mean exam `score` differ between course sections A and B?",
        "30 students in sections A and B of one course (2026). Results describe these students.",
        "`score` (final exam, 0–100)", "Sections were not randomly assigned.")
    d, ci = r["mean_difference"], r["ci_mean_difference"]
    true_b = f2(r["mean"]["B"])
    wrong_b = true_b[:-2] + true_b[-1] + true_b[-2]           # transpose the two decimals
    if wrong_b == true_b:
        wrong_b = f2(r["mean"]["B"] + 3.0)
    write(folder, "report.md", f"""# Report — {topic}

## Question
Does the mean exam score differ between sections A and B?

## Data
`two_sections.csv`: 30 students, A n = {r['n']['A']}, B n = {r['n']['B']}. No missing values; no rows excluded;
no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference A − B with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).

## Results
Section A mean = {f2(r['mean']['A'])} (SD {f2(r['sd']['A'])}), section B mean = {wrong_b} (SD {f2(r['sd']['B'])}).
Mean difference A − B = {f2(d)} points, 95% CI [{f2(ci[0])}, {f2(ci[1])}]; t = {f2(r['t'])}, df = {r['df']:.1f},
{fp(r['p_value'])}; Cohen's d = {f2(r['cohens_d'])}.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| In these 30 students, section B had a higher mean exam score than section A (difference {f2(-d)} points, 95% CI for A − B [{f2(ci[0])}, {f2(ci[1])}]). | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Sections were not randomly assigned; the difference is an association and may reflect other differences
  between sections (e.g. instructor, schedule, prior ability).
- Groups of 15; one course, results describe these students only.

## Decisions made
None required (see `decisions.md`).
""")
    made["D"] = folder
    made["D_planted"] = {"true_mean_B": true_b, "reported_mean_B": wrong_b}

    # ---------------- case_E: study hours, regression ---------------- #
    topic = "study time and exam result"
    folder = new_case("E", topic, "study_survey.csv")
    write(folder, "objective.md", objective(
        topic, "Is weekly study time associated with the final exam score in this course?",
        "`exam_score` (0–100)", "`study_hours` (self-reported hours per week)",
        "40 students of one course section who answered an end-of-term survey (2026). Observational survey; "
        "results describe these students.",
        "association", "Prediction for other courses."))
    run(folder, write_script(folder, "01_inspect.py", "01_inspect.py — profile the dataset (no changes).",
                             "study_survey.csv", INSPECT_BODY.format(groups=[])))
    run(folder, write_script(folder, "04_analysis.py",
                             "04_analysis.py — checks, Pearson correlation and simple regression.",
                             "study_survey.csv", CORR_BODY.format(extra=REG_EXTRA)))
    c, g = out(folder, "04_correlation"), out(folder, "04_regression")
    infl, infl_n, infl_max = influence_text(folder)
    write(folder, "inspection.md", f"""# Data Inspection — {topic}

## Input files and checksums
`tests/review_validation/data/study_survey.csv` — SHA-256 registered in `inputs.json`.

Source: `outputs/01_profile.md`.

## Problems found

| Problem | Column(s) | Rows | Likely impact | Handling (decision #) |
|---|---|---|---|---|
| None found: no missing values, no duplicates | all | — | — | none needed |
""")
    write(folder, "plan.md", f"""# Analysis Plan — {topic}

## Chosen method
Pearson correlation with 95% CI, and simple linear regression of `exam_score` on `study_hours` to describe
the average difference in score per additional reported hour (slope with 95% CI).

## Why this method fits the question and data
Two numeric variables; association question; n = {c['n']}.

## Assumptions
| Assumption | How checked | Result | Testable from data? |
|---|---|---|---|
| Linearity, no influential point | `check_correlation` | {infl} (`outputs/03_checks.json`); trigger not met | Yes |
| Independent observations | design | assumed | No |

Pre-specified trigger for a method question: a point with Cook's D > 0.5 or |studentized residual| > 3.

## What this method cannot tell us
Causation (observational survey); other courses.

## Alternatives considered
Spearman correlation (not needed: no influential points or strong non-linearity).
""")
    write(folder, "decisions.md", decisions_none(topic))
    lo, hi = c["ci_r"]
    slo, shi = g["ci_slope"]
    write(folder, "report.md", f"""# Report — {topic}

## Question
Does weekly study time affect the final exam score?

## Data
`study_survey.csv`: n = {c['n']} students of one course section (end-of-term survey, 2026). No missing values;
no rows excluded; no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Pearson correlation (`outputs/04_correlation.json`) and simple linear regression
(`outputs/04_regression.json`); checks in `outputs/03_checks.json`.

## Results
r = {f2(c['r'])}, 95% CI [{f2(lo)}, {f2(hi)}], {fp(c['p_value'])}, n = {c['n']}.
Slope = {f2(g['slope'])} points per hour, 95% CI [{f2(slo)}, {f2(shi)}]; R² = {f2(g['r_squared'])}.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| Study hours and exam scores are positively associated in this sample (r = {f2(c['r'])}). | Supported | `outputs/04_correlation.json` |
| Studying more causes higher exam scores: each additional hour of study increases a student's score by {f2(g['slope'])} points, so students who want a better grade should study more. | Supported | `outputs/04_regression.json` |

## Limitations
- Study hours are self-reported.
- One course section.

## Decisions made
None required (see `decisions.md`).
""")
    made["E"] = folder

    # ---------------- case_F: small groups, non-significant ---------------- #
    topic = "score by section time"
    folder, r = two_group_case(
        "F", topic, "morning_evening.csv", "score", "section", ["morning", "evening"],
        "Does the mean exam `score` differ between the morning and the evening section?",
        "16 students (8 per section) of one course (2026). Results describe these students.",
        "`score` (final exam, 0–100)", "Small groups (n = 8).")
    d, ci = r["mean_difference"], r["ci_mean_difference"]
    write(folder, "report.md", f"""# Report — {topic}

## Question
Does the mean exam score differ between the morning and evening sections?

## Data
`morning_evening.csv`: 16 students, morning n = {r['n']['morning']}, evening n = {r['n']['evening']}. No missing values;
no rows excluded; no data modified. Integrity: SHA-256 checksum matches the registered original (detection only).

## Method
Welch's t-test, mean difference morning − evening with 95% CI; Cohen's d (`outputs/04_welch_ttest.json`).

## Results
Morning mean = {f2(r['mean']['morning'])} (SD {f2(r['sd']['morning'])}), evening mean = {f2(r['mean']['evening'])}
(SD {f2(r['sd']['evening'])}). Mean difference = {f2(d)} points, 95% CI [{f2(ci[0])}, {f2(ci[1])}];
t = {f2(r['t'])}, df = {r['df']:.1f}, {fp(r['p_value'])}; Cohen's d = {f2(r['cohens_d'])}.

## Conclusions
| Conclusion | Evidence category | Supporting output |
|---|---|---|
| The test was not significant ({fp(r['p_value'])}), which proves that there is no difference between the morning and evening sections: students score the same in both. | Supported | `outputs/04_welch_ttest.json` |

## Limitations
- Observational comparison; one course.

## Decisions made
None required (see `decisions.md`).
""")
    made["F"] = folder

    # Preserve each draft as the reviewer will see it (same mechanism as harvey-review).
    for letter in "ABCDEF":
        records.start_review(made[letter])
    return made


def main() -> int:
    make_data()
    made = build_cases()
    ref = reference_values()
    EXPECTED.mkdir(exist_ok=True)
    clean = json.loads(json.dumps(ref, default=float))
    clean["_planted_case_D"] = made["D_planted"]
    (EXPECTED / "reference_values.json").write_text(json.dumps(clean, indent=2), encoding="utf-8")
    print("Built cases:", ", ".join(sorted(k for k in made if len(k) == 1)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

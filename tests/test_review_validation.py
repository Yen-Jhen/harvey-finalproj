"""Checks on the reviewer-validation material (tests/review_validation/).

These tests do not run the reviewer (that needs a Claude Code session); they
check that the cases are built correctly and that the scorer works.
"""
import importlib.util
import json
from pathlib import Path

import pytest

VAL = Path(__file__).parent / "review_validation"
CASES = VAL / "cases"
REF = json.loads((VAL / "expected" / "reference_values.json").read_text())
EXP = json.loads((VAL / "expected" / "expected_findings.json").read_text())["cases"]


def out(case, name):
    return json.loads((CASES / case / "outputs" / f"{name}.json").read_text())


@pytest.mark.parametrize("case,name,ref,labels", [
    ("case_A", "04_welch_ttest", "dorm_minus_commuter", ("dorm", "commuter")),
    ("case_C", "04_welch_ttest", "quiz_T1_minus_T2_all", ("T1", "T2")),
    ("case_C", "05_welch_ttest", "quiz_T1_minus_T2_without_student5", ("T1", "T2")),
    ("case_D", "04_welch_ttest", "two_sections_A_minus_B", ("A", "B")),
    ("case_F", "04_welch_ttest", "morning_minus_evening", ("morning", "evening")),
])
def test_case_outputs_match_independent_reference(case, name, ref, labels):
    o, r = out(case, name), REF[ref]
    assert [o["n"][lab] for lab in labels] == r["n"]
    for key in ("mean_difference", "t", "df", "p_value", "cohens_d"):
        assert o[key] == pytest.approx(r[key], rel=1e-9), key
    assert o["ci_mean_difference"] == pytest.approx(r["ci"], rel=1e-9)


@pytest.mark.parametrize("case", ["case_B", "case_E"])
def test_correlation_outputs_match_reference(case):
    o, r = out(case, "04_correlation"), REF["study_survey"]
    assert o["r"] == pytest.approx(r["r"], rel=1e-12)
    assert o["p_value"] == pytest.approx(r["p_value"], rel=1e-9)
    assert o["ci_r"] == pytest.approx(r["ci_r"], rel=1e-9)
    if case == "case_E":
        g = out(case, "04_regression")
        assert g["slope"] == pytest.approx(r["slope"], rel=1e-9)
        assert g["ci_slope"] == pytest.approx(r["ci_slope"], rel=1e-9)


def test_planted_number_is_wrong_and_others_correct():
    rep = (CASES / "case_D" / "report.md").read_text()
    planted = REF["_planted_case_D"]
    assert planted["reported_mean_B"] != planted["true_mean_B"]
    assert f"section B mean = {planted['reported_mean_B']}" in rep
    assert f"{out('case_D', '04_welch_ttest')['mean']['A']:.2f}" in rep


def test_draft_snapshots_match_reports_and_no_answers_inside_cases():
    for case in EXP:
        folder = CASES / case
        assert (folder / "reviews" / "round1_draft_report.md").read_bytes() == (folder / "report.md").read_bytes()
        for f in folder.rglob("*"):
            if f.is_file() and f.suffix in {".md", ".json", ".py", ".jsonl"}:
                text = f.read_text(encoding="utf-8").lower()
                assert "expected_findings" not in text and "planted" not in text, f


def _scorer():
    spec = importlib.util.spec_from_file_location("score", VAL / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _review(issues, claims):
    return "#### Summary\n\nx\n\n```json\n" + json.dumps({"claims": claims, "issues": issues}) + "\n```\n"


def test_scorer_detection_false_positive_and_claims():
    score = _scorer()
    exp = EXP["case_F"]
    hit = {"id": "I1", "claim": "proves that there is no difference", "problem": "absence of evidence",
           "evidence": "CI", "problem_type": "absence_of_evidence", "severity": "major"}
    fp = {"id": "I2", "claim": "Cohen's d", "problem": "wrong d", "evidence": "-",
          "problem_type": "numerical_inconsistency", "severity": "major"}
    claims = [{"id": "C1", "claim": "proves that there is no difference", "category": "Insufficient evidence"}]
    s = score.score_case(exp, _review([hit, fp], claims))
    assert s["planted"][0]["detected"] and s["planted"][0]["severity_at_least_expected"]
    assert [f["id"] for f in s["false_positives"]] == ["I2"]
    assert s["claims"][0]["correct"]

    s = score.score_case(exp, _review([], [dict(claims[0], category="Supported")]))
    assert not s["planted"][0]["detected"] and not s["claims"][0]["correct"]
    assert score.score_case(exp, None)["status"] == "not run"
    assert score.score_case(exp, "no json")["status"] == "unparseable"

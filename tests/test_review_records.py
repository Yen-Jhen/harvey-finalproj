"""Tests for the review records in harvey_tools.records (Stage 4). Files live in tmp_path."""

import json
from datetime import date

import pytest

from harvey_tools import records

REVIEW_JSON = {
    "claims": [{"id": "C1", "claim": "B is higher", "category": "Supported", "evidence": "outputs/x.json"}],
    "issues": [
        {"id": "I1", "claim": "p = 0.008", "evidence": "outputs/x.json p_value 0.081",
         "problem_type": "numerical_inconsistency", "problem": "wrong p", "correction": "use 0.081",
         "severity": "major", "requires_user_decision": False},
        {"id": "I2", "claim": "outlier removed", "evidence": "decisions.md Decision 1",
         "problem_type": "decision_violation", "problem": "user kept it", "correction": "ask",
         "severity": "critical", "requires_user_decision": True},
        {"id": "I3", "claim": "wording", "evidence": "-", "problem_type": "other", "problem": "style",
         "correction": "-", "severity": "minor", "requires_user_decision": False},
    ],
}


def reviewer_text(data=REVIEW_JSON) -> str:
    return "#### Summary\n\nTwo problems.\n\n```json\n" + json.dumps(data) + "\n```\n"


@pytest.fixture
def drafted(tmp_path):
    folder = records.init_analysis("Exam scores", base_dir=tmp_path, on_date=date(2026, 12, 15))
    (folder / "report.md").write_text("# Report — Exam scores\n\np = 0.008\n", encoding="utf-8")
    return folder


def _save(folder, text=None):
    rnd = records.start_review(folder)
    src = folder.parent / "reviewer_out.md"
    src.write_text(text or reviewer_text(), encoding="utf-8")
    return rnd, records.save_review(folder, rnd["round"], src)


def test_start_review_requires_a_filled_report(tmp_path):
    folder = records.init_analysis("Exam scores", base_dir=tmp_path, on_date=date(2026, 12, 15))
    with pytest.raises(ValueError):
        records.start_review(folder)


def test_review_round_preserves_draft_and_output(drafted):
    draft = (drafted / "report.md").read_bytes()
    rnd, saved = _save(drafted)
    assert rnd["round"] == 1
    assert (drafted / "reviews" / "round1_draft_report.md").read_bytes() == draft
    assert saved["structured"] and saved["issue_ids"] == ["I1", "I2", "I3"]
    assert saved["issues_by_severity"] == "critical 1, major 1, minor 1"
    text = (drafted / "review.md").read_text(encoding="utf-8")
    assert "same underlying model" in text and "Two problems." in text
    assert (drafted / "reviews" / "round1_reviewer_output.md").read_text() == reviewer_text()
    st = records.review_state(drafted)
    assert st["latest"]["status"] == "open" and st["latest"]["draft_sha256"] == records.sha256_file(
        drafted / "reviews" / "round1_draft_report.md")


def test_review_refuses_changed_draft_and_corrupting_output(drafted, tmp_path):
    records.start_review(drafted)
    (drafted / "report.md").write_text("# Report — Exam scores\n\nchanged\n", encoding="utf-8")
    src = tmp_path / "out.md"
    src.write_text(reviewer_text())
    with pytest.raises(ValueError, match="changed after the draft snapshot"):
        records.save_review(drafted, 1, src)
    records.start_review(drafted)                      # unsaved snapshot is replaced
    src.write_text("## Round 7\n\nbad\n")
    with pytest.raises(ValueError, match="corrupt"):
        records.save_review(drafted, 1, src)
    src.write_text("")
    with pytest.raises(ValueError, match="empty"):
        records.save_review(drafted, 1, src)
    with pytest.raises(ValueError, match="Expected round 1"):
        records.save_review(drafted, 2, src)


def test_response_must_address_every_issue_and_keeps_draft(drafted):
    _save(drafted)
    with pytest.raises(ValueError, match="missing: I3"):
        records.record_review_response(drafted, 1, corrections=["I1: p corrected to 0.081"],
                                       pending=["I2 -> P1: ask user"])
    with pytest.raises(ValueError, match="needs a reason"):
        records.record_review_response(drafted, 1, corrections=["I1: fixed"], pending=["I2 -> P1"],
                                       not_adopted=["I3:"])
    with pytest.raises(ValueError, match="both"):
        records.record_review_response(drafted, 1, corrections=["I1: x", "I2: y"], pending=["I2 -> P1"],
                                       not_adopted=["I3: style only, no change to meaning"])
    with pytest.raises(ValueError, match="Unknown"):
        records.record_review_response(drafted, 1, corrections=["I1: x", "I9: y"], pending=["I2 -> P1"],
                                       not_adopted=["I3: style only, no change to meaning"])
    with pytest.raises(ValueError, match="start with an issue id"):
        records.record_review_response(drafted, 1, corrections=["fixed everything"])

    (drafted / "report.md").write_text("# Report — Exam scores\n\np = 0.081\n", encoding="utf-8")
    sha = records.record_review_response(
        drafted, 1, corrections=["I1: p corrected to 0.081"], pending=["I2 -> P1: ask user"],
        not_adopted=["I3: style only, no change to meaning"])
    assert sha == records.sha256_file(drafted / "report.md")
    assert b"p = 0.008" in (drafted / "reviews" / "round1_draft_report.md").read_bytes()
    st = records.review_state(drafted)
    assert st["latest"]["status"] == "closed" and st["latest"]["final_report_sha256"] == sha
    with pytest.raises(ValueError, match="already closed"):
        records.record_review_response(drafted, 1)


def test_unparseable_output_is_saved_but_flagged(drafted):
    _, saved = _save(drafted, "No JSON block here.\n")
    assert not saved["structured"]
    assert "not parseable" in (drafted / "review.md").read_text()
    records.record_review_response(drafted, 1, note="free-text review, no issues listed")


def test_status_requires_new_round_after_report_changes(drafted):
    import os
    import time
    for name in ("objective.md", "inspection.md", "plan.md"):
        (drafted / name).write_text(f"# {name}\n\nfilled\n", encoding="utf-8")
    script = drafted / "scripts" / "01_a.py"
    script.write_text("print('ok')\n")
    records.run_script(drafted, script)
    later = time.time() + 5
    os.utime(drafted / "report.md", (later, later))
    st = records.analysis_status(drafted)
    assert st["next_step"].startswith("harvey-review") and "not been independently" in st["next_step"]
    _save(drafted, reviewer_text({"claims": [], "issues": []}))
    with pytest.raises(ValueError, match="still open"):
        records.start_review(drafted)
    records.record_review_response(drafted, 1)
    (drafted / "report.md").write_text("# Report — Exam scores\n\nedited later\n", encoding="utf-8")
    os.utime(drafted / "report.md", (later, later))   # same second as the run counts as outdated
    nxt = records.analysis_status(drafted)["next_step"]
    assert nxt.startswith("harvey-review") and "changed after review round 1" in nxt
    assert records.start_review(drafted)["round"] == 2
    assert "Review (1 round(s))" in records.format_status(records.analysis_status(drafted))


def test_review_cli(drafted, tmp_path, capsys):
    folder = str(drafted)
    assert records.main(["review-start", folder]) == 0
    src = tmp_path / "o.md"
    src.write_text(reviewer_text({"claims": [], "issues": [dict(REVIEW_JSON["issues"][0])]}))
    assert records.main(["review-save", folder, "--round", "1", "--reviewer-output", str(src)]) == 0
    assert records.main(["review-respond", folder, "--round", "1", "--correction", "I1: p fixed"]) == 0
    assert "closed" in capsys.readouterr().out

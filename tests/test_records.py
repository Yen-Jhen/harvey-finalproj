"""Tests for harvey_tools.records. All file activity happens in pytest's tmp_path."""

import json
import os
import platform
import time
from datetime import date

import pytest

from harvey_tools import records

ABC_SHA256 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # FIPS 180-2 test vector


@pytest.fixture
def folder(tmp_path):
    return records.init_analysis("Exam scores by gender!", base_dir=tmp_path, on_date=date(2026, 12, 15))


@pytest.fixture
def dataset(tmp_path):
    p = tmp_path / "raw.csv"
    p.write_text("x,y\n1,2\n3,4\n")
    return p


def test_init_creates_structure(folder, tmp_path):
    assert folder == tmp_path / "2026-12-15_exam-scores-by-gender"
    for name in records.RECORD_FILES:
        assert (folder / name).is_file()
    assert (folder / "scripts").is_dir() and (folder / "outputs").is_dir()
    assert "Exam scores by gender!" in (folder / "objective.md").read_text()


def test_init_never_overwrites(folder, tmp_path):
    (folder / "objective.md").write_text("user notes")
    again = records.init_analysis("Exam scores by gender!", base_dir=tmp_path, on_date=date(2026, 12, 15))
    assert again == folder and (folder / "objective.md").read_text() == "user notes"


def test_init_rejects_empty_slug(tmp_path):
    with pytest.raises(ValueError):
        records.init_analysis("考試成績", base_dir=tmp_path)


def test_sha256_known_vector(tmp_path):
    p = tmp_path / "abc.txt"
    p.write_bytes(b"abc")
    assert records.sha256_file(p) == ABC_SHA256


def test_verify_detects_unchanged_modified_missing(folder, dataset):
    records.register_inputs(folder, [dataset])
    assert records.verify_inputs(folder)["all_unchanged"] is True

    dataset.write_text("x,y\n1,2\n3,5\n")                 # one value changed
    res = records.verify_inputs(folder)
    assert res["all_unchanged"] is False and res["files"][0]["status"] == "modified"

    dataset.unlink()
    assert records.verify_inputs(folder)["files"][0]["status"] == "missing"


def test_register_is_idempotent_but_refuses_changed_baseline(folder, dataset):
    records.register_inputs(folder, [dataset])
    records.register_inputs(folder, [dataset])
    assert len(json.loads((folder / "inputs.json").read_text())) == 1
    dataset.write_text("changed")
    with pytest.raises(records.IntegrityError):
        records.register_inputs(folder, [dataset])


def test_verify_without_registration(folder):
    assert records.verify_inputs(folder)["all_unchanged"] is None


def test_register_failure_cases(folder, tmp_path):
    with pytest.raises(FileNotFoundError):
        records.register_inputs(folder, [tmp_path / "missing.csv"])
    with pytest.raises(FileNotFoundError):
        records.register_inputs(tmp_path / "no_folder", [])


def test_decisions_are_numbered_and_validated(folder):
    records.record_decision(folder, "Handle 2 missing ages?", ["drop rows", "keep, report"],
                            "keep, report", "Only 2 of 10; analysis does not use age.",
                            category="exclusion")
    records.record_decision(folder, "Test choice", ["Student", "Welch"], "Welch",
                            "Unequal SDs and group sizes.")
    text = (folder / "decisions.md").read_text()
    assert "### Decision 1" in text and "### Decision 2" in text
    assert "**Category:** exclusion" in text and "**Decided by:** user" in text
    with pytest.raises(ValueError):
        records.record_decision(folder, "Q", ["a"], "  ", "reason")
    with pytest.raises(ValueError):
        records.record_decision(folder, "Q", ["a"], "a", "reason", category="other")


def test_environment_record(folder):
    info = records.record_environment(folder)
    assert info["python"] == platform.python_version()
    assert info["all_requirements_match"] is True
    assert {"numpy", "pandas", "scipy", "statsmodels"} <= set(info["requirements"])
    assert json.loads((folder / "environment.json").read_text())["python"] == info["python"]


def test_run_script_logs_success_failure_and_input_change(folder, dataset):
    records.register_inputs(folder, [dataset])
    ok = folder / "scripts" / "01_ok.py"
    ok.write_text("print('hello from script')\n")
    fail = folder / "scripts" / "02_fail.py"
    fail.write_text("raise SystemExit(1)\n")
    tamper = folder / "scripts" / "03_tamper.py"
    tamper.write_text(f"open({str(dataset)!r}, 'a').write('9,9\\n')\n")

    e1 = records.run_script(folder, ok)
    assert e1["returncode"] == 0 and "hello from script" in e1["stdout_tail"]
    assert e1["inputs_unchanged_before"] is True and e1["inputs_unchanged_after"] is True
    assert len(e1["script_sha256"]) == 64

    assert records.run_script(folder, fail)["returncode"] == 1

    e3 = records.run_script(folder, tamper)
    assert e3["inputs_unchanged_before"] is True and e3["inputs_unchanged_after"] is False

    lines = (folder / "executions.jsonl").read_text().strip().splitlines()
    assert len(lines) == 3 and all("logged_at" in json.loads(l) for l in lines)

    with pytest.raises(FileNotFoundError):
        records.run_script(folder, folder / "scripts" / "nope.py")


# --------------------------------------------------------------------------- #
# Pending decisions, status and resuming (Stage 3)
# --------------------------------------------------------------------------- #
def test_pending_decision_is_recorded_without_a_choice(folder):
    pid = records.record_pending(folder, "Merge 'F' into 'Female'?",
                                 ["merge: 'F' counted as Female", "keep 'F' separate",
                                  "exclude the 'F' row"],
                                 "Ask the data owner; do not merge silently.",
                                 category="data modification")
    assert pid == "P1"
    text = (folder / "decisions.md").read_text()
    assert "### Pending P1" in text and "awaiting user decision" in text
    assert "**Choice:**" not in text and "### Decision" not in text
    open_items = records.pending_decisions(folder)
    assert [p["id"] for p in open_items] == ["P1"]
    assert open_items[0]["category"] == "data modification"
    assert records.record_pending(folder, "Second?", ["a", "b"], "a") == "P2"


def test_pending_decision_validation(folder):
    with pytest.raises(ValueError):
        records.record_pending(folder, "Q?", ["only one"], "rec")
    with pytest.raises(ValueError):
        records.record_pending(folder, "  ", ["a", "b"], "rec")
    with pytest.raises(ValueError):
        records.record_pending(folder, "Q?", ["a", "b"], "rec", category="other")


def test_decision_resolves_pending_and_keeps_user_words(folder):
    records.record_pending(folder, "Exclude 2 incomplete rows?", ["exclude", "stop"], "exclude",
                           category="exclusion")
    records.record_pending(folder, "Welch or Student?", ["Welch", "Student"], "Welch")
    entry = records.record_decision(folder, "Exclude 2 incomplete rows?", ["exclude", "stop"],
                                    "exclude", "Only 2 of 10 rows.", category="exclusion",
                                    resolves="P1", user_quote="OK, exclude them")
    assert 'User\'s words:** "OK, exclude them"' in entry and "Resolves:** P1" in entry
    assert [p["id"] for p in records.pending_decisions(folder)] == ["P2"]
    closed = {p["id"]: p for p in records.pending_decisions(folder, open_only=False)}
    assert closed["P1"]["status"] == "resolved by Decision 1"
    # Cannot resolve twice, nor an unknown id; failed calls write nothing.
    before = (folder / "decisions.md").read_text()
    with pytest.raises(ValueError):
        records.record_decision(folder, "Q", [], "x", "r", resolves="P1")
    with pytest.raises(ValueError):
        records.record_decision(folder, "Q", [], "x", "r", resolves="P9")
    assert (folder / "decisions.md").read_text() == before


def test_status_follows_the_workflow(folder, dataset):
    st = records.analysis_status(folder)
    assert not any(st["records_filled"].values())
    assert st["next_step"].startswith("harvey-start")

    (folder / "objective.md").write_text((folder / "objective.md").read_text() + "\nCompare x.\n")
    assert records.analysis_status(folder)["next_step"].startswith("harvey-inspect")

    records.record_pending(folder, "Exclude?", ["yes", "no"], "no", category="exclusion")
    assert "P1" in records.analysis_status(folder)["next_step"]
    records.record_decision(folder, "Exclude?", ["yes", "no"], "no", "keep", resolves="P1",
                            category="exclusion", user_quote="no")

    (folder / "inspection.md").write_text("# Data Inspection\n\nNo problems.\n")
    assert records.analysis_status(folder)["next_step"].startswith("harvey-plan")
    (folder / "plan.md").write_text("# Plan\n\nWelch t-test.\n")
    assert records.analysis_status(folder)["next_step"].startswith("harvey-run")

    records.register_inputs(folder, [dataset])
    script = folder / "scripts" / "01_a.py"
    script.write_text("print('ok')\n")
    st = records.analysis_status(folder)
    assert st["never_run_scripts"] == [records._display_path(script)]
    records.run_script(folder, script)
    st = records.analysis_status(folder)
    assert st["next_step"].startswith("harvey-report") and st["inputs_unchanged"] is True

    report = folder / "report.md"
    report.write_text("# Report\n\nDone.\n")
    now = time.time()
    os.utime(report, (now + 5, now + 5))          # report clearly newer than the run
    st = records.analysis_status(folder)
    # Stage 4: a drafted report needs an independent review round before it is complete.
    assert st["next_step"].startswith("harvey-review")
    rnd = records.start_review(folder)
    out = folder / "reviews" / "round1_reviewer_output.md"
    out.write_text('Review.\n\n```json\n{"claims": [], "issues": []}\n```\n')
    records.save_review(folder, rnd["round"], out)
    assert "round 1 is open" in records.analysis_status(folder)["next_step"]
    records.record_review_response(folder, 1)
    os.utime(report, (now + 5, now + 5))
    st = records.analysis_status(folder)
    assert st["next_step"].startswith("Analysis complete")

    script.write_text("print('changed')\n")
    os.utime(report, (now - 10, now - 10))        # report clearly older than the next run
    st = records.analysis_status(folder)
    assert st["changed_scripts"] and st["next_step"].startswith("harvey-run")
    records.run_script(folder, script)
    st = records.analysis_status(folder)
    assert st["report_outdated"] and st["next_step"].startswith("harvey-report")

    dataset.write_text("x,y\n9,9\n")
    assert records.analysis_status(folder)["next_step"].startswith("STOP")


def test_list_analyses_and_status_text(folder, tmp_path):
    (tmp_path / "not-an-analysis").mkdir()
    items = records.list_analyses(tmp_path)
    assert [i["folder"].endswith("2026-12-15_exam-scores-by-gender") for i in items] == [True]
    text = records.format_status(records.analysis_status(folder))
    assert "Next step" in text and "objective.md: template only" in text
    with pytest.raises(FileNotFoundError):
        records.analysis_status(tmp_path / "missing")

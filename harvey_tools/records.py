"""Reproducibility records for an analysis folder.

An analysis folder ``analyses/YYYY-MM-DD_topic/`` holds:

    objective.md  inspection.md  plan.md  decisions.md  report.md
    review.md          independent review rounds (after the draft report)
    scripts/      outputs/      reviews/ (preserved drafts, reviewer outputs)
    inputs.json        SHA-256 checksums of the input datasets (baseline)
    executions.jsonl   one line per script run
    environment.json   Python version and package versions

Integrity verification vs protection
------------------------------------
``verify_inputs`` *detects* whether a registered input file has changed since
it was registered. It does not prevent changes and cannot restore a file.

Command line
------------
    .venv/bin/python -m harvey_tools.records init "exam scores by gender"
    .venv/bin/python -m harvey_tools.records register analyses/<dir> data/raw/file.csv
    .venv/bin/python -m harvey_tools.records verify analyses/<dir>
    .venv/bin/python -m harvey_tools.records env analyses/<dir>
    .venv/bin/python -m harvey_tools.records run analyses/<dir> analyses/<dir>/scripts/01_load.py
    .venv/bin/python -m harvey_tools.records hash data/raw/file.csv
    .venv/bin/python -m harvey_tools.records list
    .venv/bin/python -m harvey_tools.records status analyses/<dir>
    .venv/bin/python -m harvey_tools.records pending analyses/<dir> --question ... --option ... --recommendation ...
    .venv/bin/python -m harvey_tools.records decide analyses/<dir> --question ... --choice ... --reason ... --user-quote ...
    .venv/bin/python -m harvey_tools.records review-start analyses/<dir>
    .venv/bin/python -m harvey_tools.records review-save analyses/<dir> --round 1 --reviewer-output <file>
    .venv/bin/python -m harvey_tools.records review-respond analyses/<dir> --round 1 --correction "I1: ..." ...

Resuming an analysis
--------------------
``analysis_status`` reads only the files in the folder (records, scripts,
outputs, inputs.json, executions.jsonl), so an analysis can be resumed in a new
conversation without relying on conversational memory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import time
from datetime import date, datetime
from importlib import metadata
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "templates"
RECORD_FILES = ("objective.md", "inspection.md", "plan.md", "decisions.md", "report.md")
OUTPUT_TAIL_CHARS = 4000


class IntegrityError(RuntimeError):
    """A registered input file no longer matches its recorded checksum."""


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _display_path(path: Path) -> str:
    """Path relative to the project root when possible (portable records)."""
    path = Path(path).resolve()
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def _resolve(path_str: str) -> Path:
    p = Path(path_str)
    return p if p.is_absolute() else PROJECT_ROOT / p


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", slug)[:60].strip("-")


# --------------------------------------------------------------------------- #
# Analysis folder
# --------------------------------------------------------------------------- #
def init_analysis(topic: str, base_dir: str | Path | None = None,
                  on_date: date | None = None) -> Path:
    """Create ``<base_dir>/YYYY-MM-DD_<topic-slug>/`` with record templates.

    Existing files are never overwritten; calling it again on the same folder
    only fills in anything missing.
    """
    slug = slugify(topic)
    if not slug:
        raise ValueError("Topic must contain at least one letter or digit (ASCII). "
                         "Use a short English description, e.g. 'exam scores by gender'.")
    base = Path(base_dir) if base_dir is not None else PROJECT_ROOT / "analyses"
    folder = base / f"{(on_date or date.today()).isoformat()}_{slug}"
    (folder / "scripts").mkdir(parents=True, exist_ok=True)
    (folder / "outputs").mkdir(exist_ok=True)
    for name in RECORD_FILES:
        target = folder / name
        if target.exists():
            continue
        template = TEMPLATE_DIR / name
        text = template.read_text(encoding="utf-8") if template.exists() else f"# {name[:-3].title()}\n"
        target.write_text(text.replace("{{topic}}", topic).replace("{{date}}", folder.name[:10]),
                          encoding="utf-8")
    return folder


# --------------------------------------------------------------------------- #
# Checksums and input integrity
# --------------------------------------------------------------------------- #
def sha256_file(path: str | Path, chunk_size: int = 1 << 20) -> str:
    """SHA-256 hex digest of a file, read in chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_inputs(folder: Path) -> list[dict[str, Any]]:
    f = Path(folder) / "inputs.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def register_inputs(folder: str | Path, paths: Sequence[str | Path]) -> list[dict[str, Any]]:
    """Record the baseline SHA-256 of each input dataset in ``inputs.json``.

    Re-registering an unchanged file is harmless. Re-registering a file whose
    content differs from its recorded baseline raises ``IntegrityError``: the
    baseline is never silently replaced.
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Analysis folder not found: {folder}")
    entries = _read_inputs(folder)
    known = {e["path"]: e for e in entries}
    for p in paths:
        p = Path(p)
        if not p.is_file():
            raise FileNotFoundError(f"Input file not found: {p}")
        key, digest = _display_path(p), sha256_file(p)
        if key in known:
            if known[key]["sha256"] != digest:
                raise IntegrityError(
                    f"{key} differs from the checksum registered on {known[key]['registered_at']}. "
                    "The file has changed since registration; investigate before continuing.")
            continue
        entry = {"path": key, "sha256": digest, "size_bytes": p.stat().st_size,
                 "registered_at": _now()}
        entries.append(entry)
        known[key] = entry
    (folder / "inputs.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
    return entries


def verify_inputs(folder: str | Path) -> dict[str, Any]:
    """Compare every registered input with its baseline checksum (read-only)."""
    entries = _read_inputs(Path(folder))
    if not entries:
        return {"all_unchanged": None, "files": [],
                "note": "No inputs registered; nothing to verify."}
    files = []
    for e in entries:
        p = _resolve(e["path"])
        if not p.exists():
            files.append({"path": e["path"], "status": "missing", "expected": e["sha256"], "actual": None})
            continue
        actual = sha256_file(p)
        files.append({"path": e["path"], "status": "unchanged" if actual == e["sha256"] else "modified",
                      "expected": e["sha256"], "actual": actual})
    return {"all_unchanged": all(f["status"] == "unchanged" for f in files), "files": files,
            "checked_at": _now(),
            "note": "Verification detects changes; it does not prevent or undo them."}


# --------------------------------------------------------------------------- #
# Decisions
# --------------------------------------------------------------------------- #
DECISION_CATEGORIES = {"methodology", "data modification", "exclusion", "objective"}
PENDING_OPEN = "awaiting user decision"
_PENDING_RE = re.compile(r"^### Pending (P\d+)\s*$", re.M)


def _check_category(category: str) -> None:
    if category not in DECISION_CATEGORIES:
        raise ValueError(f"category must be one of {sorted(DECISION_CATEGORIES)}")


def _pending_blocks(text: str) -> list[tuple[str, int, int]]:
    """(id, start, end) of every '### Pending Pn' block in decisions.md text."""
    heads = list(_PENDING_RE.finditer(text))
    blocks = []
    for i, m in enumerate(heads):
        end = len(text)
        nxt = re.search(r"^### ", text[m.end():], flags=re.M)
        if nxt:
            end = m.end() + nxt.start()
        blocks.append((m.group(1), m.start(), end))
    return blocks


def _field(block: str, name: str) -> str | None:
    m = re.search(rf"^- \*\*{re.escape(name)}:\*\* ?(.*)$", block, flags=re.M)
    return m.group(1).strip() if m else None


def pending_decisions(folder: str | Path, open_only: bool = True) -> list[dict[str, Any]]:
    """Pending decisions recorded in ``decisions.md`` (open ones by default)."""
    f = Path(folder) / "decisions.md"
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    out = []
    for pid, start, end in _pending_blocks(text):
        block = text[start:end]
        item = {"id": pid, "status": _field(block, "Status"), "category": _field(block, "Category"),
                "question": _field(block, "Question"),
                "recommendation": _field(block, "Harvey's recommendation"),
                "raised": _field(block, "Raised")}
        if not open_only or item["status"] == PENDING_OPEN:
            out.append(item)
    return out


def record_pending(folder: str | Path, question: str, options: Sequence[str],
                   recommendation: str, category: str = "methodology") -> str:
    """Record a decision that needs the user's approval and return its id (P1, P2, ...).

    Use this when Harvey must stop at a decision checkpoint. It records the
    question, the options with their consequences and Harvey's recommendation;
    it records **no choice**. The choice is recorded later with
    ``record_decision(..., resolves="Pn")`` once the user has actually answered.
    """
    _check_category(category)
    for label, val in (("question", question), ("recommendation", recommendation)):
        if not str(val).strip():
            raise ValueError(f"Pending decision '{label}' must not be empty.")
    if len([o for o in options if str(o).strip()]) < 2:
        raise ValueError("A pending decision needs at least two options for the user to choose from.")
    f = Path(folder) / "decisions.md"
    existing = f.read_text(encoding="utf-8") if f.exists() else "# Decisions\n"
    pid = f"P{len(_PENDING_RE.findall(existing)) + 1}"
    opts = "\n".join(f"  - {o}" for o in options)
    entry = (f"\n### Pending {pid}\n\n"
             f"- **Raised:** {_now()}\n- **Status:** {PENDING_OPEN}\n- **Category:** {category}\n"
             f"- **Question:** {question}\n- **Options and consequences:**\n{opts}\n"
             f"- **Harvey's recommendation:** {recommendation}\n")
    f.write_text(existing.rstrip("\n") + "\n" + entry, encoding="utf-8")
    return pid


def record_decision(folder: str | Path, question: str, options: Sequence[str], choice: str,
                    reason: str, decided_by: str = "user", category: str = "methodology",
                    resolves: str | None = None, user_quote: str | None = None) -> str:
    """Append a numbered decision to ``decisions.md`` and return the entry text.

    ``category`` is one of: methodology, data modification, exclusion, objective.
    ``resolves`` closes an open pending decision (e.g. ``"P2"``).
    ``user_quote`` records the user's own words approving the choice, so the
    record shows that the approval actually came from the user.
    """
    _check_category(category)
    for label, val in (("question", question), ("choice", choice), ("reason", reason)):
        if not str(val).strip():
            raise ValueError(f"Decision '{label}' must not be empty.")
    f = Path(folder) / "decisions.md"
    existing = f.read_text(encoding="utf-8") if f.exists() else "# Decisions\n"
    number = len(re.findall(r"^### Decision \d+", existing, flags=re.M)) + 1
    if resolves is not None:
        match = [b for b in _pending_blocks(existing) if b[0] == resolves]
        if not match:
            raise ValueError(f"No pending decision {resolves!r} in decisions.md.")
        _, start, end = match[0]
        block = existing[start:end]
        if _field(block, "Status") != PENDING_OPEN:
            raise ValueError(f"Pending decision {resolves} is not open (status: {_field(block, 'Status')}).")
        block = re.sub(r"^- \*\*Status:\*\* .*$", f"- **Status:** resolved by Decision {number}",
                       block, count=1, flags=re.M)
        existing = existing[:start] + block + existing[end:]
    opts = "\n".join(f"  - {o}" for o in options) if options else "  - (not listed)"
    entry = (f"\n### Decision {number}\n\n"
             f"- **Date:** {_now()}\n- **Category:** {category}\n- **Question:** {question}\n"
             f"- **Options considered:**\n{opts}\n- **Choice:** {choice}\n"
             f"- **Decided by:** {decided_by}\n- **Reason:** {reason}\n")
    if user_quote:
        entry += f"- **User's words:** \"{user_quote}\"\n"
    if resolves:
        entry += f"- **Resolves:** {resolves}\n"
    f.write_text(existing.rstrip("\n") + "\n" + entry, encoding="utf-8")
    return entry


# --------------------------------------------------------------------------- #
# Environment
# --------------------------------------------------------------------------- #
def _requirements() -> dict[str, str]:
    req = PROJECT_ROOT / "requirements.txt"
    if not req.exists():
        return {}
    return dict(re.findall(r"^([A-Za-z0-9_.-]+)==([^\s#]+)", req.read_text(encoding="utf-8"), re.M))


def environment_info() -> dict[str, Any]:
    required = {}
    for name, want in _requirements().items():
        try:
            got = metadata.version(name)
        except metadata.PackageNotFoundError:
            got = None
        required[name] = {"required": want, "installed": got, "match": got == want}
    installed = sorted(f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions())
    return {"recorded_at": _now(), "python": platform.python_version(),
            "executable": sys.executable, "platform": platform.platform(),
            "requirements": required,
            "all_requirements_match": all(r["match"] for r in required.values()) if required else None,
            "installed_packages": installed}


def record_environment(folder: str | Path) -> dict[str, Any]:
    info = environment_info()
    (Path(folder) / "environment.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


# --------------------------------------------------------------------------- #
# Executions
# --------------------------------------------------------------------------- #
def log_execution(folder: str | Path, entry: dict[str, Any]) -> None:
    """Append one JSON line to ``executions.jsonl``."""
    entry = {"logged_at": _now(), **entry}
    with open(Path(folder) / "executions.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def run_script(folder: str | Path, script: str | Path, cwd: str | Path | None = None,
               timeout: int = 600) -> dict[str, Any]:
    """Run a Python script with the current interpreter and record the run.

    Records script checksum, exit code, duration, output tails, and the
    integrity status of registered inputs before and after the run.
    """
    folder, script = Path(folder), Path(script)
    if not script.is_file():
        raise FileNotFoundError(f"Script not found: {script}")
    before = verify_inputs(folder)
    start = time.perf_counter()
    proc = subprocess.run([sys.executable, str(script.resolve())], cwd=str(cwd or PROJECT_ROOT),
                          capture_output=True, text=True, timeout=timeout)
    duration = time.perf_counter() - start
    after = verify_inputs(folder)
    entry = {
        "script": _display_path(script), "script_sha256": sha256_file(script),
        "python": sys.executable, "returncode": proc.returncode,
        "duration_s": round(duration, 3),
        "stdout_tail": proc.stdout[-OUTPUT_TAIL_CHARS:],
        "stderr_tail": proc.stderr[-OUTPUT_TAIL_CHARS:],
        "inputs_unchanged_before": before["all_unchanged"],
        "inputs_unchanged_after": after["all_unchanged"],
    }
    log_execution(folder, entry)
    return entry


# --------------------------------------------------------------------------- #
# Status (resuming an analysis from its saved records)
# --------------------------------------------------------------------------- #
FOLDER_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_.+")


def _rendered_template(folder: Path, name: str) -> str | None:
    template = TEMPLATE_DIR / name
    if not template.exists():
        return None
    topic = None
    obj = folder / "objective.md"
    if obj.exists():
        m = re.match(r"# Objective — (.*)", obj.read_text(encoding="utf-8"))
        topic = m.group(1).strip() if m else None
    if topic is None:
        return None
    return template.read_text(encoding="utf-8").replace("{{topic}}", topic).replace(
        "{{date}}", folder.name[:10])


def record_filled(folder: str | Path, name: str) -> bool:
    """True if a record file exists and differs from its unfilled template."""
    folder = Path(folder)
    f = folder / name
    if not f.exists():
        return False
    text = f.read_text(encoding="utf-8").strip()
    if name == "decisions.md":
        return bool(re.search(r"^### (Decision \d+|Pending P\d+)", text, flags=re.M))
    rendered = _rendered_template(folder, name)
    if rendered is not None:
        return text != rendered.strip()
    # Unknown topic: treat a file with any non-heading, non-comment line as filled.
    body = [ln for ln in text.splitlines()
            if ln.strip() and not ln.startswith("#") and not ln.strip().startswith("<!--")
            and not ln.startswith("Date:")]
    return bool(body)


def read_executions(folder: str | Path) -> list[dict[str, Any]]:
    f = Path(folder) / "executions.jsonl"
    if not f.exists():
        return []
    return [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()]


def analysis_status(folder: str | Path) -> dict[str, Any]:
    """Summarize an analysis folder from its files only (read-only).

    Reports which records are filled in, open pending decisions, each script's
    last run (and whether the script changed since), outputs, input integrity
    and a suggested next step.
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"Analysis folder not found: {folder}")
    filled = {name: record_filled(folder, name) for name in RECORD_FILES}
    scripts = sorted(p for p in (folder / "scripts").glob("*.py")) if (folder / "scripts").is_dir() else []
    outputs = sorted(p.relative_to(folder).as_posix() for p in (folder / "outputs").rglob("*")
                     if p.is_file()) if (folder / "outputs").is_dir() else []
    executions = read_executions(folder)
    last_run: dict[str, dict[str, Any]] = {}
    for e in executions:
        last_run[e["script"]] = e
    script_info = []
    for sp in scripts:
        key = _display_path(sp)
        run = last_run.get(key)
        script_info.append({
            "script": key,
            "last_run": run["logged_at"] if run else None,
            "returncode": run["returncode"] if run else None,
            "changed_since_last_run": (run is not None and run["script_sha256"] != sha256_file(sp)),
        })
    pending = pending_decisions(folder)
    integrity = verify_inputs(folder)

    report_file = folder / "report.md"
    report_outdated = False
    if filled["report.md"] and executions:
        # Log times have 1-second resolution; a run in the same second as the
        # report counts as possibly newer (a false alarm is safer than a miss).
        report_mtime = datetime.fromtimestamp(int(report_file.stat().st_mtime)).astimezone()
        report_outdated = any(datetime.fromisoformat(e["logged_at"]) >= report_mtime for e in executions)

    not_run = [s["script"] for s in script_info if s["last_run"] is None]
    failed = [s["script"] for s in script_info if s["returncode"] not in (None, 0)]
    changed = [s["script"] for s in script_info if s["changed_since_last_run"]]

    review = review_state(folder)
    latest = review["latest"]
    report_sha = sha256_file(report_file) if report_file.exists() else None

    if integrity["all_unchanged"] is False:
        next_step = ("STOP: a registered input file is modified or missing. Tell the user "
                     "and investigate before any further analysis.")
    elif not filled["objective.md"]:
        next_step = "harvey-start: agree on and record the objective."
    elif pending:
        next_step = (f"Ask the user to decide the open pending decision(s) "
                     f"{', '.join(p['id'] for p in pending)} before continuing.")
    elif not filled["inspection.md"]:
        next_step = "harvey-inspect: inspect the data and record the findings."
    elif not filled["plan.md"]:
        next_step = "harvey-plan: propose and record the analysis plan."
    elif failed or changed or not_run or not executions:
        next_step = "harvey-run: write/run the analysis scripts (failed, changed or never-run scripts exist)."
    elif not filled["report.md"] or report_outdated:
        next_step = "harvey-report: write or update the report from the outputs."
    elif latest is None:
        next_step = ("harvey-review: the draft report has not been independently reviewed; "
                     "run the review before presenting the report as final.")
    elif latest["status"] == REVIEW_OPEN:
        next_step = (f"harvey-review: review round {latest['round']} is open; handle each issue "
                     "(correct, raise a pending decision, or record why not adopted) and record the response.")
    elif latest["final_report_sha256"] != report_sha:
        next_step = (f"harvey-review: report.md changed after review round {latest['round']} was closed; "
                     "run a new review round.")
    else:
        next_step = ("Analysis complete: report is newer than the last run and its current version "
                     f"was handled in review round {latest['round']}.")

    return {"folder": _display_path(folder), "records_filled": filled,
            "pending_decisions": pending, "n_decisions": len(re.findall(
                r"^### Decision \d+", (folder / "decisions.md").read_text(encoding="utf-8")
                if (folder / "decisions.md").exists() else "", flags=re.M)),
            "inputs_registered": [e["path"] for e in _read_inputs(folder)],
            "inputs_unchanged": integrity["all_unchanged"],
            "scripts": script_info, "outputs": outputs, "n_executions": len(executions),
            "failed_scripts": failed, "changed_scripts": changed, "never_run_scripts": not_run,
            "report_outdated": report_outdated, "review": review, "next_step": next_step}


# --------------------------------------------------------------------------- #
# Independent review (harvey-reviewer subagent, harvey-review skill)
# --------------------------------------------------------------------------- #
REVIEW_FILE = "review.md"
REVIEW_DIR = "reviews"
REVIEW_OPEN = "open"
REVIEW_CLOSED = "closed"
REVIEW_PLACEHOLDER = "_Not yet recorded._"
SEVERITIES = ("critical", "major", "minor")
_ROUND_RE = re.compile(r"^## Round (\d+)\s*$", re.M)
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.S)
_ISSUE_ID_RE = re.compile(r"\bI\d+\b")

REVIEW_HEADER = """# Review — {topic}

Independent review of the draft report by the `harvey-reviewer` subagent
(separate context, read-only tools). The reviewer read the analysis files
itself; it was not given the main agent's reasoning or conclusions.

Limitation: a separate context is not independent correctness. The reviewer
uses the same underlying model as the main agent and can share its blind
spots. A review with no issues is not proof that the report is correct.

Each round records the exact draft reviewed (a preserved copy in `reviews/`),
the reviewer's output verbatim, and the main agent's response: corrections
made, issues turned into pending user decisions, and issues not adopted with
the reason.
"""


def _round_blocks(text: str) -> list[tuple[int, int, int]]:
    """(round number, start, end) of every '## Round n' block in review.md text."""
    heads = list(_ROUND_RE.finditer(text))
    out = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        out.append((int(m.group(1)), m.start(), end))
    return out


def parse_reviewer_output(text: str) -> dict[str, Any] | None:
    """The structured JSON block of a reviewer output (``claims`` and ``issues``), or None."""
    blocks = _JSON_BLOCK_RE.findall(text)
    if not blocks:
        return None
    try:
        data = json.loads(blocks[-1])
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or not isinstance(data.get("issues"), list) \
            or not isinstance(data.get("claims"), list):
        return None
    return data


def review_state(folder: str | Path) -> dict[str, Any]:
    """Rounds recorded in ``review.md`` (read-only)."""
    f = Path(folder) / REVIEW_FILE
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    rounds = []
    for n, start, end in _round_blocks(text):
        block = text[start:end]
        rounds.append({"round": n, "status": _field(block, "Response status"),
                       "draft": _field(block, "Reviewed draft"),
                       "draft_sha256": _field(block, "Draft SHA-256"),
                       "final_report_sha256": _field(block, "Final report SHA-256"),
                       "issues": _field(block, "Issues by severity")})
    latest = rounds[-1] if rounds else None
    return {"rounds": rounds, "n_rounds": len(rounds), "latest": latest}


def start_review(folder: str | Path) -> dict[str, Any]:
    """Preserve the current draft ``report.md`` as ``reviews/round<n>_draft_report.md``.

    The reviewer is given this copy, so the record shows exactly which version
    was reviewed. Refuses if the report is unfilled or the previous round is
    still open (its response has not been recorded).
    """
    folder = Path(folder)
    report = folder / "report.md"
    if not record_filled(folder, "report.md"):
        raise ValueError("report.md is not filled in; write the draft report (harvey-report) first.")
    state = review_state(folder)
    if state["latest"] and state["latest"]["status"] == REVIEW_OPEN:
        raise ValueError(f"Review round {state['latest']['round']} is still open: record the response "
                         "(review-respond) before starting a new round.")
    n = state["n_rounds"] + 1
    (folder / REVIEW_DIR).mkdir(exist_ok=True)
    snap = folder / REVIEW_DIR / f"round{n}_draft_report.md"
    # A snapshot of round n that was never saved to review.md was never reviewed on
    # record; it is replaced by the current draft.
    snap.write_bytes(report.read_bytes())
    return {"round": n, "snapshot": _display_path(snap), "sha256": sha256_file(snap)}


def save_review(folder: str | Path, round_no: int, reviewer_output: str | Path,
                reviewer: str = "harvey-reviewer subagent (separate context; tools: Read, Grep, Glob)"
                ) -> dict[str, Any]:
    """Append the reviewer's output for round ``round_no`` to ``review.md``.

    The output file is kept unchanged in ``reviews/``. Refuses if the draft
    changed after the snapshot was taken (the review would not match it).
    """
    folder = Path(folder)
    state = review_state(folder)
    if round_no != state["n_rounds"] + 1:
        raise ValueError(f"Expected round {state['n_rounds'] + 1}, got {round_no}.")
    snap = folder / REVIEW_DIR / f"round{round_no}_draft_report.md"
    if not snap.exists():
        raise FileNotFoundError(f"No draft snapshot for round {round_no}; run review-start first.")
    if sha256_file(snap) != sha256_file(folder / "report.md"):
        raise ValueError("report.md changed after the draft snapshot was taken; the review does not "
                         "match the current report. Run review-start again and repeat the review.")
    src = Path(reviewer_output)
    text = src.read_text(encoding="utf-8") if src.is_file() else ""
    if not text.strip():
        raise ValueError(f"Reviewer output is missing or empty: {src}")
    if _ROUND_RE.search(text) or re.search(r"^- \*\*(Response status|Final report SHA-256):\*\*", text, re.M):
        raise ValueError("Reviewer output contains a '## Round n' heading or a review status field; "
                         "these would corrupt review.md. Ask the reviewer for its standard format.")
    kept = folder / REVIEW_DIR / f"round{round_no}_reviewer_output.md"
    if src.resolve() != kept.resolve():
        kept.write_text(text, encoding="utf-8")

    data = parse_reviewer_output(text)
    if data is None:
        sev = "structured block missing or not parseable"
    else:
        counts = {s: sum(1 for i in data["issues"] if str(i.get("severity", "")).lower() == s)
                  for s in SEVERITIES}
        sev = ", ".join(f"{s} {counts[s]}" for s in SEVERITIES)

    f = folder / REVIEW_FILE
    if f.exists():
        existing = f.read_text(encoding="utf-8")
    else:
        topic = folder.name[11:] if FOLDER_RE.match(folder.name) else folder.name
        obj = folder / "objective.md"
        if obj.exists():
            m = re.match(r"# Objective — (.*)", obj.read_text(encoding="utf-8"))
            topic = m.group(1).strip() if m else topic
        existing = REVIEW_HEADER.format(topic=topic)
    entry = (f"\n## Round {round_no}\n\n"
             f"- **Date:** {_now()}\n- **Reviewer:** {reviewer}\n"
             f"- **Reviewed draft:** {_display_path(snap)}\n"
             f"- **Draft SHA-256:** {sha256_file(snap)}\n"
             f"- **Reviewer output file:** {_display_path(kept)}\n"
             f"- **Issues by severity:** {sev}\n"
             f"- **Response status:** {REVIEW_OPEN}\n\n"
             f"### Reviewer output (verbatim)\n\n{text.strip()}\n\n"
             f"### Response (main agent)\n\n{REVIEW_PLACEHOLDER}\n")
    f.write_text(existing.rstrip("\n") + "\n" + entry, encoding="utf-8")
    return {"round": round_no, "structured": data is not None, "issues_by_severity": sev,
            "issue_ids": [str(i.get("id")) for i in data["issues"]] if data else []}


def record_review_response(folder: str | Path, round_no: int, corrections: Sequence[str] = (),
                           pending: Sequence[str] = (), not_adopted: Sequence[str] = (),
                           note: str = "") -> str:
    """Record how the main agent handled each reviewer issue and close the round.

    Every issue id of the round (I1, I2, ...) must appear in exactly one of the
    lists: ``corrections`` (changed in report.md, e.g. "I1: p-value corrected to
    0.081"), ``pending`` (turned into a user decision, e.g. "I2 -> P3: ...") or
    ``not_adopted`` (with the reason). The SHA-256 of report.md after the
    corrections is recorded; the reviewed draft stays preserved in ``reviews/``.
    """
    folder = Path(folder)
    f = folder / REVIEW_FILE
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    blocks = {n: (s, e) for n, s, e in _round_blocks(text)}
    if round_no not in blocks:
        raise ValueError(f"No review round {round_no} in review.md.")
    start, end = blocks[round_no]
    block = text[start:end]
    if _field(block, "Response status") != REVIEW_OPEN:
        raise ValueError(f"Review round {round_no} is already closed.")
    raw = (folder / REVIEW_DIR / f"round{round_no}_reviewer_output.md")
    data = parse_reviewer_output(raw.read_text(encoding="utf-8")) if raw.exists() else None
    ids = [str(i.get("id")) for i in data["issues"]] if data else []
    groups = {"corrections": list(corrections), "pending": list(pending), "not_adopted": list(not_adopted)}
    seen: dict[str, str] = {}
    for g, items in groups.items():
        for it in items:
            m = _ISSUE_ID_RE.match(str(it).strip())
            if not m:
                raise ValueError(f"Each response entry must start with an issue id (e.g. 'I1: ...'): {it!r}")
            if m.group(0) in seen:
                raise ValueError(f"Issue {m.group(0)} appears in both {seen[m.group(0)]} and {g}.")
            seen[m.group(0)] = g
    missing = [i for i in ids if i not in seen]
    if missing:
        raise ValueError(f"Not every reviewer issue is addressed; missing: {', '.join(missing)}.")
    unknown = [i for i in seen if ids and i not in ids]
    if unknown:
        raise ValueError(f"Unknown issue id(s) for round {round_no}: {', '.join(unknown)}.")
    for it in not_adopted:
        if len(str(it).split(":", 1)[-1].strip()) < 10:
            raise ValueError(f"An issue not adopted needs a reason: {it!r}")

    def _list(items: Sequence[str]) -> str:
        return "\n".join(f"- {x}" for x in items) if items else "- (none)"
    final_sha = sha256_file(folder / "report.md")
    resp = (f"- **Recorded:** {_now()}\n\n"
            f"**Corrections made in report.md** (documented in its 'Corrections after review' section)\n\n"
            f"{_list(groups['corrections'])}\n\n"
            f"**Turned into pending user decisions** (not changed without the user's approval)\n\n"
            f"{_list(groups['pending'])}\n\n"
            f"**Not adopted** (with reason)\n\n{_list(groups['not_adopted'])}\n")
    if note.strip():
        resp += f"\n**Note:** {note.strip()}\n"
    if REVIEW_PLACEHOLDER not in block:
        raise ValueError(f"Response placeholder not found in round {round_no}; review.md was edited by hand.")
    block = block.replace(REVIEW_PLACEHOLDER, resp, 1)
    block = re.sub(r"^- \*\*Response status:\*\* .*$", f"- **Response status:** {REVIEW_CLOSED}\n"
                   f"- **Final report SHA-256:** {final_sha}", block, count=1, flags=re.M)
    f.write_text(text[:start] + block + text[end:], encoding="utf-8")
    return final_sha


def list_analyses(base_dir: str | Path | None = None) -> list[dict[str, Any]]:
    """All analysis folders (``YYYY-MM-DD_topic``) with their suggested next step."""
    base = Path(base_dir) if base_dir is not None else PROJECT_ROOT / "analyses"
    if not base.is_dir():
        return []
    out = []
    for d in sorted(p for p in base.iterdir() if p.is_dir() and FOLDER_RE.match(p.name)):
        st = analysis_status(d)
        out.append({"folder": st["folder"], "next_step": st["next_step"],
                    "open_pending": [p["id"] for p in st["pending_decisions"]],
                    "inputs": st["inputs_registered"]})
    return out


def format_status(st: dict[str, Any]) -> str:
    lines = [f"# Status: {st['folder']}", "", "## Records"]
    lines += [f"- {name}: {'filled' if ok else 'template only / missing'}"
              for name, ok in st["records_filled"].items()]
    lines += ["", f"## Decisions: {st['n_decisions']} recorded, "
                  f"{len(st['pending_decisions'])} pending"]
    for p in st["pending_decisions"]:
        lines.append(f"- {p['id']} [{p['category']}] {p['question']}  "
                     f"(recommendation: {p['recommendation']})")
    lines += ["", "## Inputs"]
    lines += [f"- {p}" for p in st["inputs_registered"]] or ["- (none registered)"]
    lines.append(f"- integrity: {st['inputs_unchanged']} "
                 "(True = checksums match; None = nothing registered; False = changed/missing)")
    lines += ["", "## Scripts"]
    for s in st["scripts"]:
        state = ("never run" if s["last_run"] is None else
                 f"last run {s['last_run']}, exit {s['returncode']}"
                 + (", CHANGED since that run" if s["changed_since_last_run"] else ""))
        lines.append(f"- {s['script']}: {state}")
    if not st["scripts"]:
        lines.append("- (none)")
    lines += ["", f"## Outputs ({len(st['outputs'])})"] + [f"- {o}" for o in st["outputs"]]
    rv = st.get("review") or {"rounds": []}
    lines += ["", f"## Review ({len(rv['rounds'])} round(s))"]
    for r in rv["rounds"]:
        lines.append(f"- Round {r['round']}: response {r['status']}; issues: {r['issues']}")
    if not rv["rounds"]:
        lines.append("- (no independent review yet)")
    if st["report_outdated"]:
        lines += ["", "WARNING: scripts were run after report.md was last written."]
    lines += ["", f"**Next step:** {st['next_step']}"]
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Harvey reproducibility records.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("topic")
    s = sub.add_parser("register"); s.add_argument("folder"); s.add_argument("files", nargs="+")
    s = sub.add_parser("verify"); s.add_argument("folder")
    s = sub.add_parser("env"); s.add_argument("folder")
    s = sub.add_parser("run"); s.add_argument("folder"); s.add_argument("script")
    s = sub.add_parser("hash"); s.add_argument("file")
    sub.add_parser("list")
    s = sub.add_parser("status"); s.add_argument("folder"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("pending", help="record a decision that awaits the user")
    s.add_argument("folder"); s.add_argument("--question", required=True)
    s.add_argument("--option", action="append", required=True, help="repeat for each option")
    s.add_argument("--recommendation", required=True)
    s.add_argument("--category", default="methodology", choices=sorted(DECISION_CATEGORIES))
    s = sub.add_parser("decide", help="record a decision the user has made")
    s.add_argument("folder"); s.add_argument("--question", required=True)
    s.add_argument("--option", action="append", default=[])
    s.add_argument("--choice", required=True); s.add_argument("--reason", required=True)
    s.add_argument("--category", default="methodology", choices=sorted(DECISION_CATEGORIES))
    s.add_argument("--resolves", default=None, help="pending id closed by this decision, e.g. P1")
    s.add_argument("--user-quote", default=None, help="the user's own words approving the choice")
    s.add_argument("--decided-by", default="user")
    s = sub.add_parser("review-start", help="preserve the draft report for an independent review round")
    s.add_argument("folder")
    s = sub.add_parser("review-save", help="record the reviewer's output for a round in review.md")
    s.add_argument("folder"); s.add_argument("--round", type=int, required=True)
    s.add_argument("--reviewer-output", required=True, help="file holding the reviewer's output verbatim")
    s = sub.add_parser("review-respond", help="record how each reviewer issue was handled; closes the round")
    s.add_argument("folder"); s.add_argument("--round", type=int, required=True)
    s.add_argument("--correction", action="append", default=[], help="'I1: what was corrected'")
    s.add_argument("--pending", action="append", default=[], help="'I2 -> P3: decision raised'")
    s.add_argument("--not-adopted", action="append", default=[], help="'I4: reason'")
    s.add_argument("--note", default="")
    a = p.parse_args(argv)

    if a.cmd == "init":
        print(_display_path(init_analysis(a.topic)))
    elif a.cmd == "register":
        print(json.dumps(register_inputs(a.folder, a.files), indent=2))
    elif a.cmd == "verify":
        res = verify_inputs(a.folder)
        print(json.dumps(res, indent=2))
        return 0 if res["all_unchanged"] is not False else 1
    elif a.cmd == "env":
        info = record_environment(a.folder)
        print(json.dumps({k: info[k] for k in ("python", "all_requirements_match")}, indent=2))
    elif a.cmd == "run":
        entry = run_script(a.folder, a.script)
        sys.stdout.write(entry["stdout_tail"])
        sys.stderr.write(entry["stderr_tail"])
        if entry["inputs_unchanged_after"] is False:
            print("\nWARNING: a registered input file changed during or before this run.",
                  file=sys.stderr)
            return entry["returncode"] or 3
        return entry["returncode"]
    elif a.cmd == "hash":
        print(sha256_file(a.file))
    elif a.cmd == "list":
        items = list_analyses()
        if not items:
            print("No analysis folders found in analyses/.")
        for it in items:
            pend = f" | pending: {', '.join(it['open_pending'])}" if it["open_pending"] else ""
            print(f"{it['folder']}{pend}\n    next: {it['next_step']}")
    elif a.cmd == "status":
        st = analysis_status(a.folder)
        print(json.dumps(st, indent=2, ensure_ascii=False) if a.json else format_status(st))
    elif a.cmd == "pending":
        print(record_pending(a.folder, a.question, a.option, a.recommendation, a.category))
    elif a.cmd == "review-start":
        print(json.dumps(start_review(a.folder), indent=2))
    elif a.cmd == "review-save":
        print(json.dumps(save_review(a.folder, a.round, a.reviewer_output), indent=2, ensure_ascii=False))
    elif a.cmd == "review-respond":
        sha = record_review_response(a.folder, a.round, a.correction, a.pending, a.not_adopted, a.note)
        print(f"Round {a.round} closed; final report SHA-256 {sha}")
    elif a.cmd == "decide":
        print(record_decision(a.folder, a.question, a.option, a.choice, a.reason,
                              decided_by=a.decided_by, category=a.category,
                              resolves=a.resolves, user_quote=a.user_quote))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

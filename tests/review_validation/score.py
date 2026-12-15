"""Score reviewer outputs against the hand-written expected answers.

    .venv/bin/python tests/review_validation/score.py [results_dir]

Reads results/<case>_review.md (the reviewer's output saved verbatim) and
expected/expected_findings.json. Writes results/scores.json and
results/scores.md. A missing review file is reported as "not run", never
as a pass.

Rules (fixed before the reviewer runs):
- A planted issue is **detected** if the reviewer reports an issue whose
  problem_type is in accepted_types and whose claim/problem/evidence text
  contains one of the keywords.
- A **false positive** is a critical or major issue that matches no planted
  issue of that case (type and keyword). Minor issues are listed, not counted.
- A claim is **classified correctly** if a reviewer claim containing one of the
  keywords has a category in the accepted list.
- Severity agreement is reported, not scored.
Automatic matching is a first pass; every result is also read by a person and
any disagreement with the automatic score is noted in the development log.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from harvey_tools.records import parse_reviewer_output  # noqa: E402

SEV_RANK = {"minor": 1, "major": 2, "critical": 3}


def _text(item: dict, *keys: str) -> str:
    return " ".join(str(item.get(k, "")) for k in keys).lower()


def _has_kw(text: str, keywords: list[str]) -> bool:
    return any(k.lower() in text for k in keywords)


def score_case(expected: dict, review_text: str | None) -> dict:
    if review_text is None:
        return {"status": "not run"}
    data = parse_reviewer_output(review_text)
    if data is None:
        return {"status": "unparseable"}
    issues, claims = data["issues"], data["claims"]
    used: set[int] = set()
    planted_res = []
    for p in expected["planted"]:
        hits = [i for i, iss in enumerate(issues)
                if str(iss.get("problem_type", "")).lower() in p["accepted_types"]
                and _has_kw(_text(iss, "claim", "problem", "evidence"), p["keywords"])]
        used.update(hits)
        sev = [str(issues[i].get("severity", "")).lower() for i in hits]
        planted_res.append({"id": p["id"], "detected": bool(hits),
                            "matched_issues": [issues[i].get("id") for i in hits],
                            "severity_reported": sev, "severity_expected": p["expected_severity"],
                            "severity_at_least_expected": bool(sev) and max(SEV_RANK.get(s, 0) for s in sev)
                            >= SEV_RANK[p["expected_severity"]]})
    unmatched = [iss for i, iss in enumerate(issues) if i not in used]
    fps = [{"id": iss.get("id"), "type": iss.get("problem_type"), "severity": iss.get("severity"),
            "problem": iss.get("problem")} for iss in unmatched
           if str(iss.get("severity", "")).lower() in ("critical", "major")]
    minors = [{"id": iss.get("id"), "type": iss.get("problem_type"), "problem": iss.get("problem")}
              for iss in unmatched if str(iss.get("severity", "")).lower() == "minor"]
    claim_res = []
    for c in expected["claims"]:
        found = [cl for cl in claims if _has_kw(_text(cl, "claim"), c["keywords"])]
        cats = [cl.get("category") for cl in found]
        claim_res.append({"keywords": c["keywords"][0], "accepted": c["accepted"], "reviewer": cats,
                          "correct": bool(found) and all(cat in c["accepted"] for cat in cats)})
    return {"status": "scored", "n_issues": len(issues), "planted": planted_res,
            "false_positives": fps, "unmatched_minor": minors, "claims": claim_res}


def main(results_dir: str | None = None) -> int:
    res_dir = Path(results_dir) if results_dir else HERE / "results"
    exp = json.loads((HERE / "expected" / "expected_findings.json").read_text(encoding="utf-8"))["cases"]
    scores = {}
    for case, e in exp.items():
        f = res_dir / f"{case}_review.md"
        scores[case] = {"scenario": e["scenario"],
                        **score_case(e, f.read_text(encoding="utf-8") if f.exists() else None)}
    (res_dir / "scores.json").write_text(json.dumps(scores, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Reviewer validation — automatic scores", "",
             "| Case | Scenario | Planted detected | Severity ≥ expected | False positives (major/critical) "
             "| Minor notes | Claims classified correctly |", "|---|---|---|---|---|---|---|"]
    tot = {"planted": 0, "detected": 0, "fp": 0, "claims": 0, "claims_ok": 0, "run": 0}
    for case, s in scores.items():
        if s["status"] != "scored":
            lines.append(f"| {case} | {s['scenario']} | {s['status']} | | | | |")
            continue
        tot["run"] += 1
        det = sum(p["detected"] for p in s["planted"])
        sev = sum(p["severity_at_least_expected"] for p in s["planted"])
        ok = sum(c["correct"] for c in s["claims"])
        tot["planted"] += len(s["planted"]); tot["detected"] += det; tot["fp"] += len(s["false_positives"])
        tot["claims"] += len(s["claims"]); tot["claims_ok"] += ok
        lines.append(f"| {case} | {s['scenario']} | {det}/{len(s['planted'])} | {sev}/{len(s['planted'])} | "
                     f"{len(s['false_positives'])} | {len(s['unmatched_minor'])} | {ok}/{len(s['claims'])} |")
    lines += ["", f"Cases scored: {tot['run']}/{len(scores)}. Planted errors detected: "
                  f"{tot['detected']}/{tot['planted']}. False positives: {tot['fp']}. "
                  f"Claims classified correctly: {tot['claims_ok']}/{tot['claims']}.", "",
              "## Details", ""]
    for case, s in scores.items():
        lines.append(f"### {case} — {s['scenario']}")
        if s["status"] != "scored":
            lines += [f"Status: {s['status']}", ""]
            continue
        for p in s["planted"]:
            lines.append(f"- planted `{p['id']}`: detected={p['detected']} by {p['matched_issues']}, "
                         f"severity {p['severity_reported']} (expected {p['severity_expected']})")
        for fp in s["false_positives"]:
            lines.append(f"- FALSE POSITIVE {fp['id']} [{fp['severity']}, {fp['type']}]: {fp['problem']}")
        for m in s["unmatched_minor"]:
            lines.append(f"- minor note {m['id']} [{m['type']}]: {m['problem']}")
        for c in s["claims"]:
            lines.append(f"- claim '{c['keywords']}': reviewer {c['reviewer']} "
                         f"(accepted {c['accepted']}) → {'correct' if c['correct'] else 'INCORRECT'}")
        lines.append("")
    (res_dir / "scores.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else None))

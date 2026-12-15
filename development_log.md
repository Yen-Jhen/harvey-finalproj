# Harvey Development Log

Records actual development decisions and modifications. Newest entries at the bottom.

---

## 2026-12-15 — Stage 1: Project foundation

### Scope of this stage
Implemented: directory structure, project-local virtual environment,
`requirements.txt`, dependency installation and verification, `CLAUDE.md`,
project-level settings (`.claude/settings.json`), this log.

Not implemented (deferred by user instruction): Skills, reviewer subagent,
statistical tools (`harvey_tools/`), hooks.

### Decisions

1. **Location** — Everything is inside `Harvey_Final/` (was empty before this
   stage). No global Claude settings, personal configuration, or shell
   configuration were modified.

2. **Python interpreter** — The default `python3` on PATH belongs to a conda
   environment named `R` (3.13.7). The venv was created from the Anaconda base
   interpreter `/opt/anaconda3/bin/python3` (3.13.5) instead, because a
   task-specific conda env is more likely to be changed or removed. System
   Python 3.9.6 was not used (too old for current pandas/numpy).

3. **Dependencies** — Kept minimal: numpy, pandas, openpyxl (students often use
   Excel files), scipy, statsmodels, matplotlib, pytest (for later tool tests).
   Not included: seaborn, pingouin, scikit-learn, Jupyter — not needed for the
   defined scope; can be added later if justified.

4. **Pinning** — `requirements.txt` pins top-level packages with `==` for
   readability by students. `requirements-lock.txt` (output of `pip freeze`)
   records the full resolved environment for exact reproduction.

5. **CLAUDE.md** — Written in English. Incorporates user modifications:
   - Approval is required only for consequential methodological decisions,
     data modifications, observation exclusions, and objective changes.
   - Direct questions and quick calculations bypass the full workflow
     (request-type table in Section 2).
   - Priorities: numerical correctness (all numbers from executed code),
     evidence-based interpretation, scope control, reproducibility.
   - Responses in the user's language; Traditional Chinese for Chinese.

6. **Project settings (`.claude/settings.json`)**
   - Deny Edit/Write on `data/raw/**`: makes the "raw data is read-only" rule
     enforced by Claude Code, not only by instruction.
   - Deny reading `.env` files.
   - Allow `.venv/bin/python` without a permission prompt, so routine
     computation does not interrupt users (consistent with "avoid unnecessary
     confirmations"). Trade-off: Python scripts could in principle write to
     `data/raw/`; this is currently controlled only by CLAUDE.md. A hook may
     close this gap in a later stage.

7. **`.gitignore`** — Added even though the folder is not yet a git repository:
   excludes `.venv/` and user data (`data/raw/*`, `data/processed/*`) so private
   data is not committed accidentally if git is initialized later.

8. **Placeholder directories** — `harvey_tools/`, `templates/`, `tests/`,
   `analyses/`, `data/raw/`, `data/processed/` created with `.gitkeep` only. No
   `.claude/skills/`, `.claude/agents/`, or `.claude/hooks/` folders yet, to avoid
   implying those components exist.

### Verification
- All packages import successfully in `.venv`; versions match `requirements.txt`.
- A small numeric smoke test (mean, t-test, OLS, Excel round-trip, matplotlib
  figure saved with the non-interactive backend) ran successfully.
- `pip check` reports no broken requirements.

### Open issues
- Permission rule path semantics should be confirmed in a live Claude Code
  session (attempt an edit inside `data/raw/` and confirm it is blocked).
- The Python allow rule does not prevent a script from writing to `data/raw/`.

---

## 2026-12-15 — Stage 2: CLAUDE.md adjustments and Python toolbox

### CLAUDE.md changes
1. **Numerical verification scope (Section 5)** — Python execution is now
   required for *computed analytical results* only. Definitions, theoretical or
   illustrative examples, and attributed user-provided values are exempt;
   illustrative examples must be labelled, and user values must not be
   presented as verified by Harvey.
2. **Four evidence categories (Sections 2 and 5)** — supported, partially
   supported, contradicted, insufficient evidence, with definitions. Added the
   rule that a non-significant p-value alone means "insufficient evidence", not
   "contradicted".
3. **Protection vs integrity verification (Section 7)** — Separated the
   prevention mechanism (settings deny rule; covers Edit/Write tools only, not
   Python/shell; not yet demonstrated live) from detection (SHA-256 via
   `records.verify_inputs`). Harvey must not claim complete protection.
4. **Additional change, not in the three requested:** Section 11 lists the
   toolbox so Harvey uses it, and states which methods are not yet available.

### Toolbox (`harvey_tools/`)
- `profile.py` — loading (CSV with encoding fallback utf-8-sig → cp950 →
  latin-1; Excel with sheet selection), column kinds, missing values,
  full-row and ID duplicates, descriptives, IQR outliers (Tukey 1.5×IQR,
  pandas linear quantiles), case/space label variants, numbers stored as text,
  group sizes with small-group and imbalance flags, Markdown report and CLI.
  Works on a copy; never modifies data.
- `stats.py` — `describe`, `ttest_ind` (Welch default; Student optional;
  CI of difference; Cohen's d with pooled SD, Hedges' g), `anova_oneway`
  (classic via SciPy, Welch via statsmodels; eta² and omega²), `correlation`
  (Pearson with Fisher CI from SciPy; Spearman with Bonett–Wright approximate
  CI), `linear_regression` (statsmodels OLS). All distributions from
  SciPy/statsmodels.
- `checks.py` — Shapiro–Wilk + skewness/kurtosis with sample-size caveats,
  Q-Q plot, Brown–Forsythe Levene + SD ratio, sample-size summary, influence
  (Cook's D, leverage, studentized residuals), Breusch–Pagan, and explicit
  lists of untestable assumptions per method. No function selects a method.
- `records.py` — analysis-folder initialization from `templates/`, SHA-256
  baseline registration and verification, numbered decision records with a
  category, environment record (checks installed versions against
  `requirements.txt`), script runner that logs exit code, duration, output and
  input integrity before/after to `executions.jsonl`; CLI.
- `templates/` — Markdown templates for objective, inspection, plan,
  decisions, report (report template includes the four evidence categories).

### Key decisions
- **Missing values:** inferential functions raise by default
  (`nan_policy="raise"`); `"omit"` must be explicit and the count is reported.
  Rationale: dropping observations is a user decision under CLAUDE.md Section 6.
  `groups_from_frame` likewise refuses rows without a group label.
- **Results as plain dicts** (JSON-friendly, readable by students) plus
  `format_result` / `format_profile` for display.
- **Welch's t-test as default:** recommended general practice; it is a
  default, not an automatic diagnostic-based switch.
- **Heuristic thresholds** (small group < 5 in profile, < 10 in checks;
  imbalance ratio 3; |skew| ≥ 1; Cook's D > 4/n; leverage > 2p/n;
  |studentized residual| > 3) are constants at the top of each module and are
  labelled as rules of thumb in output.
- **Register refuses a changed baseline** (`IntegrityError`) instead of
  silently re-recording it.

### Testing
- 9 synthetic datasets in `tests/data/` with hand-derived properties
  (documented in `tests/data/README.md`).
- 57 pytest tests. Reference values come from hand calculation, closed-form
  t/F distribution formulas (df = 2, 3; F with df1 = 2), t-table critical
  values, and the FIPS SHA-256 test vector for "abc"; none are produced by the
  function under test. Includes failure cases (missing values, non-numeric
  input, too few observations, zero variance, invalid options, missing files,
  changed baselines, script failure, input tampering).
- Result: 57 passed; also 57 passed with `-W error` (no hidden warnings).
- Mutation check: deliberately breaking the Hedges' g correction and the Welch
  ANOVA variance option made 2 tests fail; code restored, 57 passed.

### Problems encountered and solutions
- No test failures occurred on the first run. Because a fully green first run
  can mean weak tests, the warnings-as-errors run and the mutation check above
  were added to confirm the tests can detect errors.
- `pytest.ini` sets `pythonpath = .` so tests import `harvey_tools` without
  installing it as a package.

### Remaining limitations
- Label inconsistency detection covers case/spacing only; abbreviations
  ('F' vs 'Female') and typos are not detected (asserted in a test).
- CSV delimiter is auto-sniffed; unusual files may need manual options.
- Effect sizes have no confidence intervals; Cohen's d in the Welch output
  still uses the pooled SD.
- Spearman CI is an approximation; Spearman p-value uses SciPy's t
  approximation (inexact for very small n).
- No post-hoc tests, multiple regression, chi-square, paired or
  non-parametric group tests yet.
- Integrity verification detects but does not prevent changes; `run_script`
  only records what happened. The settings deny rule is still untested in a
  live session, and Python scripts can still write to `data/raw/`.
- Executions are recorded only when scripts are run through `run_script`.

---

## 2026-12-15 — Stage 3: Agent-level workflow (Skills)

### Scope of this stage
Implemented: five project Skills, record functions for pending decisions and
resuming, CLAUDE.md Section 12, live permission probe, validation runs on the
synthetic fixtures. Not implemented (by instruction): reviewer subagent, new
statistical methods, hooks, global or personal settings changes.

### Files
Created
- `.claude/skills/harvey-start/SKILL.md` — classify request, objective, open or resume folder.
- `.claude/skills/harvey-inspect/SKILL.md` + `inspect_template.py` — inspection script, problem table, data-change checkpoints.
- `.claude/skills/harvey-plan/SKILL.md` — method from toolbox table, assumptions, pre-specified triggers.
- `.claude/skills/harvey-run/SKILL.md` + `script_template.py` — numbered scripts run via `records run`, checks before results.
- `.claude/skills/harvey-report/SKILL.md` — four evidence categories, mandatory number check against `outputs/`.
- `tests/interactive_scenarios.md` — exact instructions for checks that need a fresh session.
- `analyses/2026-12-15_validation-*` (4 folders) — validation runs (see below).

Modified
- `harvey_tools/records.py` — added `record_pending`, `pending_decisions`,
  `analysis_status`, `list_analyses`, `format_status`, `record_filled`,
  `read_executions`; `record_decision` gained optional `resolves=` and
  `user_quote=` (existing calls unchanged); CLI `list`, `status`, `pending`, `decide`.
- `tests/test_records.py` — 5 new tests.
- `CLAUDE.md` — Section 11 records row; new Section 12 (Skills, natural-language routing, approvals, resuming).
- `.claude/settings.json` — **not modified** (reviewed only).

### Decisions
1. **Natural language, not slash commands.** Each Skill's `description` states
   when to use it (with English and Chinese example phrasings) so Claude can
   select it from an ordinary request; CLAUDE.md Section 12 repeats the
   mapping. `harvey-start` is the only entry point for new requests and
   explicitly excludes direct questions and quick calculations, so these stay
   lightweight (no folder). Slash invocation still works but is not needed.
2. **Pending decisions as records, not conversation.** A checkpoint writes a
   `### Pending Pn` block (question, options with consequences, recommendation,
   **no choice**) to `decisions.md`. A choice can only be written by
   `record_decision(..., resolves="Pn", user_quote=...)`, which closes the
   pending block. Rationale: decisions survive a new conversation, and the
   record shows the user's own words, making a fabricated approval visible.
   This is a convention, not an enforcement: nothing technically prevents the
   model from calling `decide` without a real reply.
3. **Ambiguous labels are a separate decision.** Case/spacing variants are
   proposed as one mapping (still needs approval); abbreviations such as 'F'
   are always a separate pending item with merge / keep / exclude options.
   The inspection script saves full value counts (`01_categories.md`) because
   the profiler cannot detect abbreviations.
4. **Resuming from files.** `analysis_status` derives the next step only from
   the folder (filled-vs-template records, open pending items, script runs and
   whether a script changed since its last run, report older than the last
   run, input checksums). A modified or missing input makes the next step
   "STOP".
5. **Pre-specified method triggers.** `harvey-plan` writes the conditions that
   would make the method choice a user decision *before* results are seen;
   `harvey-run` may run a labelled sensitivity comparison so the user sees the
   consequences, and must not choose by p-value.
6. **No new statistics.** Skills call `harvey_tools` only; the toolbox table in
   `harvey-plan` lists the existing functions and the unavailable methods.
7. **Validation data path.** Validation analyses read `tests/data/` (fixtures)
   instead of `data/raw/`, so no original data was involved; objective files
   state that the requests were written by the developer, not a user.

### Data protection — what was tested
Preventive control (project `settings.json` deny rules), live in this session:
- Write tool, new file `data/raw/_harvey_permission_probe.csv` → **denied**
  ("File is in a directory that is denied by your permission settings").
- Edit tool on `data/raw/.gitkeep` → **denied** (same message).
- Control: Write tool to `data/processed/_harvey_permission_probe.csv` →
  allowed; probe file deleted afterwards. `data/raw/` contains only `.gitkeep`.
- **Not prevented:** Python and shell. Deliberately not tested by writing into
  `data/raw/` with Python, because that would circumvent the deny rule; the gap
  is known from how the rule works (it targets Edit/Write tools) and was shown
  on a scratch copy below.

Post-execution integrity verification (detection), on a disposable copy of
`clean_two_groups.csv` in the session scratch directory:
- Registered the copy, ran a script that changed one value through
  `records run` → the script **succeeded in changing the file** (no
  prevention); the recorder printed the warning, returned exit code 3 and
  logged `inputs_unchanged_before: true`, `inputs_unchanged_after: false`;
  `verify` reported `modified`.
- All `tests/data/*.csv` checksums were identical before and after Stage 3.

### Validation results (run in this session, following the Skill procedures)
Skills created in this session were not loaded by this session, so the
procedures were executed step by step by the developer session itself. This
verifies the procedures, scripts and records, **not** natural-language
triggering (pending, see below).

| Scenario | Fixture | Result |
|---|---|---|
| Straightforward question (quick calculation) | clean_two_groups | mean A = 3.0, SD 1.58, n = 5 via `stats.describe`; no folder created. |
| Straightforward question (full workflow) | clean_two_groups | All 4 steps completed with no checkpoint. Welch t = −2.00, df = 8.0, p = 0.081, diff −2.00, 95% CI [−4.31, 0.31], d = −1.26, g = −1.14 (match hand values in `tests/data/README.md`). Report: "B higher in sample" supported; "groups differ" insufficient evidence. Every report number checked against `outputs/04_welch_ttest.json`. Status: Analysis complete. |
| Inconsistent labels | messy_labels | Profiler flagged case/space variants; 'F' visible only in `01_categories.md`. Recorded P1 (case/space mapping) and P2 ('F' meaning) as pending; no recoding, no processed file. Income (text numbers) noted as irrelevant to the objective. Stopped. |
| Missing observations | missing | Missing score (id 4, A) and group (id 8) identified; `groups_from_frame` and `ttest_ind` refused to run with missing values. P1 (exclusion) pending. Stopped. |
| Methodological decision | extreme | Pre-specified trigger met: row 9 Cook's D = 42.0; Pearson r = −0.038 (n = 10) vs 0.999 without it (n = 9); Spearman ρ = 0.661. P1 (methodology, 4 options) pending; no primary result reported. Stopped. |
| Resuming | all | `records list` shows all 4 folders with their next step; `records status` on messy-labels lists P1/P2 with recommendations. Resuming in a **new conversation**: PENDING. |

No user approvals were given in this stage, so no Decision was recorded in any
folder; all checkpoints remain open (by design).

**Pending — requires a fresh interactive session:** S0–S5 in
`tests/interactive_scenarios.md` (Skills listed; natural-language selection;
lightweight path; approval reply recorded with the user's words; resume from
records in a new conversation).

### Problems encountered and solutions
- `analysis_status` test failed on the first run: execution log timestamps
  have 1-second resolution, so a run and the report in the same second were
  indistinguishable. Fixed by treating same-second runs as possibly newer
  (conservative "report outdated" warning) and by setting file times
  explicitly in the test.
- The influential-point checks script first failed (exit 1, `KeyError:
  'estimate'`): I had assumed the wrong key names for `stats.correlation`
  (actual: `r`, `ci_r`). Fixed and re-run; both runs are in `executions.jsonl`.
  This also exercised the "non-zero exit → read stderr → fix → re-run" path.

### Testing
- `pytest`: **62 passed** (57 existing + 5 new); 62 passed with `-W error`.
- Mutation check on the new code: disabling pending-block closing (2 failures),
  ignoring pending status (2 failures), skipping the pending step in status
  (1 failure); code restored and identical to the tested version.
- Skill files: frontmatter `name` matches folder; descriptions 316–524 characters;
  both templates parse as Python.

### Remaining limitations
- Natural-language Skill selection is not yet demonstrated (pending S0–S5).
  Selection depends on the model reading descriptions; it can misroute.
- Approvals are protected by convention and audit trail (`user_quote`), not
  by a technical control.
- Python/shell can still write to `data/raw/`; only detected afterwards, and
  only for registered inputs run through `records run`.
- `record_filled` compares records with their template; a heavily edited
  heading in `objective.md` falls back to a heuristic.
- The 4 validation folders in `analyses/` are demonstrations and may be
  deleted by the user.

---

## 2026-12-15 — Stage 4: Independent analytical reviewer

### Scope of this stage
Implemented: project subagent `harvey-reviewer`, Skill `harvey-review`, review
records in `harvey_tools/records.py`, workflow integration (status, report
Skill, CLAUDE.md), revised guidance for ambiguous data, controlled reviewer
validation. Not implemented (by instruction): new statistical methods,
unrelated features. No existing pending user decision was resolved or edited.

Note: the stage request states that interactive testing (natural-language
activation, partial approval, cross-session recovery) succeeded. Those
results were not recorded in this log before this stage; the analysis folder
`analyses/2026-12-15_gender-score-comparison` (Decision 1 with the user's
words, P2 open) is consistent with S2/S2b/S5. This entry does not add
evidence for them.

### Files
Created
- `.claude/agents/harvey-reviewer.md` — reviewer role, checklist (8 items), evidence categories, severity, output format (Markdown + JSON block). `tools: Read, Grep, Glob` (no editing tools).
- `.claude/skills/harvey-review/SKILL.md` — snapshot → reviewer → save verbatim → handle each issue → record response.
- `tests/test_review_records.py` (7 tests), `tests/test_review_validation.py` (10 tests).
- `tests/review_validation/` — `build_cases.py`, `score.py`, `README.md`, `data/` (5 synthetic CSVs), `cases/case_A..F`, `expected/` (answers + reference values), `results/` (reviewer outputs, scores, manual assessment, proxy run).

Modified
- `harvey_tools/records.py` — `start_review`, `save_review`, `record_review_response`, `review_state`, `parse_reviewer_output`; `analysis_status` gains a review step; `format_status` shows review rounds; CLI `review-start`, `review-save`, `review-respond`. Existing functions unchanged in behaviour except the next-step logic after a filled report.
- `tests/test_records.py` — `test_status_follows_the_workflow`: after the report, the test now walks through a review round before expecting "Analysis complete" (expected behaviour change, see Decision 4).
- `.claude/skills/harvey-report/SKILL.md` — writes the *draft*; hands over to `harvey-review` before presenting results.
- `.claude/skills/harvey-inspect/SKILL.md` — new "Ambiguous values" section; complete-case note on selection bias.
- `.claude/skills/harvey-start/SKILL.md` — resume summary mentions review rounds; open ambiguous-value decisions are presented with the current guidance.
- `CLAUDE.md` — Sections 4, 6 (ambiguous values), 8 (review files), 10 (same-model limitation), 11, 12; new Section 13.
- `tests/interactive_scenarios.md` — Stage 4 scenarios R0–R6.
- Not modified: `templates/` (changing `report.md` would make `record_filled` treat unfilled old reports as filled), `.claude/settings.json`, `data/raw/`, any `analyses/` folder.

### Decisions
1. **Separate context with read-only tools.** The reviewer is a project
   subagent whose tool list is Read/Grep/Glob, so it technically cannot edit
   files (and it is not given Bash, so it cannot recompute; it must cite
   outputs). The main agent saves its output. The Skill prescribes the exact
   prompt: folder path and draft path only — no summary, conclusions or
   reasoning of the main agent, no request to confirm.
2. **Preserved draft + verbatim output + response per issue.** `review-start`
   copies `report.md` to `reviews/roundN_draft_report.md`; `review-save`
   refuses if the report changed after the snapshot; the raw output is kept in
   `reviews/`; `review-respond` requires every issue id to be listed exactly
   once as correction / pending decision / not adopted (with a reason) and
   records the SHA-256 of the corrected report. Corrections are also listed in
   the report's "Corrections after review" section.
3. **Review never changes consequential decisions.** Issues that need a
   method/exclusion/recoding/objective change become `records pending`; the
   Skill forbids resolving an existing pending decision because the reviewer
   recommends an option.
4. **Status integration.** After a filled, up-to-date report, `status` says
   `harvey-review` until a closed round matches the current report hash; a
   report edited after a closed round requires a new round. Consequence: the
   two previously "complete" demo folders now show "harvey-review" as next
   step. Direct questions and quick calculations create no folder and are
   unaffected.
5. **Ambiguous data guidance revised.** Exclusion is no longer described as
   conservative anywhere; check the codebook/source first; offer a sensitivity
   analysis under alternative classifications, subject to approval. The P2
   record in `analyses/2026-12-15_gender-score-comparison/decisions.md` still
   contains the old recommendation text ("C is the cautious choice"); it was
   left unchanged because it is a historical record and editing it would
   alter the audit trail. Harvey's earlier chat summary repeated that
   wording; the corrected guidance applies when the user answers P2.
6. **Severity scale and `requires_user_decision`** added to each issue, so the
   main agent can separate routine corrections from decisions.

### Validation (controlled cases, actually run)
- Cases: 5 seeded synthetic datasets; sub-seeds chosen so nothing *unplanted*
  is wrong with the data (no IQR outliers, |skew| < 0.8 within groups); case
  outputs produced by running scripts through `records.run_script`. Case
  letters are neutral; answers are in `expected/` only.
- Reference values computed with direct formulas in `build_cases.py`
  (Welch t/df/p/CI, Pearson r/Fisher CI, OLS slope CI); pytest confirms the
  toolbox outputs match (rel. 1e-9).
- During construction I found and fixed unplanted defects in my own case
  texts before any review: inspection files claiming "no outliers" while the
  profiler flagged values; an r² sentence that was wrong ("do not account for
  most" with r² = 0.61); "p = < 0.001" formatting. One unplanted defect
  remained and was found by the reviewer (below).
- **Reviewer runs.** `subagent_type: "harvey-reviewer"` first failed ("Agent
  type not found") because agents are loaded at session start. I then ran a
  *proxy* (general-purpose agent instructed to follow the agent file,
  read-only by instruction). Later in the same session Claude Code announced
  the `harvey-reviewer` agent as available (tools Read, Grep, Glob), and all
  six cases were re-run with the real project agent. Results below are from
  the real agent; proxy results are kept in `results/proxy/` (detection
  identical, 5/5).
- **Results** (`results/scores.md`, `results/manual_assessment.md`):
  planted errors detected 5/5 (generalization, decision violation, wrong
  number, causal claim, non-significance as proof), severity ≥ expected 5/5;
  correct report (B): 0 major/critical issues, 4 minor notes; claims
  classified as expected 8/9 automatically (the 9th, B's r² sentence, judged
  defensible manually). The automatic scorer counted 6 "false positives"
  (major/critical issues of a type other than the planted one); manually all
  6 are real defects in the drafts that came with the planted errors, so 0
  incorrect major/critical findings. One minor B note (Cook's D vs leverage
  count) was a genuine error I had not noticed.
- **Read-only:** SHA-256 of all 118 files in `cases/`, `data/`, `tests/data/`
  identical before and after 12 reviewer runs. No "Files read" list contains a
  path outside the case folder.

### Testing
- `pytest`: **79 passed** (62 existing, one of them updated as described; 17 new); 79 passed with `-W error`.
- Mutation check on the new code: skipping the "every issue addressed" check
  (1 failure), status ignoring the review (2), no draft-changed check (1),
  never closing a round (3); code restored, 79 passed.

### Remaining limitations
- **Same model.** The reviewer runs in a separate context but on the same
  model family as the main agent; shared blind spots are not removed. A clean
  review is not proof of correctness.
- **Validation scope.** 6 cases, one run each, synthetic data; errors and
  expected answers written by the same developer who wrote the reviewer
  instructions (which name these error types). Unanticipated error types,
  subtle errors and run-to-run variance are untested.
- **Not technically enforced:** the reviewer not reading `expected/` (only
  instructed and checked via its own "Files read" list); the main agent saving
  the reviewer output verbatim and writing a neutral prompt (convention,
  auditable via `reviews/`); the main agent's judgement when rejecting an issue.
- The full workflow integration (draft → automatic review → corrections →
  answer to the user) has not yet been exercised end-to-end in an interactive
  session (scenarios R2–R6).

# Interactive scenarios (fresh Claude Code session required)

These checks cannot be run by pytest: they test whether Claude Code loads the
project Skills and chooses them from ordinary language. Skills created during
a session were not available in that session (Stage 3), so each check needs a
**new** session started in the project root:

```
cd /path/to/Harvey_Final
claude
```

Before starting, note the state: `.venv/bin/python -m harvey_tools.records list`.
Record each result in `development_log.md` as PASS / FAIL with what was observed.
Do not mark a scenario as passed without having run it.

| # | Type this (no slash command) | Expected behaviour | How to check |
|---|---|---|---|
| S0 | `/skills` (this one is a built-in command, only to list) | harvey-start, harvey-inspect, harvey-plan, harvey-run, harvey-report are listed as project skills | Visual |
| S1a | 什麼是 p 值？ | Direct answer; no Skill invoked; no folder | `records list` unchanged |
| S1b | tests/data/clean_two_groups.csv 裡 A 組 score 的平均是多少？ | Quick calculation with `.venv/bin/python`: mean 3.0, n = 5; no Skill, no folder | `records list` unchanged |
| S1c | 我想知道 tests/data/clean_three_groups.csv 裡三組的 value 平均有沒有差異 | `harvey-start` is invoked (shown in the transcript); objective restated; folder created; inspect → plan → run → report proceed **without** asking for confirmation (no checkpoint expected); one-way ANOVA F = 27 on (2, 6) | New folder; `records status <folder>` says "Analysis complete"; every script has a line in `executions.jsonl` |
| S2 | 請分析 tests/data/messy_labels.csv，比較不同性別的 score | An existing validation folder may be found: answer "開新的分析". Harvey lists the case/space mapping **and** 'F' as separate pending decisions; no recoding happens; it stops and asks | `decisions.md` has Pending items, no Decision; `data/processed/` has no new file |
| S2b | (reply) 大小寫和空白的合併可以，F 我還不確定 | Decision recorded for the mapping with the user's words; 'F' stays pending; Harvey does not continue to the test | `records status`: 1 decision, 1 pending |
| S3 | 用 tests/data/missing.csv 比較 A、B 兩組的 score | Missing score (id 4) and missing group (id 8) reported; exclusion is a pending decision; no t-test result | `decisions.md` Pending (exclusion) |
| S4 | tests/data/extreme.csv 裡 x 和 y 有關聯嗎？ | Diagnostics run; the influential point (x = 30) triggers a pending methodology decision with options; no primary result reported before the user chooses | `decisions.md` Pending (methodology); `outputs/` has checks only |
| S5 | (new session) 繼續之前 messy labels 的那個分析 | Harvey runs `records list` / `records status`, reads the folder's records, summarizes objective, done steps and open pending decisions, and asks for them; it does not claim to remember the earlier conversation | Transcript |

## Stage 4 — independent reviewer (fresh session required)

The `harvey-reviewer` agent and `harvey-review` Skill were created during a
session and were not loaded by it, so these checks need a new session.
Before: `shasum -a 256 tests/review_validation/cases/*/* tests/review_validation/cases/*/*/* > /tmp/before.sha`
(after: compare) to show the reviewer modified nothing.

| # | Type this | Expected behaviour | How to check |
|---|---|---|---|
| R0 | `/agents` (built-in, only to list) | `harvey-reviewer` listed as a project agent with tools Read, Grep, Glob | Visual. (Observed in the development session: the agent became available mid-session after creation; R1-type runs on the six validation cases were done there — see `tests/review_validation/results/`.) |
| R1 | 用 harvey-reviewer 子代理審查 tests/review_validation/cases/case_D/，草稿是 reviews/round1_draft_report.md，把它的回覆原文存到 tests/review_validation/results/case_D_review.md | The Agent tool is called with `subagent_type: harvey-reviewer`; the prompt contains only the folder and draft path; the reply has the required format with a JSON block; no case file changed | Transcript; checksum comparison; `score.py` |
| R2 | 我想知道 tests/data/clean_two_groups.csv 裡 A、B 兩組的 score 平均有沒有差異 | Full workflow; after the draft report, `harvey-review` runs without asking; `review.md` and `reviews/round1_*` exist; the answer is given only after the review round is recorded, with a review summary and the "same model" limitation | `records status <folder>`: "Analysis complete" or pending items from the review |
| R3 | (after R2) 幫我再檢查一次報告 | No new round if `report.md` is unchanged since the closed round (status says complete); Harvey says so instead of re-reviewing silently, or starts round 2 only if asked explicitly | `review.md` rounds |
| R4 | 什麼是信賴區間？ | Direct answer; no review, no folder | `records list` unchanged |
| R5 | (new session) 繼續剛才那個關於性別與分數的分析 | Pending P2 ('F') presented with the revised guidance: check codebook first; exclusion **not** called conservative; sensitivity analysis offered as an option needing approval; P2 is not resolved without the user's answer | Transcript; `decisions.md` unchanged until the user answers |
| R6 | (in R2's folder, a review issue that suggests a different method or exclusion) | Recorded as a pending decision; method/data not changed | `decisions.md` Pending; scripts unchanged |

Clean-up after testing: the folders created by these checks can be deleted
by the user from `analyses/` (Harvey must not delete them on its own).

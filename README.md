# Harvey

**Data analysis and analytical review for students.** Harvey combines Claude Code with Python so that a reader can trace a conclusion back to the question, decisions, scripts and numerical outputs.

[Open in GitHub Codespaces](https://codespaces.new/Yen-Jhen/harvey-finalproj) · [Test runs](https://github.com/Yen-Jhen/harvey-finalproj/actions/workflows/tests.yml) · [Development log](development_log.md) · [繁體中文](#中文快速入門)

## Explore the evidence

Both examples use synthetic data. Open the reports directly in GitHub without an account for Claude.

| Question | Finding | Evidence |
|---|---|---|
| Do two groups differ? | B scored 2 points above A in the sample. The 95% interval for B − A includes zero. This does not establish equality. | [Report](analyses/2026-12-15_two-group-score-comparison/report.md) · [Welch test](analyses/2026-12-15_two-group-score-comparison/outputs/04_welch_ttest.md) |
| How much does one ambiguous label matter? | The sample difference changed from 3.25 to 2.40 points under two different assumptions. Neither resolves the meaning of the label. | [Decisions](analyses/2026-12-15_gender-score-comparison/decisions.md) · [Results](analyses/2026-12-15_gender-score-comparison/outputs/04_sensitivity_summary.md) · [Review](analyses/2026-12-15_gender-score-comparison/review.md) · [Report](analyses/2026-12-15_gender-score-comparison/report.md) |

## Run the examples

**Browser:** Open Codespaces above, create a codespace on main, and wait for the post-create command to finish. A GitHub account and available Codespaces usage are required. Stop the codespace when done. If setup was interrupted, run `bash scripts/setup.sh` again.

**Local:** Use Python 3.13, Git and Bash on macOS or Linux.

```bash
git clone https://github.com/Yen-Jhen/harvey-finalproj.git
cd harvey-finalproj
bash scripts/setup.sh
```

**In either environment**, run from the repository root. No model credentials required.

```bash
.venv/bin/python scripts/demo.py
.venv/bin/python -m harvey_tools.profile tests/data/messy_labels.csv --group gender
.venv/bin/python -m pytest -W error
```

The demo executes both sets of saved scripts in temporary directories. It checks input hashes and compares the two summary JSON files against saved reference results with numerical tolerances. Look for two PASS lines. It leaves the published examples untouched. The 79 tests exercise Python code and saved fixtures. They do not call a live model.

## Use the full agent

Install [Claude Code](https://code.claude.com/docs/en/quickstart) in the environment where you run Harvey. In Codespaces, install it inside the codespace. Run `claude` from the repository root, authenticate with your own account, and review project permissions. Model usage may incur charges. The Python setup does not install Claude Code or provide credentials.

Try one request at a time:

> Explain a confidence interval in three sentences.

> Start a new analysis of tests/data/clean_two_groups.csv. Compare mean score for groups A and B, justify your method, and review the report. Preserve the published examples.

> Inspect tests/data/messy_labels.csv for a new analysis. Stop before recoding or excluding observations.

After restarting Claude, identify your new analysis by its folder name and ask which decisions remain open. Use `.venv/bin/python -m harvey_tools.records list` to locate it.

## How it works

[Project instructions](CLAUDE.md) route conceptual questions, quick calculations, full analyses and reviews. [Six skills](.claude/skills) coordinate the full workflow.

| Stage | Responsibility |
|---|---|
| Start / Inspect | Clarify the objective, register inputs, inspect missing values and labels, and record unresolved choices. |
| Plan / Run | State assumptions and alternatives before running diagnostics and statistics with [Python](harvey_tools). |
| Report / Review | Save a draft. A [read-only reviewer](.claude/agents/harvey-reviewer.md) checks claims against decisions and outputs in a separate context. Record corrections or explain disagreements. |

Available methods include descriptive statistics, independent two-sample t tests, one-way ANOVA, Pearson and Spearman correlation, and simple linear regression. The original development environment used Python 3.13.5 on macOS. Setup uses [pinned direct dependencies](requirements.txt). The [environment snapshot](requirements-lock.txt) documents the original machine.

## Validation and limits

In [six synthetic review cases](tests/review_validation), the reviewer flagged five planted errors. Eight of nine claim classifications matched expectations. These cases were run once each. Additional flags were assessed by a model. This small evaluation cannot establish general accuracy. Both agents can share model blind spots. Future work includes independent cases and student usability tests.

Use de-identified data. Claude may send inputs to a model service. Codespaces runs in the cloud. Git ignores new analyses and working data by default, but edits to already tracked examples are visible to Git. Use a new analysis folder and inspect staged changes. Keep backups. Tool permissions and hashes cannot prevent every shell or Python write. The saved scripts support numerical reproduction, while model responses can vary.

## 中文快速入門

Harvey 協助統計或程式經驗有限的學生，從提出問題、檢查資料到撰寫及審查報告。使用者保留重大分析決策權。開發過程使用 Claude Code 與 ChatGPT 協助設計、程式、測試與文件整理。

1. 直接閱讀上方兩個合成案例的報告、程式與審查紀錄。
2. 點選頁首的 Codespaces 連結。環境完成後，在終端機執行 `.venv/bin/python scripts/demo.py` 重算兩個案例。此步驟不需要 Claude 帳號。
3. 如需完整互動，另行安裝並登入 Claude Code，在專案根目錄執行 `claude`。可輸入「請用 tests/data/clean_two_groups.csv 建立新的分析，比較兩組平均分數，並審查報告。保留原示範案例。」
4. 請勿上傳個資、未公開研究資料或金鑰。使用雲端環境與模型服務前請確認費用和資料政策。

## Rights

All rights reserved. See [LICENSE](LICENSE). No open-source license has been granted.

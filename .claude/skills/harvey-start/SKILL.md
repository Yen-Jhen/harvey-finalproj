---
name: harvey-start
description: Entry point of Harvey's analysis workflow. Use when the user asks a data-analysis question that needs a real analysis of a dataset (compare groups, test an association, describe a dataset for a report, "does X affect / differ / relate to Y in my data"), in any language (e.g. 「幫我分析…」「A 組和 B 組的成績有沒有差異」), or asks to continue, resume or check the status of an earlier analysis (「繼續上次的分析」). Do NOT use for conceptual questions (what is a p-value), single quick calculations (the mean of one column), or error-message questions.
---

# harvey-start — classify, set the objective, open or resume an analysis folder

## Responsibility
Decide whether the request needs the analytical workflow at all. If it does,
either **resume** an existing analysis from its saved records or **open** a new
one: agree on the objective, create the folder, register input checksums and
record the environment. Hand over to `harvey-inspect`.

## Inputs required
- The user's request (natural language).
- For a new analysis: the dataset path(s). If none is given, list
  `data/raw/` and ask which file to use. Test fixtures in `tests/data/` may be
  used for demonstrations.

## Procedure

### 0. Classify the request (CLAUDE.md Section 2)
| Type | Action |
|---|---|
| Direct question | Answer directly. Stop using this skill. No folder. |
| Quick calculation | Compute with `.venv/bin/python` (prefer `harvey_tools`), report the value, n and how it was computed. No folder. If it turns out to need inference or a decision checkpoint, offer to open a formal analysis. |
| Review of the user's claims | Follow CLAUDE.md Section 5 (four evidence categories). |
| Analysis or resume | Continue below. |

### 1. Look for an existing analysis (always, before creating one)
```
.venv/bin/python -m harvey_tools.records list
```
- If the user asks to continue/resume, or an existing folder clearly matches
  the same data and question → go to **Resume**.
- If one *might* match, ask one question: resume it or start a new analysis.

### 2a. Resume (do not rely on conversational memory)
1. `.venv/bin/python -m harvey_tools.records status analyses/<dir>`
2. Read, in order: `objective.md`, `inspection.md`, `plan.md`,
   `decisions.md`, every script in `scripts/`, the files in `outputs/`
   (open the `.md` outputs; `.json` outputs when exact values are needed),
   and `report.md` if filled.
3. If `inputs_unchanged` is `False`: **stop**. Tell the user which file is
   modified or missing (status output) and do not continue until they decide.
4. Summarize for the user in 5–8 lines: objective, data, what has been done,
   decisions already made (Decision n), **open pending decisions (Pn)** with
   their options, review rounds (if any) and the suggested next step from
   `status`. When presenting an open pending decision about an ambiguous
   value, use the current guidance in `harvey-inspect` ("Ambiguous values"),
   even if the recommendation stored in `decisions.md` is older.
5. If pending decisions are open, ask the user to decide them now
   (see "Decision checkpoints" in `harvey-inspect`). Otherwise continue with
   the skill named by the next step.

### 2b. New analysis
1. Restate the objective in 1–2 sentences: outcome variable, explanatory
   variable(s)/groups, population or subset, question type (description /
   comparison / association / prediction).
2. If the request is ambiguous in a way that changes the analysis, ask **one**
   focused question. Otherwise state your interpretation and proceed.
3. Check scope (CLAUDE.md Section 3): methods beyond Harvey's scope → say so;
   causal wording on observational data → reframe as association and say why.
4. Create the folder (topic in short English, ASCII):
   ```
   .venv/bin/python -m harvey_tools.records init "<short english topic>"
   ```
5. Fill `objective.md` (replace the template sections; keep the headings).
6. Register inputs and record the environment:
   ```
   .venv/bin/python -m harvey_tools.records register analyses/<dir> <data file(s)>
   .venv/bin/python -m harvey_tools.records env analyses/<dir>
   ```
7. Privacy reminder (one sentence): data shown to Harvey is processed by the
   model provider; identifying columns should be removed or anonymized first.
8. Continue with `harvey-inspect` in the same turn (no confirmation needed).

## Decision checkpoints
- **Objective changes** (narrowing, broadening, reframing — including
  "causes" → "is associated with" if the user insists on the causal framing,
  or switching the outcome variable) need explicit user approval. Record the
  open question with `records pending ... --category objective` and ask.
- Choosing the folder name, registering inputs and recording the environment
  are routine: do not ask.

## Expected outputs
- No files for direct questions or quick calculations.
- New analysis: `analyses/YYYY-MM-DD_topic/` with filled `objective.md`,
  `inputs.json`, `environment.json`.
- Resume: a status summary to the user; no files changed.

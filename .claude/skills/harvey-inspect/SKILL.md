---
name: harvey-inspect
description: Data inspection step of a Harvey analysis. Use after harvey-start has recorded an objective, or when the user asks to check a dataset for problems before analysing it (missing values, duplicates, outliers, inconsistent category labels such as 'Male'/'male'/'F', numbers stored as text, small groups). Reports problems and proposes handling; never modifies, recodes or drops data without explicit approval.
---

# harvey-inspect — find data problems, propose handling, stop at decisions

## Responsibility
Inspect the registered data for problems relevant to the objective, record
them in `inspection.md` with their likely impact, and turn every problem whose
handling would change data values or remove observations into a **pending
decision** for the user. This skill never changes data.

## Inputs required
- An analysis folder with a filled `objective.md` and registered inputs.
  If missing, run `harvey-start` first.
- The variables named in the objective (outcome, groups/predictors, ID columns).

## Procedure
1. Write `scripts/01_inspect.py` by copying `.claude/skills/harvey-inspect/inspect_template.py`
   and filling in `DATA`, `GROUP_COLS`, `ID_COLS` and the docstring. It must:
   - load the data with `harvey_tools.profile.load_data`;
   - run `profile_dataset(df, group_cols=[...], id_cols=[...])`;
   - save `outputs/01_profile.md` (`format_profile`) and `outputs/01_profile.json`;
   - save the full value counts of every categorical column used by the
     objective (including missing labels) to `outputs/01_categories.md`, so
     abbreviations and typos the profiler cannot detect are visible;
   - not modify, recode or drop anything.
2. Run it through the recorder (routine, no confirmation):
   ```
   .venv/bin/python -m harvey_tools.records run analyses/<dir> analyses/<dir>/scripts/01_inspect.py
   ```
3. Read the outputs. Check in addition: do the objective's variables exist with
   plausible types? Impossible values (e.g. negative ages, scores > max)?
   Identifying columns (names, student IDs, emails)? Group sizes adequate?
4. Fill `inspection.md`: one table row per problem with column, affected rows
   (count), likely impact on *this* objective, and handling
   (`pending Pn` / `Decision n` / `none needed`). Cite the output file.
5. Classify each problem:
   - **No data change needed** (e.g. an unused column has missing values) →
     note it; no question.
   - **Needs a data modification or exclusion** → pending decision (below).
6. Report to the user: a short list of problems by impact, then the
   decision(s) needed. Then stop and wait if any decision is pending;
   otherwise continue with `harvey-plan`.

## Decision checkpoints (CLAUDE.md Section 6)
These always need explicit approval, even when the fix looks obvious:
- **Recoding / merging category labels.** Case or spacing variants
  ('Male', 'male', ' Male') may be proposed as one mapping, but still need
  approval. **Ambiguous labels** (abbreviations such as 'F', 'M', typos,
  'Other'/'Unknown') must be listed as separate options and **never merged
  silently or bundled into the obvious mapping**; see "Ambiguous values"
  below for the options and the recommendation.
- **Converting values** (numbers stored as text such as "1,200", unit changes).
- **Excluding rows**: missing outcome or group, duplicates, outliers,
  impossible values. State how many rows and from which groups.
- **Imputing** missing values (Harvey normally recommends against imputation
  at this level; complete-case analysis with the count reported is the usual
  recommendation, stating that it assumes the excluded rows do not differ
  systematically from the rest, and which groups they come from).

### Ambiguous values (labels, codes, categories of unknown meaning)
- **First recommendation: check the codebook, data dictionary or the person
  who collected the data.** The meaning of a value is a fact about the data
  collection, not something Harvey can infer.
- **Excluding is not "the conservative choice".** Dropping an ambiguous row is
  itself a classification decision: it removes information and can introduce
  selection bias (the excluded rows may differ systematically, e.g. all from
  one group or one data-entry source), and it changes n. Never describe
  exclusion as safe, neutral, cautious or conservative.
- Options to present (each with its consequence on n and groups):
  merge into the most likely category (only if the source confirms the
  meaning), keep as a separate category (usually too small to compare),
  treat as missing / exclude (state the selection-bias risk), and, when the
  meaning stays unknown and the classification could matter, a
  **sensitivity analysis**: run the planned analysis under each plausible
  classification (e.g. 'F' merged into Female vs excluded) and report whether
  the conclusion changes. The sensitivity analysis also needs the user's
  approval, including which classification is reported as primary.
- If the meaning cannot be confirmed, recommend the sensitivity analysis
  (when the number of ambiguous rows could change a result) rather than
  presenting exclusion as the default.
- Existing pending decisions recorded under older guidance are not changed or
  resolved here; when the user answers one, present the options above.

For each checkpoint:
1. Record it — this writes the question and options, never a choice:
   ```
   .venv/bin/python -m harvey_tools.records pending analyses/<dir> \
     --category "data modification" --question "..." \
     --option "A: ... → consequence" --option "B: ... → consequence" \
     --recommendation "... because ..."
   ```
   Categories: `data modification`, `exclusion`, `methodology`, `objective`.
2. Ask the user, one numbered item per pending id, each with options,
   consequences and your recommendation. Several items may be asked together.
3. **Wait for the user's reply.** Never assume approval, never treat silence
   or an unrelated reply as approval, and never write a choice the user did
   not make. If the reply is unclear, ask again.
4. When the user has answered, record it with their own words:
   ```
   .venv/bin/python -m harvey_tools.records decide analyses/<dir> --resolves P1 \
     --category "data modification" --question "..." --option "..." --option "..." \
     --choice "..." --reason "..." --user-quote "<the user's words>"
   ```
5. Apply approved changes only in a script `scripts/02_clean.py` that reads
   the raw file and writes `data/processed/<analysis-folder-name>_clean.csv`,
   with comments citing the Decision number. Run it via `records run`.
   Never write to `data/raw/`.

## Expected outputs
- `scripts/01_inspect.py`, `outputs/01_profile.md`, `outputs/01_profile.json`,
  `outputs/01_categories.md`, filled `inspection.md`.
- Pending decisions in `decisions.md` (if any); after approval, Decisions and
  `scripts/02_clean.py` with its processed file.

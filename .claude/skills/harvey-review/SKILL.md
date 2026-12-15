---
name: harvey-review
description: Independent review step of a Harvey analysis, run after harvey-report has written a draft report.md and before the report is presented as final. Sends the analysis folder to the read-only harvey-reviewer subagent (separate context), saves its structured review to review.md, then handles each issue (correct, raise a pending user decision, or record why not adopted). Also use when the user asks to double-check or independently review a finished Harvey analysis (「幫我再檢查一次報告」). Not for direct questions or quick calculations.
---

# harvey-review — independent review of the draft report

## Responsibility
Get an independent check of the draft `report.md` from the `harvey-reviewer`
subagent, record it verbatim in `review.md`, and respond to every issue
without overriding the user's decisions. The reviewed draft is preserved; all
corrections are documented.

## Inputs required
- `records status` shows next step `harvey-review` (draft report filled, newer
  than the last run, no open pending decisions, inputs unchanged).
- Direct questions and quick calculations are never reviewed this way (no folder).

## Procedure
1. **Preserve the draft** (routine):
   ```
   .venv/bin/python -m harvey_tools.records review-start analyses/<dir>
   ```
   It prints the round number N and the snapshot `analyses/<dir>/reviews/roundN_draft_report.md`.
2. **Call the reviewer** with the Agent tool, `subagent_type: "harvey-reviewer"`.
   The prompt contains **only** the following (fill in the paths; nothing else):
   > Review the Harvey analysis in folder `analyses/<dir>/`. The draft report
   > to review is `analyses/<dir>/reviews/roundN_draft_report.md`. Read the
   > folder's files yourself and follow your instructions and output format.

   Do **not** add your summary of the results, your conclusions, your reasoning,
   what you expect to be wrong or right, or a request to confirm the report.
   The reviewer must form its judgement from the files.
   If the `harvey-reviewer` agent type is not available in this session, stop
   and tell the user (agents are loaded when a session starts); do not
   substitute a review written by yourself and do not label one as independent.
3. **Save its final message verbatim** with the Write tool to
   `analyses/<dir>/reviews/roundN_reviewer_output.md` (no edits, no
   summarizing), then:
   ```
   .venv/bin/python -m harvey_tools.records review-save analyses/<dir> --round N \
     --reviewer-output analyses/<dir>/reviews/roundN_reviewer_output.md
   ```
   If it reports that the structured JSON block is missing, still continue,
   but tell the user the review was not in the standard format.
4. **Assess each issue yourself** against the files (the reviewer can be
   wrong too). Sort each issue into exactly one group:
   - **Correction** — the draft misreports the evidence and the fix does not
     change a consequential choice: wrong number, causal or overstated wording,
     non-significance read as "no difference", generalization beyond the
     sample, missing limitation, missing count of excluded rows, report
     contradicting a recorded Decision (fix the report so it follows the
     Decision; never change the Decision). Edit `report.md` and add or extend
     a section **`## Corrections after review`** at the end: round, issue id,
     what was changed, from what to what.
   - **Pending user decision** — the reviewer suggests (or the fix requires) a
     different method, a transformation, excluding or re-including rows,
     recoding, a different primary analysis, or a change to the objective.
     Never apply it on your own. Record it with `records pending` (category
     `methodology`, `exclusion`, `data modification` or `objective`), and
     mention it in the report's limitations as an open question.
   - **Not adopted** — you checked the files and the issue is mistaken or
     already handled. Give the specific reason with the file and value.
5. **Record the response** (closes the round; every issue id must appear once):
   ```
   .venv/bin/python -m harvey_tools.records review-respond analyses/<dir> --round N \
     --correction "I1: p-value corrected from 0.008 to 0.081 (outputs/04_welch_ttest.json)" \
     --pending "I2 -> P3: use the pre-registered primary analysis? (asked user)" \
     --not-adopted "I3: n = 12 is reported in Data section, line 2"
   ```
6. If you corrected numbers in the report, re-run the report number check
   (`harvey-report` step 5) on the corrected sections.
7. `records status` should now say "Analysis complete" (or list the pending
   decisions raised). If `report.md` is changed again later, status asks for
   a new round.
8. **Tell the user** (their language): the answer first, then a short review
   summary — how many issues by severity, what was corrected, which issues
   need their decision (with options, consequences, recommendation), and any
   issue not adopted with the reason. State plainly that the reviewer is the
   same underlying model in a separate context, so the review reduces but
   does not remove the risk of errors.

## Decision checkpoints
- Any change to a consequential decision (CLAUDE.md Section 6) suggested by a
  review → pending decision; wait for the user. Never resolve an existing
  pending decision because the reviewer recommends an option.
- Routine (no approval): running the review, saving it, correcting the
  report's wording or numbers to match outputs and recorded Decisions.

## Expected outputs
- `reviews/roundN_draft_report.md` (draft as reviewed, preserved),
  `reviews/roundN_reviewer_output.md` (verbatim), `review.md` (round with
  issues and the response), corrected `report.md` with "Corrections after
  review", any new pending decisions in `decisions.md`.

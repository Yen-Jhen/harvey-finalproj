# Objective — gender score comparison

Date: 2026-12-15

## Question (as agreed with the user)
User's request: 「請分析 tests/data/messy_labels.csv，比較不同性別的 score。」
User chose to start a new analysis rather than resume
`2026-12-15_validation-messy-gender-labels`.
Interpretation: Does the mean `score` differ between gender groups?

## Outcome variable
`score` (numeric)

## Explanatory variable(s) / groups
`gender` (labels to be checked in inspection; number of groups depends on label handling)

## Population or subset
All rows of `tests/data/messy_labels.csv` (test fixture). No generalization beyond these observations.

## Question type
comparison

## Out of scope
`income` (not part of the question); causal claims about gender.

# Reproducibility guide

## Recompute from the package

1. Read UTF-8 CSVs using the included headers. Blank means unavailable or not applicable. Boolean values are explicitly recorded; do not coerce blanks to false. Dollars are microdollars divided by 1,000,000.
2. Use `gemini-jobbench-trials.csv` and `sol-terminal-trials.csv` for condition-level metrics. Group by cohort and condition. Report completion numerators with available and attempted denominators. Use `cohort-aggregates.csv` to cross-check.
3. For four-condition summaries use the exact tasks with all four evaluated outcomes in the corresponding cohort, joining baseline and controls by cohort family plus task ID. Group scores and compute each task difference first, then arithmetic mean, median and directional counts. Use `paired-contrasts.csv` and `per-task-contrasts.csv` to cross-check.
4. Use `jobbench-criterion-decisions.csv` for available adjudicated criteria. Group by the part of criterion ID before the first dot for weighted item means. The table contains no benchmark rubric wording. Reproducing grading interpretations requires original outputs and authorized rubric access.
5. `gemini-workplace-attempt-segments.csv` includes failed protocols and recoveries. Some resumed results are cumulative, so use the consolidated trial table for efficiency comparisons. Do not add both a cumulative record and its earlier segment. Token and active-runtime accounting may omit provider-side activity without a returned response.
6. Reconcile API budgets with `paid-ledger.csv` and `budget.csv`. Paid trial completion, scoring and cost are different columns. Earlier paid judge operations can be outside the trial wall clock.

## Authorized local verification

Use the repository checkout, the pinned benchmark cache and recorded image digests. Indexed local evidence is under `.experiment-runs`, with prior grading adjudications in `research/results` and local per-task reviews. Use file hashes and archived first requests to validate model, task prompt and tool inventory. Use saved response usage and SQLite reservations to audit cost. Read JUnit and the same-invocation JSON for Sol checks. Scheduling's original 3/3 is inferred. Private verifier IDs and failure output are omitted from this package.

This snapshot verifies arithmetic and local evidence consistency. It does not independently regrade all outputs, reproduce unrecorded provider usage, audit invoices, or verify today's quotas. Early data absent from the saved records remains blank. Raw prompt bodies and benchmark documents should remain local. No experiment command is needed to recompute the package.

For Gemini workplace, 44 of 48 rubric scores were recomputed from criterion decisions. Four retain the saved adjudicated export because the calculation did not have a usable criterion-level representation. Completion was checked against local progress or saved trial results for all 48. Earlier historical request usage excludes cross-trial or run-level operations that do not carry a matching trial key; paid-ledger.csv remains authoritative for aggregate spending.

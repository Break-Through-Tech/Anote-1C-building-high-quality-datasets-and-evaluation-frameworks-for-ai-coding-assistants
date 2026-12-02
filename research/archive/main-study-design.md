# Recommended main study design

Use the [completed pilot and calibration](calibration-results.md) to qualify the harness and estimate resource use. Exclude both from main-study effect estimates. Choose the main cohort before seeing any main model output.

The [offline qualification](main-readiness.md) supports the immediate six-task, 48-run fallback across all three benchmarks. Larger designs below remain alternatives if additional tasks can be independently qualified. The separate [reasoning diagnostic](reasoning-diagnostic.md) will inform the common model setting.

## Coverage and repeated trials

| Design | Independent tasks | Repeats per condition | Runs | Trade-off |
| --- | ---: | ---: | ---: | --- |
| Broad balanced design | 13 | 2 | 104 | More independent tasks and occupations. Two runs provide a limited estimate of within-task variation. |
| Deeper balanced design | 9 | 3 | 108 | More repeats on each task, but fewer independent task and occupation comparisons. |
| Broad design with a prespecified reliability subset | 13 | 2, plus a third on three tasks | 116 | Keeps the same primary sample and adds a within-task stability check in one task per benchmark. |

Prefer the broad balanced design when ready adapters, eligible tasks and measured cost allow. A provisional allocation is six Terminal-Bench tasks, five JobBench tasks from distinct occupations, and two new AA tasks. If only one new AA task is ready, retain it as a descriptive case study and spend the released block on a prespecified eligible task elsewhere. If no new AA task is ready, disclose that limitation and keep AA pilot and calibration cases explicitly exploratory. The current terminal adapter is specific to regex-log, and the current AA adapter is validated on a workbook task, so these counts are targets subject to technical readiness.

Select tasks in a seeded, reproducible way after fixing eligibility by permitted task scope, runnable dependencies, accessible inputs, artifact-verification support and feasibility under the common tool budget. Stratify by benchmark and recommended task difficulty. Spread JobBench across occupations and document major format and complexity differences. If the approved budget falls short, reduce by whole task blocks with all four conditions, following a prespecified allocation. Use a third repeat only for prespecified reliability tasks. Keep those extra repeats outside the primary two-repeat estimator.

## Outcome and comparison plan

- **Completion and quality.** Report official completion by benchmark. For file tasks report binary delivery success, end-to-end rubric adherence with the missing-artifact default, and rubric quality conditional on a verifiable submission. Give every conditional estimate its observed denominator and show file-integrity success with low adherence.
- **Structure and verbosity.** Report paired structured-minus-raw, structured-minus-persona and structured-minus-length-matched contrasts. Also report length-matched minus raw as a descriptive verbosity comparison. Verify actual prompt token matching and preserve the same task files, model snapshots, and execution policy within the task block. Tokens generated, cap hits and corrective-turn use are outcomes.
- **Criterion and failure modes.** Report criterion-level counts and evidence alongside per-task scores. Track output truncation, output-contract failures, runtime code errors, missing artifacts, verifier mismatches, infrastructure errors and invalid judge evidence as distinct events. For repaired trials report whether public checks and final official completion changed. Keep the original pilot failures and all valid main failures. Report infrastructure or evaluation losses as missing with reasons and an appropriate sensitivity analysis.
- **Complexity.** Record original prompt tokens, local source count, requested deliverable count and formats, occupation, and upstream difficulty before running. Use them to describe coverage and explore heterogeneity. With a small task cohort, use descriptive groups and avoid fitting high-dimensional models.
- **Efficiency.** Report actual uncached/cached input tokens, output tokens, API cost, trial runtime and separate judging cost. Compare cost per verified success and conditional quality per dollar within benchmark. Mark cost per success undefined where no trial succeeds. Show first-pass versus final completion so fast failures do not look like efficiency gains.
- **Repeated trials and uncertainty.** Average repeat outcomes within each task and condition, weight tasks equally, and report within-task condition differences and across-task uncertainty by benchmark. Use task or eligible occupation clusters for resampling when enough independent units exist. Report matched counts and descriptive effects when support is sparse. Do not count criteria, pairwise matchups or repeats as independent tasks. If adopting two repeats, do not use a majority-vote McNemar test as the primary analysis.
- **Grading validity.** Separate AA judged valid-versus-valid comparisons from missing-deliverable defaults and unscored comparisons. Lock blinded full-artifact human judgments before matching to model scores. Document clipped evidence and report human/model agreement and disagreement examples. Keep AA case-study conclusions descriptive.

## Readiness and deadline

Freeze budget, eligible cohort, task order, prompts, conditions, model settings and grader policy before launching the main study. Use an offline positive control for every new verification adapter. Preserve all prompts, logs and evidence with stable IDs. Aim to freeze the design by December 3, finish any separately approved main runs by December 6, and reserve December 7 for verification and reporting ahead of December 8. No main-study execution has been authorized or started.

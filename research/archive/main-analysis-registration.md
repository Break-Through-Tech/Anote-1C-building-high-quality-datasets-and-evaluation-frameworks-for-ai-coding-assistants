# Main-study analysis registration

Freeze this plan before opening any paid main outcomes. Pilot, calibration and reasoning-diagnostic tasks remain outside the primary main analysis.

## Primary estimands

1. **Structured minus length-matched filler** estimates the task-paired difference associated with applying the structured scaffold at the same prompt-token length. Completion is the primary outcome.
2. **Structured minus persona** estimates the task-paired difference associated with the scaffold beyond a role instruction. Completion is the second prespecified contrast.
3. For JobBench and AA, apply both contrasts to end-to-end criterion adherence, with a missing-artifact zero and invalid or insufficient judge evidence marked separately. Report rubric quality among independently valid artifacts and its denominator as a complementary outcome. When both conditions have valid outputs, also report their paired quality differences.

Structured minus raw and length-matched minus raw are secondary contrasts. Report estimates as percentage-point differences with counts by benchmark. For each task and condition, average the two repetitions before computing contrasts. Give each independent task equal weight. Do not pool different rubric scales across benchmarks or treat repeats, checklist items or pairwise judgments as independent observations.

## Uncertainty and sensitivity

For a benchmark with at least six complete independent paired task blocks, report a task-cluster bootstrap interval with a fixed seed and an exact task-level sign summary. Formal tests are exploratory and unnecessary for smaller strata. If using exact paired sign tests on completion differences, exclude tied task means from the sign denominator and show that denominator. Report the individual paired task differences, change in completion probability, and directional counts even when an interval or test is inappropriate. A single AA task is a descriptive case study. Account for two primary contrasts if displaying exploratory p-values. A completion, rubric, time or cost difference is never inferred from fixtures.

Report the number of planned, attempted and usable cells and reasons for missingness. Keep real task failures. Separate invalid judge output and infrastructure interruptions. For sparse or missing rubric judgments, provide observed-pair counts and a sensitivity range treating unscored criteria as pass/fail only in the sensitivity analysis. Review criterion-level support without attaching significance tests to individual checks.

## Secondary analyses

- Separate terminal correctness, file integrity, conditional artifact quality and end-to-end quality. Show AA valid-versus-valid pairwise wins, losses and ties separately from missing-artifact defaults.
- Report within-task consistency across repeats as the count of cells whose two completion outcomes agree, plus rubric variability where both scores are observed.
- Plot task-paired outcomes and annotate artifact/input formats, upstream difficulty and task lengths. Treat complexity differences as descriptive. Compare structure with both verbosity and persona controls.
- Break out recurring output cap, syntax, runtime, missing-artifact, verifier, transport and judge failures. Report corrections separately.
- Record prompt, reasoning and visible output tokens, runtime, actual cost and the cost per verified success where the denominator is nonzero. Report whether gains trade off with cost or lower consistency.
- Reuse feasibility records for a separate harness and failure-mode analysis. Keep those observations out of primary estimates and model selection judgments about which prompt wins.

## Automated scoring

Use the official terminal verifier and actual file integrity checks. A separate pinned GPT-5.4 judge sees the original unwrapped task, rubric and bounded artifact evidence. It receives no generator identity, effort or prompt condition. Persist criterion IDs, verdicts, citations and exact judge input representation. Flag unverified citations, missing work, unsupported media, malformed responses and excessive truncation. Do not interpret automated scores as human-validated judgments. AA pairwise judgments use blinded A/B evidence with counterbalanced order and keep completion defaults separate. Main launch requires an exact quote for generation, criterion batches, AA pairwise checks and reserve, along with a frozen roster and explicit approval.

## One-run sequential amendment

For the proposed sequential study, one trial per task-condition replaces the two-repeat plan. Roster order and admission ceilings are frozen before requesting any paid output. Admission depends on cost accounting and remaining capacity. Preserve the existing benchmark-specific contrasts and missingness rules. Report the six-task core separately from the expanded sample if the human resources task is admitted. Within-task repeat consistency is unavailable in the primary study and can be discussed only with separately labeled prior evidence. The task remains the independent unit.

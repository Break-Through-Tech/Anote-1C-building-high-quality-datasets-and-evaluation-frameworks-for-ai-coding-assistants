# Structured prompting and professional task completion

## Research question

Does structured prompt engineering improve completion accuracy and rubric adherence on professional tasks across occupations?

## Methods

The study uses Terminal-Bench 2.0, JobBench main, and AA-Briefcase-Lite. It compares raw zero-shot, simple persona, length-matched filler and a structured scaffold. All four retain the original task text. Conditions share the same generator, permitted files and tools within each task. The frozen design keeps tests, reference answers and rubric text evaluator-only. Completion is scored via official tests or file integrity, separately from substantive criterion adherence. AA analytical quality and presentation judgments are reported apart from binary checks.

The original pilot and revised calibration each comprise one trial per condition for one task per benchmark. They are feasibility evidence and are excluded from the main effect estimates, along with the raw reasoning and Gemini probes. The main study schedules one trial per condition per eligible task, with GPT-5.2-2025-12-11 at reasoning effort none and GPT-5.4-2026-03-05 for blinded workplace grading. It compares paired conditions within tasks and reports results by benchmark, including the original six-task core. Repeat consistency cannot be estimated from this design. The AA results describe the shared scenario.

The first three frozen blocks contribute to the main analysis and provide one observed cost per benchmark for the affordability review. The sequential runner admits a task only if it can reserve the full four-condition block, including applicable grading, after settled charges, holds and the shared contingency. The final report will show planned and realized coverage because the budget cutoff may affect representation.

## Verified feasibility results

The paid pilot completed 3 of 12 trials at $0.388176. The calibration changed the execution allowance and correction policy, and completed 6 of 12 on first attempts and 8 of 12 finally at $0.607713. Two of three corrective turns recovered workplace deliverables. Terminal-Bench remained at 0 of 4 in both blocks. Calibration workplace files passed integrity in all eight cells, but JobBench rubric scores totaled 17 of 124 criteria and AA binary scores totaled 3 of 48. All six calibrated AA pairwise comparisons used valid workbooks, and the structured submission lost those excerpt-based comparisons.

## Interpretation and limitations

The first three paid main-study blocks yielded five completion passes, six failures and one infrastructure-related missing outcome. Structured and length-matched tied on observed completion in both evaluable tasks. The interrupted AA cell left that comparison unobserved. All four JobBench submissions failed during generation or execution. The checkpoint supports a workflow diagnosis and provides too few independent comparisons for an inference about prompt structure. [Checkpoint diagnosis](../checkpoint-diagnosis.md)

The two blocks use the same task cells and changed execution conditions. The completion difference cannot establish a causal effect of scaffolding, repair or a larger allowance. File delivery, substantive quality and ability to run the official test capture different outcomes. Clipped spreadsheet evidence and unsupported judge rationales motivate independent blinded review of full artifacts. The official terminal task was tested under a one-shot Python interface in the paid blocks. Offline follow-up established persistent command execution and evaluation isolation for a reviewed subset. Three source pages yielded no OCR text, so source coverage is improved and still incomplete.

Main-study results, reviewer agreement and a final conclusion require paid main records and completed human assessment. Do not present fixtures or missing judgments as outcomes. See [pilot results](../pilot-results.md), [calibration results](../calibration-results.md) and [main design](../main-study-design.md).

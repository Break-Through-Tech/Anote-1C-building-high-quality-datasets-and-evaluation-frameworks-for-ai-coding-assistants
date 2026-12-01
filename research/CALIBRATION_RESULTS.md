# Paid calibration results

The separate 12-trial calibration used the same two pinned models, three tasks, four prompt templates, seed, input bytes, and evaluator hashes as the pilot. The calibration allowed 8,000 production output tokens per call and one corrective turn triggered by public execution checks. Official correctness tests and hidden criteria remained evaluator-only. The pilot's 12 trial records, ledger, prompt hashes and artifacts were reverified. No main-study requests were started.

## Descriptive comparison

Counts compare two separate runs of the same task-condition cells. The changed execution configuration and ordinary model variation are both possible contributors. One trial per cell cannot isolate either. Calibration is excluded from main-study inference.

| Benchmark | Pilot completion | Calibration initial | Calibration final | Final criterion counts in raw / persona / length-matched / structured order |
| --- | ---: | ---: | ---: | --- |
| Terminal-Bench | 0/4 | 0/4 | 0/4 | Official tests only. |
| JobBench | 1/4 | 3/4 | 4/4 | 4/31, 7/31, 1/31, 5/31 |
| AA-Briefcase-Lite | 2/4 | 3/4 | 4/4 | 0/12, 1/12, 1/12, 1/12 |
| Completed trials | 3/12 | 6/12 | 8/12 | Rubric scores are reported separately by benchmark. |

The three calibration corrections were:

| Trial | Initial failure | Correction outcome | Production and correction runtime |
| --- | --- | --- | ---: |
| Terminal-Bench persona | Candidate regex failed the public compile check. | Replacement still failed to compile in the official verifier. No recovery. | 9.41 s + 7.52 s |
| JobBench length-matched | Script attempted a string method on an integer. No original file passed verification. | All three files passed integrity checks. Rubric moved from the missing-artifact default to 1/31. | 22.66 s + 16.18 s |
| AA structured | Script raised a missing `base_price_growth` key error. No original workbook passed verification. | Workbook passed integrity checks. Rubric moved from the missing-artifact default to 1/12. | 21.55 s + 13.32 s |

The initial rubric is the final judgment when an artifact was unchanged. Both repaired file trials started with no valid artifact, so their initial rubric is the prespecified zero. The pipeline records an initial partial artifact as unscored if it was replaced, avoiding an extra judge call under this cap. No trial fell into that category here.

The pilot had three production cap hits. Calibration had **zero** across 12 initial production and three corrective calls. One AA inspection hit its unchanged 1,800-token cap and the subsequent production still succeeded. The Terminal-Bench task still was a correctness floor. Raw, length-matched and structured all returned the same incorrect match list, while persona's correction remained syntactically invalid. Passed public format checks did not imply passing the hidden tests. No infrastructure or invalid judge verdict was recorded across the 12 calibration trials.

## Quality, structure and task complexity

Workplace file completion reached 4/4 for both tasks, while rubric adherence remained low.

- **JobBench:** End-to-end pass counts rose from 3/124 to 17/124 across the four condition outputs. Conditional on valid files, mean adherence rose from 3/31 for the one pilot submission to 17/124 across four calibration submissions. Criterion 7.2, concerning how revisions were marked, passed in all four calibration submissions. Persona led this one JobBench task on rubric count. The raw, persona and structured submissions generally passed some analysis or procedure criteria, while the length-matched repair met only 7.2.
- **AA:** End-to-end binary adherence moved from 2/48 to 3/48. Conditional on valid workbooks, it was 2/24 in the pilot and 3/48 in calibration. The only passing criterion was neutral authored language, `W1-T2-A-08`. Raw completed delivery but passed no binary check. The original pilot included only two comparisons between actual workbooks and four missing-deliverable defaults. **All six calibration comparisons were between verified workbooks**. Structured lost both analytical quality and presentation comparisons against each control. There were no completion defaults or ties. The judgments concern excerpts and remain subject to the blinded full-artifact review.
- **Structure versus verbosity:** Structured and length-matched each completed both workplace tasks and failed Terminal-Bench. Structured outscored the length-matched control on this JobBench task, tied it on AA binary adherence, and lost the direct AA workbook comparisons. Including the correction where used, structured generated 12,421 production tokens across its three trials and length-matched generated 14,648. This is a descriptive contrast, not evidence that verbosity caused a difference.
- **Complexity:** The three tasks staged zero, four, and 149 input files respectively, and required one regex, three workplace files, and one analytic workbook. These cases expose different bottlenecks. The varying benchmark, format and task content prevent attributing differences to input count or occupation alone. Record original task length, format, input counts and difficulty before sampling main tasks.

## Spend and efficiency

| Measure | Pilot | Calibration |
| --- | ---: | ---: |
| Settled requests | 25 | 37 |
| Input tokens | 83,196 | 150,141 |
| Cached input tokens | 6,912 | 44,160 |
| Output tokens | 52,905 | 68,194 |
| Total spend | $0.388176 | $0.607713 |
| Median per-trial time, excluding separate AA comparisons | 23.94 s | 40.53 s |

Calibration cost $0.026624 Terminal-Bench, $0.276706 JobBench and $0.304383 AA, including pairwise. The three corrective calls cost $0.054751 and generated 9,673 tokens. Separate AA pairwise grading cost $0.081616. All 37 requests settled with no pending reservations. Cost per verified JobBench submission fell from $0.154 to $0.069. AA fell from $0.113 to $0.076. These descriptive ratios reward file completion and should be read beside low rubric scores. Terminal-Bench cost per verified success is undefined. Combined recorded API spend is **$0.995889**. If the full $20 was available, **$19.004111** remains before other charges.

## Recommended main-study configuration

Retain the current pinned models and the calibrated policy as the starting point. The same-model calibration demonstrates recoverable file-generation failures, while one terminal task does not establish a benchmark-wide capability ceiling. Include a predeclared, diverse set of executable terminal tasks and preserve format-specific readiness checks. Lock scoring as soon as the blinded full-artifact reviewer has assessed agreement, especially AA clipping and presentation. Keep final scoring separate from first-pass delivery and from corrections. There is no basis to choose a model based on which prompt happened to win.

Prefer **13 independent tasks with two repeats per condition** for 104 runs over nine tasks with three repeats for 108 runs if format readiness allows. Target six Terminal-Bench, five JobBench tasks from distinct occupations, and two AA cases. Keep AA descriptive. Use a third repeat only on three prespecified reliability tasks, one per benchmark, if cost and time permit. That yields 116 total runs while keeping the primary 104-run balanced panel. Averaging two repeats within task gives a paired estimate across independent tasks. It replaces majority-vote completion testing as the primary analysis. If fewer adapters are ready, protect four-condition blocks and disclose the scope rather than choosing tasks based on observed LLM success.

At $0.10–$0.14 per main run, the 104-run plan would allocate $10.40–$14.56 before reserve. These rates deliberately exceed the calibration average because task difficulty, tool support and judging can change. Confirm actual shared balance and quote an explicit main cap after freezing the roster and verifying new adapters. Aim to freeze by December 3, run by December 6 if approved, and verify by December 7 before the December 8 deadline. No main launch is authorized.

## Evidence

The calibration ledger, first and final outcomes, correction traces, artifacts, official logs and rubric records are under `.experiment-runs/calibration/`. The reviewer-only ZIP includes eight anonymized full submissions, 16 original XLSX/DOCX files and six blinded A/B forms. Keep the separate condition and judge keys private until reviewers lock their scores. Independent human judgments have not yet been collected. See [main-study analysis plan](MAIN_STUDY_DESIGN.md).

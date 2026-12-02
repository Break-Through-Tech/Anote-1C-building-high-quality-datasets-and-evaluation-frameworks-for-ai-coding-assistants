# Paid pilot results

The frozen pilot completed all 12 trials across Terminal-Bench `regex-log`, JobBench `supply_chain_managers__task1` and AA-Briefcase-Lite `w1_t2`. Each task ran once under each condition. GPT-5.4 mini generated all submissions and GPT-5.4 judged available artifacts. Prompt and artifact hashes matched the run manifest. There were 25 settled API requests, no pending reservations, no retries, and **$0.388176** in recorded usage at standard prices under the $2.82 cap. No additional paid experiments were started.

## Outcomes by task and prompt

A rubric zero with no artifact is the study's missing-deliverable default. A nonzero score is the count of passed judged criteria. Terminal-Bench scores completion through the official verifier.

| Benchmark | Raw | Persona | Length-matched | Structured |
| --- | --- | --- | --- | --- |
| Terminal-Bench | Fail, test mismatch | Fail, test mismatch | Fail, bare regex instead of runnable Python | Fail, test mismatch |
| JobBench | Complete, 3/31 criteria | Incomplete, 0/31, output limit | Incomplete, 0/31, script error | Incomplete, 0/31, output limit |
| AA-Briefcase-Lite | Incomplete, 0/12, script error | Complete, 1/12 checks | Incomplete, 0/12, output limit | Complete, 1/12 checks |

Three trials completed and eight files were saved. The JobBench raw weighted rubric score was 7.03%. Both AA workbooks passed the neutral-language check `W1-T2-A-08` and failed the other 11 binary checks. The structured workbook had more populated cells and formula-bearing sections, while persona had more consistent presentation according to the judge.

AA recorded five structured wins and one loss. Four wins against raw and length-matched were missing-workbook defaults. The two comparisons between real workbooks split. Structured won analytical quality against persona, and persona won presentation. The pairwise result therefore illustrates different tradeoffs by dimension, with only two judgments comparing submitted artifacts.

## Reliability and grading validity

- **Terminal-Bench failed under every condition.** Raw, persona, and structured produced a regex file that failed the unmodified upstream test. Length-matched returned regex text without the required Python wrapper, a response-format failure under the common harness. A separate offline diagnostic passed that raw response literally to the official verifier. It still failed, reporting extra matches. The diagnostic did not change the recorded trial or incur API costs.
- **Three responses reached the 5,500-token generation limit.** JobBench persona and structured and AA length-matched stopped mid-script. These are failures under the frozen policy and remain in the completion totals. They are output-budget-limited observations, so the pilot cannot determine whether those scripts would have succeeded with a larger allowance.
- **Two generated scripts failed at runtime.** JobBench length-matched referenced an undefined `np`. AA raw referenced an undefined `col_letter`. The logs locate these errors in the submitted code. No API transport, Docker infrastructure, or judge schema failures were recorded.
- **Completion and quality separated in practice.** JobBench raw produced three valid files, but the full workbook evidence had no cell formulas despite the task's interlinked-workbook requirement. The judge gave 3/31 criteria overall. This supports the gap between producing files and satisfying the analytical requirements.
- **At least one AA grading claim was directly corroborated.** The full evidence for the structured workbook contains `=IF(=MIN(...)` in `Checks_Controls!C7`. The pairwise judge cited that malformed formula. The structured workbook has nine tabs and 157 formula cells. Persona has five tabs and 85 formula cells. More formula cells support a difference in architecture and do not establish formula correctness or a better model.
- **Overall judge agreement remains unverified.** Binary excerpts were clipped on all nine structured tabs and four of five persona tabs. This can hide decisive evidence and can affect denser workbooks more. There was no independent workbook recalculation or rendered-layout review. Some rubric requirements may also depend on supplied source context absent from the standalone task prompt. The blinded full-workbook packet is available for manual criterion checks. Keep apparent absence in an excerpt distinct from confirmed absence in the artifact.

Floor effects are already visible in the all-fail Terminal-Bench task and the 1/12 maximum AA binary result. No completion or rubric ceiling effect was observed across conditions. There is one task per benchmark and one run per condition. The findings describe the frozen pilot. They cannot isolate prompt effects or establish benchmark-wide model capability.

## Actual cost and runtime

| Benchmark | Requests | Input tokens | Output tokens | API cost |
| --- | ---: | ---: | ---: | ---: |
| Terminal-Bench | 4 | 1,508 | 1,511 | $0.007933 |
| JobBench | 9 | 19,107 | 25,541 | $0.153669 |
| AA-Briefcase-Lite including pairwise | 12 | 62,581 | 25,853 | $0.226574 |
| Total | 25 | 83,196 | 52,905 | **$0.388176** |

Generation and inspection cost $0.256229. Judging cost $0.131947, including $0.034145 for the two actual AA comparisons. One judge request reported 6,912 cached input tokens. Per-trial wall time including generation, execution and trial grading was 3.79 to 39.54 seconds, with a 23.94-second median. Separate pairwise calls are outside these trial timings. Faster failures can make a condition look more efficient, so report runtime, output tokens, cap hits and success jointly.

## Main-study recommendation

1. Preserve the task and condition assignments and all results from this frozen pilot. Retain three trials per task-condition for the main study. Measure completion, artifact quality conditional on a verified submission, end-to-end rubric adherence with missing defaults, and efficiency jointly.
2. Finish blinded review of the complete AA workbooks and the JobBench artifact, including formula recalculation and rendered presentation where feasible. Compare manual judgments against the criterion records, including the evidence clipped from excerpts. Then freeze the main grading representation.
3. Before committing to a main cohort, seek separate approval for a small calibration block across all three benchmark types. Predeclare one output allowance per task shared by all four conditions. Evaluate a higher allowance for complex file tasks and a uniform check of the code-output contract. Use predeclared eligibility and difficulty coverage rather than observed winners to select the main cohort. Include per-task cluster uncertainty and report cap hits, syntax errors, runtime failures, verifier failures, completion defaults, observed grade and unscored evaluation separately.
4. If the full original $20 was available before this run, $19.611824 remains before other team charges. The pilot averaged about $0.032 per trial, partly because incomplete outputs avoided judging. It is unsafe to extrapolate that average to a more successful and broader main study. At $0.12 to $0.08 per trial, the balance covers approximately 156 to 240 runs in whole 12-run task blocks, before any separate calibration or additional reserve. Confirm the shared balance and grade/execution costs before approving scope.

## Evidence locations

The ignored run directory `.experiment-runs/pilot/` contains `pilot.jsonl`, `pairwise.json`, `summary.json`, the raw response and cost ledger, official verifier reports, input and output hashes, files and execution diagnostics by trial, and a blinded `human-review/` packet. The separate `review-key.json` records the mapping between reviewer IDs and conditions.

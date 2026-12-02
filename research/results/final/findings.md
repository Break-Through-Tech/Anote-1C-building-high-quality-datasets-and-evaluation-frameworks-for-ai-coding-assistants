# Final findings

## JobBench Easy | 60 resolved trials on 15 tasks

Each condition ran once per task with Gemini 3.5 Flash Lite at minimal thinking. The controls were staged. All 60 records have rubric grades, including the failed submissions. Native completion is a separate file-level outcome.

| Condition | Native completion | Mean weighted rubric | Mean unweighted rubric | Inference attempts | Input tokens | Output incl. thinking | Active minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 15/15 | 60.76% | 60.56% | 228 | 1,111,802 | 81,525 | 24.05 |
| Persona | 12/15 | 52.47% | 52.27% | 277 | 1,609,214 | 88,018 | 33.31 |
| Length-matched | 13/15 | 56.70% | 56.78% | 245 | 1,371,248 | 70,028 | 28.30 |
| Generic structured | 14/15 | 59.48% | 59.42% | 231 | 1,350,065 | 79,279 | 28.02 |

| Generic structured minus | Weighted mean, pp | Median, pp | 95% task-bootstrap interval, pp | Wins/ties/losses |
| --- | ---: | ---: | ---: | ---: |
| Raw | −1.28 | +0.80 | [−7.14, +3.73] | 8/1/6 |
| Persona | +7.01 | +6.77 | [−1.47, +16.50] | 8/0/7 |
| Length-matched | +2.78 | −2.50 | [−5.09, +11.90] | 7/0/8 |

Mean unweighted differences were −1.15, +7.15, and +2.64 points respectively. The two-sided exact sign tests exclude tied task differences. The Holm-adjusted results for completion and rubric comparisons within this cohort are all 1.00. Intervals are descriptive for a screened cohort with one run per condition. These results show no clear generic structure advantage over raw or beyond added length and persona. The conditional analysis of the 14 jointly native-complete raw/structured pairs gives +0.97 weighted points. It conditions on an outcome and does not replace the end-to-end estimate.

All 15 original length controls matched the generic structured first-request input. Ten newly checked matches appear in the final token-match file. The initial five matched cases are kept as a historical subset. Their near-zero structured-minus-length mean was based on a different task set.

### Examples from the final controls

- Both administrative attendance-intake controls exhausted 40 actions with no deliverables. Both scores are zero under the missing-deliverable rule.
- Both Easy EPA controls failed native completion but their valid CSVs received partial credit. Persona passed 12/36 criteria (35.45% weighted) and length-matched 6/36 (17.84%). The persona CSV retained pollutant-specific trends and oil-and-gas attribution for New Mexico. Neither had a valid analytical memo or its charts. These are partial rubric scores.
- Both municipal bid controls delivered both files, yet relied on incorrect mobilization and base/alternate numbers. Each passed 6/35 criteria (17.43% weighted).

The final 20 controls contribute 726 binary criterion decisions. An offline assistant reviewed copies using neutral labels, with each task's two outputs viewable during review. The labels concealed the explicit condition mapping. Previously known failure patterns could make some submissions recognizable despite neutral labels. The available records do not establish whether the reviewer consulted prior Easy scores or the research hypothesis for individual criterion decisions. Independent human validation remains outstanding. Shared rationale notes can support multiple criteria and require artifact-level checking in any future adjudication.

## TerminalBench — Task Completion Results

| Cohort | Raw | Persona | Length-matched | Generic structured | Enhanced | Enhanced length-matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sol core, 10 tasks per condition | 6/10 | 8/10 | 6/10 | 6/10 | — | — |
| Sol exploratory, 5 tasks per condition | — | — | — | 2/5 | 2/5 | 2/5 |

Sol core submissions were 8/10 raw, 9/10 persona, 7/10 length-matched and 7/10 generic. Where evaluated, official check adherence was raw 30/33, persona 31/33, length-matched 29/31, and generic 28/30. Only the original raw/generic scheduling outcomes use inferred 3/3; the controls have recorded reports. Pooled checks weight suites by check count. Candidate-only evaluation remains separate from submission-plus-verifier success. The interrupted chess persona is separate from its resolved replacement and remains in the cost ledger.

**Length-matched COBOL.** The core trial reached the action limit without submitting. Its saved candidate passed all 3/3 official checks. The length-matched condition therefore had 7/10 verifier-only task passes and 6/10 submission-plus-verifier successes. The latter remains the headline metric.

In the exploratory wave all five official outcomes tied across the three arms. Fresh generic submitted on four tasks; enhanced and its matched length control each submitted on three. Check adherence among evaluated candidates was 11/14 generic and 11/12 for each enhanced arm. Identical generic first requests agreed on four of five repeats. Both G-code runs submitted, but the official result changed from pass to fail. Small samples and wave effects limit claims.

## Historical findings

Keep paid pilot, calibration, reasoning diagnostics, the three-block GPT checkpoint, and the amended workplace validation separate. Gemini Main again had 2/3 native completions per condition with a rubric floor. The technical writer and earlier Gemini TerminalBench pilots are feasibility evidence. No cross-model or cross-benchmark ranking follows.

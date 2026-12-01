# Shareable research evidence

[Trial summary](checkpoint-trials.csv) contains condition-level completion, rubric counts and generation runtime from the original three-block checkpoint and the separate amended JobBench feasibility block. A blank completion field denotes an infrastructure-related missing outcome. Rubric counts distinguish directly graded criteria from missing-artifact defaults. A blank rubric field means no comparable rubric count is available. Runtime is recorded generation wall time per trial.

| Evidence scope | Paid trials | Completion passes / failures / missing | Settled USD | Held USD | Input / output tokens |
| --- | ---: | --- | ---: | ---: | --- |
| Original main-study checkpoint | 12 | 5 / 6 / 1 | $2.383520 | $0.199121 | 122,747 / 157,940 |
| Amended JobBench feasibility block, three actions | 4 | 0 / 4 / 0 | $0.045678 | $0 | 9,595 / 2,063 |

The original checkpoint is preliminary. The amended block answered a workflow feasibility question under different execution rules. The ten-action proposed follow-up has provider-free fixture results only. Final study conclusions are pending. See the [checkpoint diagnosis](../CHECKPOINT_DIAGNOSIS.md), [historical paid calibration](../CALIBRATION_RESULTS.md), [amended protocol](../AMENDED_VALIDATION.md) and [registered analysis](../MAIN_ANALYSIS_REGISTRATION.md).

The shareable export contains aggregate metadata and no source documents, raw responses, generated files, judge packets, evidence excerpts, or credentials. Original records remain in the local ignored run directories. For the original checkpoint, the existing provider-free handoff command generates analysis tables from the saved ledger and records. The amended block's local summary and ledger provide its separate measurements.

## Source and redistribution notes

The upstream [TerminalBench 2.0 repository](https://github.com/harbor-framework/terminal-bench-2/blob/main/LICENSE) and [AA-Briefcase-Lite release](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite) list Apache 2.0. The [JobBench release](https://huggingface.co/datasets/JobBench/job-bench) lists MIT. The study retrieves pinned inputs locally and records public source locations and hashes. Some references come from third parties and may have different terms. Keep downloaded bundles, reference answers, evaluator files, original artifacts, and private team materials out of new commits. The historical tracked CSVs are unchanged.

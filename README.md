# Anote 1C | Evaluating Prompt Structure on Professional Tasks

Does structured prompting improve completion accuracy and rubric adherence on realistic professional tasks? This Break Through Tech AI Studio project evaluated that question for Anote across JobBench Easy and TerminalBench. Historical JobBench Main, AA-Briefcase-Lite and feasibility experiments are reported separately.

## Team Members

| Name | GitHub | Contribution areas |
| --- | --- | --- |
| Veda Manchana | [@veda-manchana](https://github.com/veda-manchana) | Data preprocessing, benchmarking, evaluation, and results analysis |
| Mahnur Hossain | [@cherrybomb110](https://github.com/cherrybomb110) | Exploratory data analysis, feature exploration, and research paper |
| Jonathan Ross | [@JonRoss7](https://github.com/JonRoss7) | Feature engineering, evaluation methodology, and research paper |
| Fiorella Rodriguez | [@Fiore1la](https://github.com/Fiore1la) | Data preprocessing, model evaluation, and technical blog |
| Princess Ahunamba | [@prynncess](https://github.com/prynncess) | Dataset preparation, feature engineering, and evaluation methodology |
| Bisesh Rana | [@biseshRana](https://github.com/biseshRana) | Dataset preparation, data preprocessing, and research paper |

All team members contribute to project discussions and the final presentation.

## Project Highlights

- Completed 60 JobBench Easy trials on 15 tasks, 40 core TerminalBench trials on ten tasks, and 15 exploratory TerminalBench trials on five tasks.
- Separated native artifact completion, substantive rubric adherence, official verifier success, and resource use.
- Published sanitized, task-paired evidence, 2,388 Easy criterion decisions, an offline analysis path, and presentation figures. [Final research results](research/results/final/README.md)

## Setup and Installation

From the checkout root, use Python 3.14 on Windows PowerShell, the environment tested for delivery. Install the pinned research dependencies. The published analyses operate on saved CSVs and require no API key or Docker. Git and curl are needed only for benchmark acquisition, and a Linux-container Docker engine and reviewed pinned images are needed for local sandbox fixtures.

```powershell
python -m pip install -r research/requirements.txt
python -m pytest -q -rs
$h = 'research/results/final'
python -m tools.analyze_jobbench_terminal_results --terminal-patterns "$h/results/terminal-analysis-input.csv" --additional-trials "$h/results/final-control-trials.csv" --additional-decisions "$h/results/final-control-decisions.csv" --output .experiment-runs/reproduced-final
```

Use a new output directory on each reproduction. The plot correction script uses Windows System.Drawing. Run it against a writable copy of the final results directory. The [reproducibility and delivery notes](research/final-delivery.md) describe source acquisition, images, figure generation, providers, and restrictions.

## Project Overview

The original AI Studio challenge called for a reproducible framework for evaluating coding assistants. The delivered study uses a pinned terminal verifier and an adapted sandbox, plus a workplace artifact track. It evaluates prompt designs with fixed models, one run per task-condition, and staged controls. It provides evidence for Anote's benchmark design. It does not demonstrate an improvement to Anote's production assistant.

## Repository Structure

- [`data/`](data/README.md) contains curated benchmark inventories and historical dataset exports.
- [`notebooks/`](notebooks/README.md) contains benchmark preparation and exploratory notebooks.
- [`research/`](research/) contains task qualification, evaluation, and experiment documentation. The [final results index](research/results/final/README.md) links to the methodology, statistics, and figures.
- [`tools/`](tools/) contains experiment runners and offline analysis utilities.
- [`tests/`](tests/) contains provider-free validation tests.

### Notebook inventory

- [Benchmark preparation runner](notebooks/benchmark-preparation.ipynb) installs the pinned research dependencies, retrieves the benchmark snapshots, audits them, and produces a local pilot schedule.
- [Historical collaborative Colab notebook](notebooks/historical-collaborative-eda.ipynb) preserves the dataset preparation, missing-value audit, feature engineering, EDA and visualization, and early modeling and evaluation workflow. Its proxy baselines and early evaluation differ from the final paired experiments.
- [Historical AA dataset acquisition notebook](notebooks/historical-aa-dataset-acquisition.ipynb) preserves the early AA-Briefcase-Lite acquisition example. Both historical copies omit stored outputs and depend on their original environment or upstream files. See the [inventory notes](notebooks/README.md) before running any cells.

## Data Exploration

TerminalBench 2.0 provides terminal tasks, pinned execution environments, and official tests. JobBench provides occupational instructions, source files, and item-weighted rubrics. AA-Briefcase-Lite provides workplace artifacts and binary or pairwise checks. Benchmark distribution sizes differ from realized sample sizes. The main workplace cohort is the screened Easy split, across ten occupations. Easy and Main are distinct even when task IDs overlap. Qualification checked source access, data eligibility, artifact tooling and rubric availability. See the [curated benchmark input inventory](data/README.md), [dataset audit](dataset-audit.md), and [final methodology](research/results/final/methodology.md).

## Model Development

The study ran inference with fixed models and no fine-tuning. JobBench Easy used Gemini 3.5 Flash Lite at minimal thinking with 40 actions and an 8,000-output-token cap. TerminalBench used GPT-6.2 Sol at low reasoning, with 24 or 32 actions, pinned task timeouts, and local history trimming based on a 12,000-byte serialization bound with 512 bytes of headroom. The runner subsequently checks provider usage against 12,000 input tokens and 3,000 output tokens per request. Raw, persona, generic structured and neutral length-matched prompts preserve the original benchmark instruction. A separate exploratory TerminalBench wave tested enhanced guidance and its exact neutral length match. JobBench separates native validation and weighted rubric review. TerminalBench uses isolated official tests and retains individual test outcomes when recorded.

## Results & Key Findings

| Cohort | Raw | Persona | Length-matched | Generic structured |
| --- | ---: | ---: | ---: | ---: |
| JobBench Easy native completion | 15/15 | 12/15 | 13/15 | 14/15 |
| JobBench Easy mean weighted rubric | 60.76% | 52.47% | 56.70% | 59.48% |
| TerminalBench core official success | 6/10 | 8/10 | 6/10 | 6/10 |

All three TerminalBench exploratory conditions passed the same two of five tasks. The Easy paired weighted estimate for generic structured versus raw was −1.28 percentage points, with a 95% task-bootstrap interval from −7.14 to +3.73. Comparing against persona and length-matched did not establish a general advantage. Runtime and token use varied by task. See the [final findings](research/results/final/findings.md), [resource analysis](research/results/final/reproducibility.md), and [failure analysis](research/results/final/limitations.md).

The final EPA persona inference finished and collected a valid CSV and a malformed PDF. The preserved trial failed native completion and received partial rubric credit. The evaluator now handles malformed native files without losing saved results. The precise wall clock was unavailable; the reported 323.3 seconds is approximate. [Recovery and budget](research/results/final/reproducibility.md)

![JobBench Easy bar chart comparing native completion and mean weighted rubric scores across raw, persona, length-matched, and generic structured prompts](research/results/final/figures/jobbench-four-condition.png)

*JobBench Easy. Mean weighted rubric scores and native completion counts across 15 tasks per condition.*

![TerminalBench bar chart showing official success counts for the four core and three exploratory prompting conditions](research/results/final/figures/terminalbench-success.png)

*TerminalBench. Official success required both submission and a passing verifier. The core and exploratory cohorts had 10 and 5 tasks per condition, respectively.*

## Next Steps

Independent human grading validation remains outstanding. The existing blinded packets and agreement tool are ready for an authorized review. Staged controls and one repetition per task-condition limit causal claims and repeatability estimates. Test task-specific checks, compact verified state, and repeated-read detection prospectively with frozen tasks and independent evaluation. [Grading limitations](research/results/final/limitations.md)

## License

Repository licensing is pending team and Challenge Advisor approval. Upstream benchmark terms and third-party source-file restrictions apply independently. Downloaded source materials and private run evidence remain local.

## References

- [TerminalBench 2.0](https://github.com/harbor-framework/terminal-bench-2) and [Harbor](https://github.com/harbor-framework/harbor)
- [JobBench dataset](https://huggingface.co/datasets/JobBench/job-bench) and [benchmark paper](https://arxiv.org/abs/2605.26329)
- [AA-Briefcase-Lite](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite)
- [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses) and [Gemini API documentation](https://ai.google.dev/gemini-api/docs)
- [Pinned Python dependencies](research/requirements.txt)

## Acknowledgements

This work was completed in the Break Through Tech AI Studio Fall 2026 program with Anote. We thank our Challenge Advisor, Natan Vidra, and our AI Studio Coaches, Haziel Andrade and Bhavya Gopal, for their guidance and support throughout the project.

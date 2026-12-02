# Benchmark datasets

The original [JobBench Main](job-bench-dataset.csv), [TerminalBench 2.0](terminal-bench-2.csv), and [AA-Briefcase-Lite](aa-briefcase-dataset.csv) CSVs are historical preprocessing and exploratory exports. The [dataset audit](../dataset-audit.md) documents their units and coverage. They are distinct from the curated experimental selections.

## Curated experimental selections

- [Final task inventory](benchmark-cohorts/final-tasks.json) has 25 unique records. JobBench Easy covers 15 tasks across 10 occupations and 60 trials. TerminalBench 2.0 covers 10 core tasks and 40 trials. Five of those same TerminalBench tasks also belong to the enhanced exploratory wave of 15 trials. Each task appears once per benchmark split.
- [Historical task inventory](benchmark-cohorts/historical-tasks.json) identifies the original pilot, initial paid checkpoint, amended workplace validation, Gemini Main comparisons and feasibility pilots. Its condition lists record the corresponding design or attempted coverage and can include interrupted or missing outcomes. See the [experiment history](../research/results/final/experiment-history.md) for other diagnostics. AA-Briefcase-Lite is keyed by released task ID. Its published train split contains checks.
- The key is `benchmark` + `split` + `task_id`. Final records include source revision, instruction locator, SHA-256 of exact decoded instruction text encoded as UTF-8, input paths and byte-level SHA-256 hashes, evaluator locator, and cohort membership with recorded conditions. JobBench also records occupation and the rubric file hash. The TerminalBench input list fingerprints the task build context under `environment/` with evaluator-only files omitted. Container packages and externally fetched dependencies are outside those file hashes. Historical records have a smaller schema and use a saved instruction fingerprint where available.

Input references were checked against the pinned caches, frozen manifests and saved requests. JobBench Easy rubric files also matched the official Parquet rows. Cohort membership was checked against the [final trial records and statistics](../research/results/final/README.md). Those results and criterion decisions are separate from input data.

## Acquire the original inputs

- [JobBench at the pinned revision](https://huggingface.co/datasets/JobBench/job-bench/tree/d43a66575635da0d3f6cb9a20976dc1a60f3ffc9) declares MIT. For Easy, retrieve `easy.parquet` and the referenced files at that revision into `.benchmark-cache/job-bench-easy/`. Select the row by `task_id`, use its `prompt` and reference files, and evaluate with the separate rubric locator. For historical Main, the pinned retrieval code uses `tasks.parquet` and `dataset/` under `.benchmark-cache/job-bench/`.
- [TerminalBench 2.0 at the pinned revision](https://github.com/harbor-framework/terminal-bench-2/tree/69671fbaac6d67a7ef0dfec016cc38a64ef7a77c) advertises Apache-2.0. The cache is `.benchmark-cache/terminal-bench-2/`. Under each selected task, use `instruction.md` and the pinned `environment/`; reserve `tests/` for isolated evaluation.
- [AA-Briefcase-Lite at the pinned revision](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite/tree/4dec557b47d43867a1648c0974db1d8208c8b677) declares Apache-2.0. The cache is `.benchmark-cache/aa-briefcase-lite/`. Resolve the prompts and source paths through `tasks.jsonl` and keep grading materials separate.

See the [pinned retrieval implementation](../research/retrieve.py) and [reproducibility guide](../research/results/final/reproducibility.md). Benchmark acquisition can require network access. Reproducing the final statistics uses the checked-in result tables and runs offline.

Upstream repository notices do not establish clearance for every bundled asset. The curated inventory distributes metadata and checksums only. Verbatim instructions, bundled source files, rubric text, hidden tests, reference solutions, private grades and traces, and credentials are excluded. Confirm asset-level terms and required notices before redistributing any original materials.

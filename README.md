# Anote 1C prompt engineering evaluation

Does structured prompt engineering improve the completion accuracy and rubric adherence of an LLM on real-world professional tasks across diverse occupations?

This Break Through Tech AI Studio study compares raw zero-shot, simple persona, length-matched filler, and structured prompts on the same tasks. The study uses Terminal-Bench 2.0, JobBench main, and AA-Briefcase-Lite. The pinned distributions contain 158 actual tasks. AA-Briefcase-Lite contributes 63 checks across four of those tasks. Historical CSVs are in `data/`.

## Repository structure

- `data/` contains the historical dataset exports already in the team repository.
- `notebooks/` contains the benchmark preparation and exploratory workflow.
- `research/` contains pinned retrieval, task qualification, runners, evaluation, registered analysis and study documentation.
- `tools/` contains the isolated amended JobBench validation workflow and offline prototypes.
- `tests/` contains unit and provider-free Docker fixture tests.
- [Shareable evidence](research/results/README.md) indexes sanitized checkpoint results and separates paid observations from offline validation.

## Reproduce the local audit and pilot schedule

Use Python with Git and curl on the system path. Run from the checkout root.

```powershell
python -m pip install -r research/requirements.txt
python -m research.retrieve
python -m research.audit
python -m research.pilot
python -m pytest -q
```

The downloader writes ignored data to `.benchmark-cache/`. The pilot planner prints a 12-run schedule, frozen prompt hashes, and a bounded cost estimate without contacting a model provider. Docker-backed fixtures also require a running Linux Docker engine, pinned local inputs, qualified manifests, the reviewed images and a cached tokenizer. See the [team handoff](research/TEAM_HANDOFF.md) for workspace transfer and reproduction details. Use [the benchmark runner](notebooks/benchmark_runner.ipynb) from the repository root for notebook-based preparation.

With those assets available, the amended wrapper can be checked locally:

```powershell
$env:ANOTE_TEST_DOCKER = '1'
python -m pytest -q tests/test_amended_validation.py
```

The tests inject fixture responses and use the real sandbox. The paid launchers are separate and require explicit approval and a local project key. See the [validation protocol](research/AMENDED_VALIDATION.md) for the bounded command and stop rules.

## Evaluation status

Terminal-Bench uses its task-provided executable tests. JobBench checks deliverable integrity and reports blinded rubric adherence separately. AA-Briefcase-Lite uses deliverable verification plus binary and head-to-head checks. Analysis is paired at task level and reported per benchmark. The analysis CLI accepts verified JSONL trial records and filters pilot records separately from the main study.

The 12-trial paid pilot finished at $0.388176. Three trials met the completion criteria. See the [paid pilot results](research/PILOT_RESULTS.md) for condition-level outcomes, failure evidence, and the main-study recommendation. The AA judge evaluates binary adherence separately from blinded, counterbalanced pairwise preferences. The pilot runner enforces its budget with a SQLite ledger. Further paid execution requires separate spending approval.

See [progress](PROGRESS.md), [pilot costs and workbook validity](research/PILOT_COST.md), [dataset audit](DATASET_AUDIT.md), and the [December 1 advisor briefing](research/ADVISOR_BRIEF.md).

## Main-study launch and handoff

The first three frozen blocks produced five passes, six failures and one infrastructure-related missing outcome. Structured and length-matched tied on completion in the two tasks with both outcomes. A separate three-action amended JobBench block produced zero valid artifacts in four conditions. The ten-action follow-up passed offline fixture tests and awaits separate spending approval. These small, benchmark-specific observations do not establish a general prompt effect. The selected task pool, single generator, one repetition per condition, bounded evidence and adapted harness limit comparisons and generalization. The [team handoff](research/TEAM_HANDOFF.md) records the roster, ledger, recovery policy and launch history.

The [paper](research/DRAFT_PAPER.md), [slide copy](research/DRAFT_SLIDES.md), and [blog](research/DRAFT_BLOG.md) drafts use verified feasibility evidence. Main results and independent human judgments are pending.

See the [registered main-study analysis](research/MAIN_ANALYSIS_REGISTRATION.md) and [verified findings for teammates](research/VERIFIED_FINDINGS.md).

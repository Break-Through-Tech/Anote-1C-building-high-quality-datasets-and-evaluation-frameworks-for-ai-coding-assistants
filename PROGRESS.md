# Anote 1C research progress

## November 30, 2026

- Reviewed the revised evaluation outline, draft paper, milestone deck, both notebooks, advisor notes, deliverables, coach guide, lab slides, repository history and tracked dataset exports. Preserved those files and the team's historical data, EDA and classical ML work. The historical notebook contains no saved LLM experiment outputs.
- Retrieved and audited all three pinned upstream datasets. The 217 historical records include 63 AA checks on four tasks. The experimental unit is the task, giving 158 tasks across the distributions. See the [dataset audit](DATASET_AUDIT.md).
- Implemented and tested the complete 12-trial pilot locally with injected API fixtures. It stages only permitted inputs, runs generation code offline, saves and verifies the files, grades real artifact evidence, and exports per-trial results, separate AA pairwise outcomes and a blinded review sample.
- The complete mock run produced 20 files, exercised four executions of the upstream Terminal-Bench test, and recorded 124 JobBench criterion verdicts and 48 AA binary verdicts. The optimized mock test deliberately injects a malformed pairwise verdict and verifies that it is retained unscored without an automatic retry. Resuming reuses the checkpoints without transport calls. Mock judgments test data flow.
- The paid pilot completed all 12 trials. Three trials completed their task and eight artifacts were saved and matched their manifest hashes. The ledger settled 25 requests at $0.388176. Both pinned snapshots were verified. The remaining shared balance is unconfirmed.

## Pilot design and isolation

Use one trial per condition on Terminal-Bench `regex-log`, JobBench `supply_chain_managers__task1`, and AA-Briefcase-Lite `w1_t2`. One pinned generation snapshot, `gpt-5.4-mini-2026-03-17`, runs every condition with temperature 0, top-p 1 and reasoning effort none. A common harness asks the model for a data-inspection script where the task has inputs, then a deliverable-generation script. The original raw user message is unchanged. The same staged inputs, codec, subprocess limits and output naming apply to all conditions of a task. The structured and length-matched prompts have identical token counts for these three tasks.

Fresh offline Docker containers run untrusted scripts with read-only inputs, no API key, no host-write mount and bounded CPU, memory, time, process count and export size. AA references and JobBench task inputs are allowlisted. Evaluator criteria, official test files, task cards and reference answers are excluded from generation mounts and requests. Terminal-Bench runs the unmodified `regex-log` upstream test in a fresh offline verifier container with the prescribed test dependencies installed at image build. It preserves pytest output and a machine-readable report. This uses a narrower local adapter with a prebuilt Python environment and a bounded timeout in place of the official online bootstrap and Harbor agent harness.

JobBench and AA completion are independent file checks. JobBench uses one blinded criterion batch per trial. Missing workbook and SOP items are zeroed by the reviewed item map. The negotiation brief is still required for completion. The current pilot rubric does not contain a dedicated negotiation-brief item. JobBench deliverable names are fixed harness conventions because the source task only specifies formats.

## Approved AA scoring and deviations

Use the 55 single-submission checks for binary rubric adherence. The eight AQ and P checks are separately reported as structured wins, losses and ties against each of raw, persona and length-matched. Each pair joins outputs from the same task and trial. An independently seeded permutation assigns positions with structured first in exactly three of the six comparisons per task/trial, once per control across AQ and P. This also varies the first position within each check type. The judge gets anonymous A/B evidence and the benchmark's actual comparison criteria. Condition mapping stays in the research log. A missing or invalid required artifact loses to a verifiable one. If both are missing or invalid, the pair ties and is explicitly tagged as a completion default. An extraction or judge infrastructure error leaves the comparison unscored.

The public release distinguishes binary single-artifact criteria from head-to-head preferences, including ties. Its public files include the binary judge prompt and pairwise check definitions. The full AA leaderboard uses multiple judges, richer artifact processing and Elo aggregation across models. Our fixed `gpt-5.4-2026-03-05` judge, local pairwise prompt, same-model condition comparison and raw win/loss/tie reporting are study adaptations. The pilot exposes workbook cell values, formulas, number formats, tab order, widths and merged ranges through bounded excerpts. It does not recalculate or visually render workbooks, which limits presentation and formula-integrity judgments. We save full extracted evidence locally and flag clipped excerpts. The pilot task contributes 12 binary checks per condition and two check types across three controls, for 48 binary judgments and six pairwise decisions. [Official AA methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking#aa-briefcase-v1-1) | [Pinned Lite release](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite/tree/4dec557b47d43867a1648c0974db1d8208c8b677)

## Cost and paid readiness

| API stage | First attempts | Maximum first-attempt cost |
| --- | ---: | ---: |
| Input inspection and file generation | 20 | $0.8118 |
| JobBench grading | 4 | $0.5100 |
| AA binary grading | 4 | $0.7080 |
| AA pairwise grading | 6 | $0.5340 |
| First-attempt maximum | 34 | $2.5638 |
| Automatic retries | 0 | $0.0000 |
| Local Docker and tool API fees | | $0.0000 |
| Additional uncertainty reserve | | $0.2500 |
| Total design bound | | $2.8138 |

The proposed cap is $2.82. Expected usage is $0.43 to $0.85, a planning scenario grounded in local tokenization and assumed output lengths. The hard ceiling covers up to 1,152,000 reserved input token-equivalents and 105,200 output tokens. Each AA binary request grades all 12 criteria independently against one artifact, producing 48 criterion verdicts overall. Failed responses are retained for manual review. An uncertain transport failure retains its reservation and stops the run for reconciliation. See [the detailed cost analysis and AA validity notes](research/PILOT_COST.md).

The pilot measures feasibility, grader behavior and cost. Main experiments retain three trials per condition where feasible. If the full $20 remains, allocating the pilot cap leaves $17.18. A mixed-benchmark planning target is 132 to 204 main runs in whole task blocks, pending measured costs. The actual shared balance, model access, cohort eligibility, and main-study adapters remain open. Paid calls require explicit spending authorization.

The authorized $2.82 run passed the pinned model access checks. All 12 trial checkpoints and six pairwise records are complete. No further paid runs have been authorized or started. See the [paid pilot results and main-study recommendation](research/PILOT_RESULTS.md).

The offline follow-up diagnosed all four terminal failures, three output-limit stops and two generated-code runtime failures. Targeted repairs of diagnostic copies produced valid file sets without changing the original outcomes. A blinded review packet includes every valid JobBench and AA submission. The [calibration proposal](research/CALIBRATION.md) requests $3.93 for a separate 12-trial block. No calibration calls have been made.

The authorized calibration later completed all 12 trials at $0.607713. Initial completion was 6/12 and final completion was 8/12. Two of three corrections recovered valid workplace deliverables. Terminal-Bench remained 0/4 and workplace rubrics remained near the floor. All six AA pairwise judgments compared real workbooks. Combined pilot and calibration spending is $0.995889. The [calibration report](research/CALIBRATION_RESULTS.md) includes phase-specific outcomes and the [main analysis design](research/MAIN_STUDY_DESIGN.md). No main-study calls have started.

The [final validation](research/FINAL_VALIDATION.md) confirmed exact prompt and staged-source parity and found concrete gaps in AA scan access, excerpt grading and new-task adapters. It records two questionable judge rationales without altering the recorded scores. A six-trial, independently judged stronger-generator comparison has a proposed $2.33 cap and has not been authorized or run.

Work's offline implementation was reused for a [same-model reasoning diagnostic](research/REASONING_DIAGNOSTIC.md) with a $1.48 cap pending approval. The six mock trials exercised its command and file paths without spending. A separate [six-task fallback](research/MAIN_READINESS.md) passed qualification across all three benchmarks. The 48-trial mock main run produced paired fixture analysis. No independent human scoring or paid diagnostic or main run has started.

## Reproduction

Run from the repository root with Python, Git, curl and Docker Desktop.

```powershell
python -m pip install -r research/requirements.txt
python -m research.retrieve
python -m research.audit
docker build -f research/Dockerfile -t anote-research-files:1 research
python -m research.pilot
python -m research.run_pilot --estimate
$env:ANOTE_TEST_DOCKER = '1'
$env:ANOTE_TEST_PILOT = '1'
python -m pytest -q -p no:cacheprovider
Remove-Item Env:ANOTE_TEST_DOCKER, Env:ANOTE_TEST_PILOT
```

After spending approval only, load the team key into the current shell without echoing it, then run the paid command.

On Windows, the launcher performs the masked key entry, model checks, and $2.82 run in one short-lived PowerShell process.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1
```

For a shell with an existing credential workflow, the equivalent manual steps are below.

```powershell
$pilotKey = Read-Host 'OpenAI API key' -AsSecureString
$pilotKeyPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($pilotKey)
try { $env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pilotKeyPtr) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pilotKeyPtr); $pilotKey.Dispose() }
python -m research.run_pilot --paid-cap-usd 2.82 --output .experiment-runs/pilot
Remove-Item Env:OPENAI_API_KEY
python -m research.analyze .experiment-runs/pilot/pilot.jsonl --stage pilot --trials 1
```

Use the same output path and cap to resume. The ignored output directory contains submissions, extracted evidence, the raw API response ledger, official terminal verifier evidence, per-trial and pairwise results, and the human review packet. Share `human-review/` with the reviewer and keep `review-key.json` and the other logs with the research team.

The reasoning diagnostic finished with five usable outcomes and one transport interruption. It settled at $0.380578 and retained a $0.062001 reservation. Recommend GPT-5.4 mini at none and the qualified six-task main roster under an $18.28 combined cap, pending approval. [Verified findings](research/VERIFIED_FINDINGS.md)

The sequential GPT-5.2 alternative uses one run per condition and admits balanced task blocks by actual committed spending. The new HR specialist task passed offline file and sandbox qualification. The earlier six tasks retain priority. See [sequential configuration](research/MAIN_READINESS.md).

The free-tier Gemini compatibility probe is separate from main-study evidence and from the GPT-5.2 fallback. It compares Hydrogen and Flash-Lite on two existing workplace calibration tasks and checks Decision 1 against two workbook controls. Live results require the unbilled project credential. See [Gemini suitability probe](research/GEMINI_PROBE.md).

Live Gemini probes found two Hydrogen infrastructure interruptions and material Flash-Lite workplace quality limitations. Decision 1 agreed on four mechanical formula labels. The bounded free-tier follow-up adds the official regex task and a small workbook-substance control. Recommend the frozen GPT-5.2 sequential configuration for 24 to 28 runs, subject to the separate $18.39 approval. See [Gemini suitability probe](research/GEMINI_PROBE.md).

The Gemini follow-up confirmed three Hydrogen HTTP 503 interruptions, a Flash-Lite official regex failure, and a Decision 1 substantive-control mismatch. GPT-5.2 generation and GPT-5.4 workplace judging are finalized. The masked main launcher is ready pending approval. The initial core and pre-outcome candidate order are recorded in [main expansion](research/MAIN_EXPANSION.md).

The offline batch reconciled all 158 task records. Eleven passed qualification controls, including four requiring expansion registration. Ten attempted tasks remain blocked, three are excluded from main use, and 134 have no task-level runtime attempt. The initial launcher and frozen order remain unchanged. See [task qualification](research/TASK_QUALIFICATION.md).

The production-path expansion now registers 17 offline-qualified tasks (five Terminal-Bench, eleven JobBench and one AA). It uses official task images and isolated upstream tests, with pinned independently retrieved JobBench search documents. No paid calls were made. [Expansion](research/MAIN_EXPANSION.md).

The executable roster was frozen at 22 eligible tasks after production-path offline controls. The study is awaiting approval of a single $18.39 spending cap. The main-study results tables and analysis handoff are wired and have been tested only with fixtures. See [teammate handoff](research/TEAM_HANDOFF.md).

# Main-study offline gate

The qualified fallback has six independent tasks, four conditions and two repeats, for 48 planned trials. It excludes the three pilot, calibration and reasoning-diagnostic tasks. The target of 13 and the nine-task fallback are deferred because neither roster has sufficient verified task adapters. Preserve the fixed 48-trial block for the deadline. Do not add tasks after looking at main results.

| Benchmark | Qualified task | Qualification |
| --- | --- | --- |
| Terminal-Bench | log-summary-date-ranges | Pinned public environment, command feedback, state retention, evaluator-only positive control and no-submission failure. |
| JobBench | Purchasing agents task 3 | Nine starter files. CSV, two XLSX and DOCX format controls. Names are harness conventions for the four unnamed original deliverables. |
| JobBench | Secretaries and administrative assistants task 1 | Six starter files. XLSX and PDF controls. |
| JobBench | Social science research assistants task 1 | Six starter files. Notebook and DOCX controls. The notebook is validated as a format, with scientific Python and plotting installed. Computational and reporting quality need review. |
| JobBench | Sociology teachers task 1 | Four starter files. XLSX and DOCX controls. |
| AA-Briefcase-Lite | w1_t3 | PowerPoint positive/empty controls. The permitted PDF inventory exactly matches w1_t2, so all five OCR derivatives were reused after source-hash verification. |

Workplace controls checked access to the pinned inputs, absence of generation-side tests and credentials, required output formats and rejection of an empty submission. They establish executability and file integrity. They cannot measure the quality of a generated memo, notebook, presentation or workbook. No selected JobBench task needs a separate search bundle. The roster was selected by task independence, starter availability, distinct occupations and validated output formats. No model responses were used for selection.

## Cost and launch gates

| Scope | Generation including contingency | Automated grading including AA pairwise | Combined hard envelope |
| --- | ---: | ---: | ---: |
| Six qualified tasks, 48 runs | $10.39 | $7.89 | **$18.28** |
| Nine tasks, 72 runs, if three additional terminal tasks qualify | $14.71 | $7.89 | **$22.60** |

Generation includes $0.25 contingency. Grading covers 32 JobBench calls ($4.08), two AA binary batches for each of eight submissions ($2.736), and 12 blinded AA preferences ($1.068). Grading has no automatic paid retry. These are reservation bounds. A nine-task launch needs a higher confirmed balance or a tighter measured envelope. The three additional terminal candidates passed evaluator positive and empty controls. Their main-runner integration is pending. Thirteen tasks are unqualified.

The proposed launch freezes GPT-5.4 mini `gpt-5.4-mini-2026-03-17` at reasoning effort `none` and uses `gpt-5.4-2026-03-05` for blinded workplace grading. The local ledgers commit $1.438468 including the unresolved charge. The full $18.28 study envelope leaves $0.281532 of the original $20, assuming no other team usage. All conditions keep the same capability and resource limits. Confirm the shared balance before seeking separate main-run approval. If measured spending later permits expansion, qualify and approve whole independent task blocks using reproducible eligibility criteria. Keep pilot, calibration and diagnostic tasks outside the primary analysis.

## Reproduction

```powershell
docker build --build-arg MAIN_FORMATS=1 -t anote-research-files:1 -f research/Dockerfile research
python -m research.main_runner --qualify
python -m research.main_runner --mock .experiment-runs/main-mock
python -m research.analysis.grade_main --mock
python -m research.analyze .experiment-runs/main-mock/automated-review/scored.jsonl --stage main --trials 2 --mock
```

The offline fixtures generated 48 scored records and 12 AA pairwise records. Fixture results establish wiring. Actual judge reliability still needs evidence. Automated workplace grading is blinded and records criterion-level evidence. Visual layout, workbook formula traces and evidence that cannot fit within the text budget can remain unevaluable. Keep the full artifacts and report score availability. Human review can separately validate difficult criteria if capacity exists. See [registered analysis](main-analysis-registration.md).

After separate approval, the six-task commands are:

```powershell
if (Test-Path .benchmark-cache/deps) { $env:PYTHONPATH = (Resolve-Path .benchmark-cache/deps).Path }
$env:TIKTOKEN_CACHE_DIR = (Resolve-Path .benchmark-cache/tokenizer).Path
python -m research.main_runner --paid-cap-usd 10.39 --effort none
python -m research.analysis.grade_main --paid-cap-usd 7.89
python -m research.analyze .experiment-runs/main/automated-review/scored.jsonl --stage main --trials 2
```

## Budget reassessment

The calibration ledger separates generation from rubric and pairwise judgment. Reweighting its actual token counts to six tasks and one repeat yields about $0.71 in mini generation and $0.82 in GPT-5.4 grading, including two AA binary batches. These are historical-usage scenarios. Main tasks, artifact evidence and generator behavior can change them.

A proposed alternative uses the six qualified tasks once per condition with GPT-5.2 at reasoning effort none, the current output and tool limits, and the independent GPT-5.4 judge. Its modeled ceiling is $18.388 including $0.25 contingency, with no automatic paid retries. GPT-5.2 is a capability candidate based on published professional-work results. Local workplace gains are unverified. The one-repeat runner and generator configuration need a small offline wiring check before launch. No paid execution was initiated.

## Sequential one-run implementation

The proposed sequential study uses GPT-5.2-2025-12-11 at none and the existing GPT-5.4 judge. The task order is Terminal log summary, AA deck, purchasing, administrative assistance, social science, sociology, then the starter-only human resources task. Order is frozen before paid outputs. Every admitted task gets all four conditions. Admission depends solely on whether settled charges, unresolved reservations, the $0.25 contingency and the entire next generation-plus-grading block fit under $18.39. There is no paid retry. The seventh block is optional under that rule. Per-block bounds are $2.016 for Terminal, $4.338 for AA and $2.946 for each JobBench task.

The new runner shares a single ledger between generation and grading, checkpoints each cell, pins the source and prompt hashes, and writes cumulative scored records. Infrastructure interruptions retain their reservations and remain missing in the analysis. Existing runs and ledgers remain separate. Notebook evidence includes saved output text without executing the notebook. Presentation evidence includes slide text and counts of images, tables and charts. Layout and rendering remain unverified.

```powershell
if (Test-Path .benchmark-cache/deps) { $env:PYTHONPATH = (Resolve-Path .benchmark-cache/deps).Path }
$env:TIKTOKEN_CACHE_DIR = (Resolve-Path .benchmark-cache/tokenizer).Path
python -m research.analysis.sequential_main --qualify-extra
python -m research.analysis.sequential_main --mock .experiment-runs/main-sequential-mock
python -m research.analyze .experiment-runs/main-sequential-mock/scored.jsonl --stage main --trials 1 --mock
```

After separate approval, run with the API key securely set in the process.

```powershell
python -m research.analysis.sequential_main --paid-cap-usd 18.39
if ($LASTEXITCODE -ne 0) { throw 'Sequential study stopped' }
python -m research.analyze .experiment-runs/main-sequential/scored.jsonl --stage main --trials 1
```

The seventh task can start if prior sequential settled charges and active reservations total at most $15.194. The first six fit their full bounds if no other team spending changes the available balance. At most 28 runs can execute under this roster. Training and development and data entry were inspected as candidates. The nominated training template needs reference provenance confirmation, and data entry needs a validated OCR path for ten scanned forms. Both remain outside the initial executable order.

For the initial paid study once approved, the masked launcher is `powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1 -SequentialMain`. The first six tasks and conditional HR form the initial tranche. See the [frozen expansion queue](main-expansion.md) for offline controls and admission rules.

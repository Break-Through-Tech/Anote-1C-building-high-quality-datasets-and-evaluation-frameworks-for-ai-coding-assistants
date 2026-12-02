# Offline readiness and model comparison

The pilot and calibration remain historical results under the original execution policy. The revised Terminal-Bench controls and workplace input checks ran locally. Neither the six-run comparison nor the main study has launched.

## Verified offline

| Area | Evidence | Remaining qualification |
| --- | --- | --- |
| Terminal-Bench 2.0 | The pinned dataset and declared task images passed command feedback, within-trial file persistence, generation-side isolation, upstream reference-solution checks and no-submission checks for `regex-log` and `log-summary-date-ranges`. The tool runs one shell command per turn and returns exit status, stdout and stderr. Workspaces start fresh and run offline under an unprivileged user. | The local adapter supports reviewed file-output tasks. Its verifier uses the upstream pytest file with dependencies preinstalled in a separate image. It skips the official network bootstrap and has stricter time, tool and resource limits. Additional tasks require their own environment and verifier qualification. |
| JobBench | The generation container read all four starter files for the selected supply-chain task. The probe opened both CSVs, enumerated a SQLite table and opened the SOP document. The saved raw deliverables passed file integrity and an empty submission failed. | The source test covers this starter-only task. Search-dependent tasks need their own access checks. Completion establishes file integrity. Reviewers still need to validate substantive performance. |
| AA-Briefcase-Lite | The OCR pass considered all 41 permitted PDFs for `w1_t2`. Five sidecars added 5 files to the original 149. The analyst extract and supermarket commitments summary yielded 4,391 and 3,282 OCR characters. Three pages from the long market-study report yielded no OCR text. The generation container read and hashed the full 154-file input bundle. | OCR is an additional reading aid. Reviewers should check references where scan layout, charts or OCR accuracy matter. New AA tasks need their own controls. |
| Workplace adjudication | The new packet includes eight blinded submissions, full artifacts, formulas and cached values by cell, and criterion scorecards with an insufficient-evidence option. It omits the mapping and automated verdicts. | Two independent readers need to score the artifacts and resolve disagreements. A header alone cannot show how ABC classification affects decisions. The cited AA spelling phrase does not support the recorded rationale. The underlying verdicts remain pending review. |

Harbor's v0.27.0 documentation supports a host-side custom agent that can control the task environment from outside the container. That is the recommended route if official workflow fidelity becomes the priority. Harbor and Terminus 2 themselves were not run. The local controls are a shorter qualification route for the two reviewed tasks, with the model transport still to be integrated into a live comparison runner. [Harbor release](https://github.com/harbor-framework/harbor/releases/tag/v0.27.0) · [Custom agent interface](https://docs.harborframework.com/agents/custom-agents)

## Proposed capability comparison

The two-model proposal below is retained as Work's original audit. The current proposal holds GPT-5.4 mini fixed and changes reasoning effort only. See the [six-run reasoning diagnostic](reasoning-diagnostic.md) and the [separately qualified main-study fallback](main-readiness.md).

One raw-prompt trial per model on each original calibration task. Use the GPT-5.4 mini and GPT-5.4 snapshots, with Chat Completions, reasoning effort `none`, temperature 0 and top-p 1 in both arms. Official model context windows are 400,000 and 1,050,000 tokens respectively. The study uses much smaller request limits shared by both models. The terminal arm uses the same JSON command format on both models, and workplace scripts use the same text response format. A fixture transport confirmed payload equality apart from model ID. Keep both model credentials host-side. GPT-5.4 is a candidate generator, so both workplace arms use independent human scoring. [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [GPT-5.4](https://developers.openai.com/api/docs/models/gpt-5.4)

| Request type | Maximum per run | Input reservation | Completion limit |
| --- | ---: | ---: | ---: |
| Terminal command or submit | 6 | 16,000 | 1,500 |
| Workplace inspection | 1 | 18,000 | 1,800 |
| Workplace production | 1 | 38,000 | 8,000 |
| Workplace public-check correction | 1 | 60,000 | 8,000 |

Both models together reserve up to **$1.9357** before a **$0.25** reserve, or **$2.1857** total under the proposed **$2.33 cap**. The earlier point estimate was based on the scripted terminal path. There is no measured average for interactive execution. The six mock trials exercised the shared ledger, matched request settings, persistent terminal feedback, isolated scoring, OCR visibility, workplace correction, and cap rejection before transport. The terminal submissions deliberately failed correctness and the workplace fixtures passed file integrity. Mock outcomes are test controls. The command has no live execution entry point. Approval, reviewer availability, and a persistent live run manifest and ledger are required before dispatch.

## Reproduce the checks

Run these from the repository with the research dependencies and declared public images installed. Keep evidence under new paths.

```powershell
python -B -m research.terminal_offline .benchmark-cache/terminal-bench-2
docker build -t anote-research-ocr:1 -f research/Dockerfile.ocr research
python -B -m research.offline_sources .benchmark-cache w1_t2 .benchmark-cache/aa-ocr-w1-t2
python -B -m research.offline_workplace .benchmark-cache .benchmark-cache/aa-ocr-w1-t2 .experiment-runs/calibration
python -B -m research.offline_adjudication .experiment-runs/calibration/human-review .experiment-runs/calibration-offline-adjudication
python -B -m research.offline_comparison
python -B -m research.offline_comparison --mock .benchmark-cache .benchmark-cache/aa-ocr-w1-t2
```

## Main-study gate

Keep GPT-5.4 mini provisionally. Freeze the eligible roster and independent scoring policy before opening main outcomes. A broader roster has not been qualified. For every added task, demonstrate usable inputs, a passing fixture, a failing or empty control and evaluator isolation. Then validate the main runner on that manifest. Prioritize independent tasks with two repeats per condition and report AA descriptively. The present controls support a small diagnostic and advisor discussion.

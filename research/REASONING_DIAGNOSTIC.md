# Reasoning effort diagnostic

Use one raw-prompt trial per effort on the three historical tasks. Both arms use `gpt-5.4-mini-2026-03-17`, the same source hashes, OCR derivatives, isolated environments and feedback policy. The terminal arm uses Work's bounded command loop. The workplace arms retain one inspection, one production attempt and one corrective turn. The order is seeded. These six outcomes are excluded from primary main-study analysis.

Both arms omit explicit temperature and top-p because the medium effort request cannot accept them. The supported request payload changes only `reasoning_effort` when the messages are the same. The terminal command or submit allowance is 4,000 combined output tokens per request. Workplace limits are 5,000 for inspection and 12,000 each for production and correction. Billed output includes reasoning tokens. Save the reported reasoning token component alongside total output. Keep byte-based input reservations and no automatic retries. [Model settings and prices](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Parameter compatibility](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.4) · [Output token accounting](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)

| Phase | Maximum calls across both arms | Maximum input / output per call | Cost at standard uncached rates |
| --- | ---: | ---: | ---: |
| Terminal | 12 | 16,000 / 4,000 | $0.360 |
| Workplace inspection | 4 | 18,000 / 5,000 | $0.144 |
| Workplace production | 4 | 38,000 / 12,000 | $0.330 |
| Workplace correction | 4 | 60,000 / 12,000 | $0.396 |
| Reserve | | | $0.250 |
| **Cap** | | | **$1.480** |

A planning range of $0.25–$0.70 assumes the historical raw trials' visible lengths, extra medium reasoning and fewer than all possible corrective calls. There is no measured token use for medium effort on these tasks. The independent evaluation uses the official Terminal-Bench verifier and blinded full-artifact human criterion review for workplace outputs. No API judging is budgeted.

After explicit approval, from the repository root on Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1 -ReasoningDiagnostic
```

With `OPENAI_API_KEY` already set securely in the current process and the research dependencies available, the equivalent command is `python -m research.reasoning_diagnostic --paid-cap-usd 1.48`. The launcher prompts for the key with masking. It checks the pinned snapshot, historical ledger charges and the workspace before generation. Results go to `.experiment-runs/reasoning-diagnostic/`. The supplied `--estimate` and `--mock OUTPUT` modes never contact the OpenAI API.

Use completion, valid-artifact quality, cap hits, cost and runtime across tasks when choosing a common effort for main. One run per arm and task cannot measure a stable reasoning effect. Do not select an effort based on which prompt condition wins.

## Resume after a response read timeout

Run from an API-configured PowerShell terminal:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1 -ResumeReasoning
```

The launcher reuses the original $1.48 ledger and checks the frozen implementation, task inputs and container images. Settled responses and completed trial checkpoints are reused. An interrupted generation with an unsettled charge is recorded separately with unknown completion. Its reservation continues to count against available spending. The launcher skips that cell and proceeds to the other eligible cells. Generation requests with a completion allowance of at least 5,000 tokens use a 420-second socket timeout. Shorter generation requests use 210 seconds. An interrupted request is never automatically resent.

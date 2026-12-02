# Pilot API cost analysis

The recommended configuration covers 12 task executions, one task per benchmark and one trial per condition. It keeps the same pinned generator and judge. The conservative authorization is **$2.82**. The expected planning range is **$0.43 to $0.85** on the standard endpoint, assuming all submissions can be graded and no failures are manually rerun. No paid usage has been observed.

## Previous ceiling

The earlier $5.1342 first-attempt ceiling reserved 2,088,000 input token-equivalents and 134,000 output tokens across 82 calls. It treated bytes of serialized API payload plus framing as an upper bound for input tokens and charged every request at its maximum output length. The $10.5184 bound doubled this ceiling to allow a retry on each request and added a $0.25 reserve.

| Benchmark | Generation | JobBench rubric | AA binary | AA pairwise | First-attempt ceiling |
| --- | ---: | ---: | ---: | ---: | ---: |
| Terminal-Bench | $0.2994 | | | | $0.2994 |
| JobBench | $0.2994 | $0.5100 | | | $0.8094 |
| AA-Briefcase-Lite | $0.2994 | | $3.1920 | $0.5340 | $4.0254 |
| Total | $0.8982 | $0.5100 | $3.1920 | $0.5340 | $5.1342 |

AA binary grading contributed 62% of the old first-attempt ceiling. Its 48 requests each repeated the task and workbook context. The old AA binary input allowance alone cost $2.76, 54% of the first-attempt ceiling. All judging accounted for $4.2360, or 83%. The old input and output totals cost $4.0440 and $1.0902 respectively.

## Optimized configuration and hard ceiling

Use GPT-5.4 mini snapshot GPT-5.4-mini-2026-03-17 for inspection and generation at $0.75/$4.50 per million uncached input/output tokens. Use GPT-5.4 snapshot GPT-5.4-2026-03-05 for judging at $2.50/$15.00. All generation conditions use the same decoding values and task-specific tooling. Billing assumes the standard OpenAI endpoint with no cache discount. Docker and local verifiers have no API fee. [Generation model](https://developers.openai.com/api/docs/models/gpt-5.4-mini) | [Judge model](https://developers.openai.com/api/docs/models/gpt-5.4)

| Benchmark and stage | Model | Calls | Reserved input equivalent | Max output tokens | Input USD | Output USD | Total USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Terminal-Bench generation | GPT-5.4 mini | 4 | 152,000 | 22,000 | 0.1140 | 0.0990 | 0.2130 |
| JobBench inspection and generation | GPT-5.4 mini | 8 | 224,000 | 29,200 | 0.1680 | 0.1314 | 0.2994 |
| JobBench binary rubric items | GPT-5.4 | 4 | 120,000 | 14,000 | 0.3000 | 0.2100 | 0.5100 |
| AA inspection and generation | GPT-5.4 mini | 8 | 224,000 | 29,200 | 0.1680 | 0.1314 | 0.2994 |
| AA binary adherence | GPT-5.4 | 4 | 240,000 | 7,200 | 0.6000 | 0.1080 | 0.7080 |
| AA pairwise AQ and presentation | GPT-5.4 | 6 | 192,000 | 3,600 | 0.4800 | 0.0540 | 0.5340 |
| Total | | 34 | 1,152,000 | 105,200 | 1.8300 | 0.7338 | 2.5638 |

Add $0.25 for the uncertainty reserve and $0 for tool API fees or automatic retries. The calculated design bound is $2.8138 and the authorization rounds up to $2.82. Benchmark subtotals are $0.2130 Terminal-Bench, $0.8094 JobBench and $1.5414 AA.

The `regex-log` task has no source files, so every condition skips the otherwise redundant inspection call. For workbooks, the AA binary judge sees all 12 pilot criteria and one artifact per request, with independent keyed pass/fail and evidence fields. JobBench already batches by submission. AA pairwise comparisons still run individually, with anonymous, counterbalanced A/B order. The 48 AA binary verdicts and six pairwise decisions remain in the design. An invalid batch is retained for manual review instead of being scored as a failure or retried automatically. A transport interruption leaves the reservation in the ledger and stops execution pending reconciliation. Batching can correlate criteria or make an invalid response cost a whole grade, so the study needs a human agreement check before main-study use.

## Expected spending scenario

These are per-request planning ranges, grounded in local tokenization of pinned task and rubric text, file inventories and synthetic excerpts. Dense synthetic AA evidence produced about 11,800 input tokens for one binary batch and 5,500 to 5,840 for a pairwise request. JobBench with synthetic evidence was about 4,020 input tokens before provider framing. Output ranges are assumptions about script length and response verbosity. They are not observed paid measurements or confidence intervals.

| Phase | Calls | Input tokens per call | Output tokens per call | Estimated USD across calls |
| --- | ---: | ---: | ---: | ---: |
| Terminal-Bench generation | 4 | 650–1,100 | 200–750 | 0.006–0.017 |
| JobBench inspection | 4 | 1,000–1,900 | 350–1,200 | 0.009–0.027 |
| JobBench generation | 4 | 1,600–3,500 | 1,800–4,500 | 0.037–0.092 |
| JobBench rubric | 4 | 4,500–8,000 | 900–2,400 | 0.099–0.224 |
| AA inspection | 4 | 2,800–3,300 | 500–1,300 | 0.017–0.033 |
| AA generation | 4 | 3,200–5,500 | 2,000–4,800 | 0.046–0.103 |
| AA binary batch | 4 | 10,000–14,000 | 600–1,300 | 0.136–0.218 |
| AA pairwise | 6 | 5,000–7,000 | 100–350 | 0.084–0.137 |
| Total | 34 | | | **0.43–0.85** |

Usage comes from provider response metadata, with the published cached-input rate applied to reported cache hits. The budget ledger admits requests at uncached rates and the client explicitly requests the standard service tier. The reserve is unused budget, with ambiguous requests held separately.

## Cheaper alternatives

- GPT-5.4 nano costs $0.20/$1.25 per million tokens. GPT-6 Luna costs $0.10/$0.50. Replacing the generator across all conditions yields approximate ceilings of $2.22 and $2.10 respectively at identical token limits, but their task-specific file and code performance is unmeasured. GPT-5 mini costs $0.25/$2.00 and is labeled deprecated. [GPT-5.4 nano](https://developers.openai.com/api/docs/models/gpt-5.4-nano) | [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) | [GPT-5 mini](https://developers.openai.com/api/docs/models/gpt-5-mini)
- Using GPT-5.4 mini for judging would lower the design bound to about $1.59. Judge agreement on evidence-heavy rubric and preference decisions is unmeasured, and sharing the generator's exact model could introduce self-preference. GPT-6.1 Terra at $1.00/$5.00 would give a bound of about $1.74 under the same envelopes, subject to validating judge agreement and request settings. Neither substitution is needed for the recommended cap. [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini) | [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra)
- Provider Batch would preserve each judge prompt and its isolation. Moving only the 14 judge requests to Batch at the documented 50% discount would reduce the bound to about $1.94 with the same models. It requires an asynchronous adapter and a completion window of up to 24 hours. Consider it for the main experiment where timing permits. The current pilot runs synchronously. [OpenAI Batch API](https://developers.openai.com/api/docs/guides/batch)

## AA evidence validity

Workbook excerpts retain formulas, stored cell values, tab order and selected formatting metadata. A size-balanced head/tail excerpt can omit the decisive rows, intermediate calculations, or references in the middle of a sheet. Dense outputs can lose a larger fraction of their evidence, so the omission can correlate with a prompt condition. An otherwise correct artifact may be marked unsupported, or a pair may look tied because the distinguishing material was clipped. Reading formulas also does not verify their recalculation, cached results, live cross-sheet linkage, or visual effects such as clipped width and overflow. The presentation checks are especially affected.

The runner saves the full extracted evidence, the exact excerpts, and the original workbook. For this pilot the blinded reviewer packet includes all four AA workbook submissions. Compare criterion and presentation judgments against the full workbook in spreadsheet software, including recalculation when relevant. Flag excerpt-sensitive verdicts and position assignments before interpreting condition differences. Keep the same evidence policy across all conditions. For the main study, use the pilot disagreement results to decide between richer uniform evidence, criterion-targeted extraction frozen before execution, or blinded human evaluation for criteria the excerpt cannot support.

## Main-study capacity

If the full original $20 is still available, allocating the $2.82 pilot cap leaves $17.18 for planning. At expected pilot usage, the ledger would instead leave approximately $19.15–$19.57 before any other team spending. A complete task block has 12 runs across four conditions and three trials.

| Assumed average main cost per run | Whole task blocks at $17.18 | Main runs |
| ---: | ---: | ---: |
| $0.12 | 11 | 132 |
| $0.08 | 17 | 204 |
| $0.05 | 28 | 336 |

Use 132–204 runs as a planning target, with 336 as a favorable cost scenario. These are mixed-benchmark planning assumptions for more difficult tasks and richer evidence, not guaranteed capacity. At the pilot's hard per-run allowances, a 36-run main block containing one comparable task from each benchmark would cost up to $7.6914 before global reserve. Terminal image and file adapters, the AA workbook-only validation, safety eligibility, and measured usage still constrain the main cohort. Preserve pairing, keep all three benchmarks, and allocate whole blocks after the paid pilot. With $17.18, all 1,896 proposed runs would need to average under one cent apiece.

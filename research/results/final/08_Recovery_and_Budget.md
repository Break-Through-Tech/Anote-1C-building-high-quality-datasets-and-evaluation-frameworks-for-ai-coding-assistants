# Recovery and budget

The Easy EPA persona trial made 40 inference attempts and received 40 responses. It submitted on action 40, and both requested files were collected before the validator raised a PDF stream error. The original malformed PDF was 16 bytes and began with Draft. It remains untouched, as does the valid CSV. The offline evaluator fix classifies a malformed PDF as invalid_format and allows sibling artifacts to be checked. Related malformed CSV, notebook, and workbook cases received defensive parser handling. The offline test run returned 15 passes and one skip.

The recovery reconstructed the execution record from the saved trace and files and kept the original interrupted index separately. Native completion is false. Input was 288,592 tokens and output was 28,582, with no confirmed truncation. Recorded API time totaled 103.79 seconds. Active time of about 323.3 seconds estimates elapsed time from the first request file to the last artifact save. The original exact wall clock was unavailable and the estimate is labeled in the data.

All 20 follow-on controls used 378 inference attempts, including one 503 on EPA length-matched, and 80 token-count requests. The final persona used 40 of those inference attempts and no additional count calls. No repeat generation or evidence repair occurred.

| Local OpenAI ledger item | USD |
| --- | ---: |
| Settled API spending across paid cohorts | 8.439294 |
| Provider-linked unresolved holds | 0.321122 |
| Additional unverified ledger precaution | 0.054337 |
| Shared contingency | 0.250000 |
| Spendable under the original 20-dollar cap | 10.935247 |

The linked holds include the interrupted chess request. Settled ledger charges and outstanding holds are distinct from historical run ceilings. Free Gemini activity is reported as quota use. Local ledgers are not an independent provider invoice audit.

[Current paid-run ledger](results/current-paid-ledger.csv) · [Final control execution and grades](results/final-control-trials.csv)

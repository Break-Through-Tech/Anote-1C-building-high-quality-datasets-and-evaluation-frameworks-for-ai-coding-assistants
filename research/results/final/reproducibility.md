# Reproduce the final analysis offline

The final JobBench Easy dataset is keyed by task and condition. Historical Main cases with the same task ID are distinct. Check the final 60-trial table against the final criterion decisions and the archived scored controls. The unweighted score averages criteria. The weighted score averages criterion decisions within each item before applying item weights.

Run from the project root. Use the [final results directory](./) as the input path and choose a new output directory. Offline reproduction requires the corresponding repository checkout, the analysis code, and the three baseline CSVs under [research/results/](../). Use the [verified evidence commit fda0ad3](https://github.com/Break-Through-Tech/Anote-1C-building-high-quality-datasets-and-evaluation-frameworks-for-ai-coding-assistants/commit/fda0ad37ab35bdaabae41b404efb969b4ad2e820) as the evidence reference. Subsequent documentation and handoff corrections clarify the methods and improve navigation. They preserve the evidence, analysis implementation, scores, and statistical outputs. The command does not contact a model provider.

```powershell
$handoff = 'research/results/final'
python -m tools.analyze_jobbench_terminal_results --terminal-patterns "$handoff/results/terminal-analysis-input.csv" --additional-trials "$handoff/results/final-control-trials.csv" --additional-decisions "$handoff/results/final-control-decisions.csv" --output ".experiment-runs/statistics-reproduced"
```

Use the task as the statistical unit. The script uses 10,000 fixed-seed task resamples for percentile intervals, a two-sided exact sign test excluding ties, and Holm adjustment within each analyzed cohort. Efficiency contrasts are descriptive. The main easy and Sol benchmark comparisons remain separate. Five-task exploratory cohorts remain descriptive.

For independent audit in an authorized workspace, verify original artifact and rubric hashes against the local run records. Exact verdicts and original evidence remain available there. Native validation checks file integrity, while content review scores the frozen rubric. The evaluator recovery uses saved outputs only. The blinded human packets and analysis script are preserved separately and independent grading remains future work. Do not share private reviewer keys, full benchmark sources, stored provider payloads, or private traces.

[Evaluation framework](methodology.md) · [Grading validity](limitations.md)

## Runtime and token efficiency

Later requests consumed about 99% of input in Easy raw/structured and 98% in the Sol core. They include repeated fixed instructions as well as evolving workspace state and tool feedback. First-input overhead is observable, but later total minus the first input cannot isolate history tokens. Reasoning is included in output and is never counted twice. Gemini records normalize separately observed thinking to zero here, which is not evidence of absent internal reasoning. Provider attempts without responses have no token usage.

For Easy, raw used fewer input tokens and requests than all other conditions in aggregate, with the highest observed completion and mean weighted score. Structured used 238,263 more input tokens than raw. About 84% of that gap came from the EPA task. In the full staged control wave, structured used 259,149 fewer input tokens than persona and 21,183 fewer than length-matched. These are measured same-roster totals. Earlier five-task control efficiency figures describe a different subset.

In Sol, persona used 236,276 input tokens and $0.680032 across ten tasks versus generic structured's 311,331 and $0.878450, with two more official successes. Enhanced used $0.409421 in its five-task wave versus $0.320644 for fresh generic, with identical binary outcomes. Do not extrapolate the savings to other tasks or models.

Sol core successful and unsuccessful trials used median 7 versus 24 actions, 11,376 versus 52,794 input tokens, and $0.036674 versus $0.146829. Length and task difficulty are associated. The within-task contrasts show that failed chess and G-code used more total input but less per turn, and passing COBOL used more total input at the same action count. Easy control runs with native completion used a median of 11 actions, compared with 40 for failures. Four of five incomplete Easy controls ended at the action limit. The fifth is the recovered EPA persona submission on its final action, with an invalid PDF. The earlier incomplete BRFSS persona remains in the data.

[Resource trials](results/resource-trials.csv); [Paired quality and efficiency](results/paired-resource-tradeoffs.csv); [Within-task outcomes](results/resource-within-task-outcomes.csv); [Execution patterns](results/execution-patterns.csv)

## Recovery and budget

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

# Reproduce the final analysis offline

The final JobBench Easy dataset is keyed by task and condition. Historical Main cases with the same task ID are distinct. Check the final 60-trial table against the final criterion decisions and the archived scored controls. The unweighted score averages criteria. The weighted score averages criterion decisions within each item before applying item weights.

Run from the project root. Set the package path to the extracted folder and choose a new output directory. This uses existing repository code and the committed or local baseline CSVs that the script reads. It does not use a provider.

```powershell
$handoff = '.experiment-runs/shareable/anote-1c-final-2026-12-01'
python -m tools.analyze_jobbench_terminal_results --terminal-patterns "$handoff/results/terminal-analysis-input.csv" --additional-trials "$handoff/results/final-control-trials.csv" --additional-decisions "$handoff/results/final-control-decisions.csv" --output "$handoff/statistics-reproduced"
```

Use the task as the statistical unit. The script uses 10,000 fixed-seed task resamples for percentile intervals, a two-sided exact sign test excluding ties, and Holm adjustment within each analyzed cohort. Efficiency contrasts are descriptive. The main easy and Sol benchmark comparisons remain separate. Five-task exploratory cohorts remain descriptive.

For independent audit in an authorized workspace, verify original artifact and rubric hashes against the local run records. Exact verdicts and original evidence remain available there. Native validation checks file integrity, while content review scores the frozen rubric. The evaluator recovery uses saved outputs only. The blinded human packets and analysis script are preserved separately and independent grading remains future work. Do not share private reviewer keys, full benchmark sources, stored provider payloads, or private traces.

[Evaluation framework](06_Evaluation_Framework.md) · [Grading validity](05_Grading_and_Limitations.md)

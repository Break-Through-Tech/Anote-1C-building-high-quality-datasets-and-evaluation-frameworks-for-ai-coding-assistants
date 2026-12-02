# Final research results

The Anote 1C study asks whether structured prompting improves completion and rubric adherence on realistic professional tasks. The final study contains **60 JobBench Easy trials**, **40 core TerminalBench trials**, and **15 enhanced exploratory TerminalBench trials**. JobBench Main, AA-Briefcase-Lite, and the pilot and feasibility runs remain separate.

- [Curated benchmark input inventory](../../../data/README.md) lists the selected tasks, source pins, and input checksums.
- [Final findings](findings.md) summarize completion, rubric adherence, and paired comparisons.
- [Methodology and evaluation framework](methodology.md) explains task selection, experimental conditions, rubrics, and verifier isolation.
- [Failure analysis and limitations](limitations.md) distinguishes invalid artifacts, scoring limits, and outstanding independent human validation.
- [Recommendations for Anote](recommendations.md) separates observed findings from proposed workflow changes.
- [Reproducibility, resources, and budget](reproducibility.md) gives the offline command, token and runtime analysis, and ledger reconciliation.
- [Experiment history](experiment-history.md) and the [figure index](figures/README.md) give the chronology and presentation visuals.

## Results and statistical tables

Browse the [results CSVs](results/) and [statistical tables](statistics/), or open the indexed files below.

| Evidence | File |
| --- | --- |
| JobBench Easy, 60 trials and 2,388 criteria | [Trial records](results/final-easy-60-trials.csv), [criterion decisions](results/final-easy-criteria.csv) |
| TerminalBench, 40 core and 15 exploratory trials | [Trial records and verifier outcomes](results/final-sol-55-trials.csv) |
| Cohort means, paired effects, and task-level contrasts | [Condition means](statistics/condition-means.csv), [paired statistics](statistics/paired-statistics.csv), [task differences](statistics/task-differences.csv) |
| Token use, runtime, calls, and efficiency | [Trial resources](results/resource-trials.csv), [condition totals](results/resource-condition-totals.csv), [paired trade-offs](results/paired-resource-tradeoffs.csv) |
| Paid budget | [Ledger amounts by run](results/current-paid-ledger.csv), [budget reconciliation](reproducibility.md#recovery-and-budget) |

Native artifact completion, rubric adherence, submission status, and official verifier success are separate measures. The restricted originals, hidden evaluation inputs, reviewer packets, and credentials remain local.

[Project README](../../../README.md) · [Delivery and public-release requirements](../../final-delivery.md) · [Historical archive](../../archive/README.md)

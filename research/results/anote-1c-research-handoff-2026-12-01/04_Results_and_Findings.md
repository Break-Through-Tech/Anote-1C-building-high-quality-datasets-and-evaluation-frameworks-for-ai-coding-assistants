# Verified results and findings

| Cohort | Condition | Passes / trials | Weighted | Unweighted | Requests | Input / Output tokens | Active min. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Workplace feasibility | raw | 1/1 | 75.00% | 72.50% | 12 | 52,209 / 6,042 | 0.86 |
| Workplace feasibility | structured | 1/1 | 82.58% | 80.00% | 14 | 55,051 / 6,212 | 1.03 |
| Main | raw | 2/3 | 0.00% | 0.00% | 98 | 840,476 / 40,218 | 16.27 |
| Main | structured | 2/3 | 0.00% | 0.00% | 98 | 815,569 / 32,770 | 15.48 |
| Easy | raw | 15/15 | 60.76% | 60.56% | 228 | 1,111,802 / 81,525 | 24.05 |
| Easy | structured | 14/15 | 59.48% | 59.42% | 231 | 1,350,065 / 79,279 | 28.02 |
| Sol primary | raw | 6/10 | — | — | 154 | 324,934 / 14,714 | 7.42 |
| Sol primary | structured | 6/10 | — | — | 146 | 311,331 / 11,488 | 6.18 |
| Easy matched controls | raw | 5/5 | 77.52% | 75.60% | 84 | 527,356 / 30,416 | 10.30 |
| Easy matched controls | persona | 4/5 | 76.95% | 75.17% | 76 | 442,828 / 22,091 | 8.30 |
| Easy matched controls | length_matched | 5/5 | 78.46% | 78.08% | 68 | 330,008 / 22,521 | 6.52 |
| Easy matched controls | structured | 5/5 | 78.43% | 77.23% | 73 | 499,613 / 24,989 | 10.42 |
| Sol matched controls | raw | 4/6 | — | — | 89 | 190,307 / 8,748 | 4.61 |
| Sol matched controls | persona | 4/6 | — | — | 82 | 166,242 / 6,053 | 3.94 |
| Sol matched controls | length_matched | 3/6 | — | — | 93 | 192,553 / 9,201 | 5.48 |
| Sol matched controls | structured | 3/6 | — | — | 85 | 173,685 / 6,013 | 3.72 |

## Paired contrasts

Differences are structured minus comparator. Tasks are the unit of analysis. Missing infrastructure outcomes do not enter paired differences. Zero rubric scores adjudicated for absent or invalid artifacts stay in the end-to-end figures.

| Cohort | Metric | Comparator | Tasks | Mean pp | Median pp | Wins / ties / losses |
| --- | --- | --- | --- | --- | --- | --- |
| Workplace feasibility | completion | raw | 1 | +0.00 | +0.00 | 0 / 1 / 0 |
| Workplace feasibility | score_weighted | raw | 1 | +7.58 | +7.58 | 1 / 0 / 0 |
| Workplace feasibility | score_unweighted | raw | 1 | +7.50 | +7.50 | 1 / 0 / 0 |
| Main | completion | raw | 3 | +0.00 | +0.00 | 0 / 3 / 0 |
| Main | score_weighted | raw | 3 | +0.00 | +0.00 | 0 / 3 / 0 |
| Main | score_unweighted | raw | 3 | +0.00 | +0.00 | 0 / 3 / 0 |
| Easy | completion | raw | 15 | -6.67 | +0.00 | 0 / 14 / 1 |
| Easy | score_weighted | raw | 15 | -1.28 | +0.80 | 8 / 1 / 6 |
| Easy | score_unweighted | raw | 15 | -1.15 | +0.00 | 7 / 2 / 6 |
| Sol primary | completion | raw | 10 | +0.00 | +0.00 | 2 / 6 / 2 |
| Easy matched controls | completion | raw | 5 | +0.00 | +0.00 | 0 / 5 / 0 |
| Easy matched controls | score_weighted | raw | 5 | +0.91 | +0.00 | 2 / 1 / 2 |
| Easy matched controls | score_unweighted | raw | 5 | +1.63 | +0.00 | 2 / 1 / 2 |
| Easy matched controls | completion | persona | 5 | +20.00 | +0.00 | 1 / 4 / 0 |
| Easy matched controls | score_weighted | persona | 5 | +1.47 | -3.12 | 2 / 0 / 3 |
| Easy matched controls | score_unweighted | persona | 5 | +2.06 | -3.70 | 2 / 0 / 3 |
| Easy matched controls | completion | length_matched | 5 | +0.00 | +0.00 | 0 / 5 / 0 |
| Easy matched controls | score_weighted | length_matched | 5 | -0.04 | -8.10 | 2 / 0 / 3 |
| Easy matched controls | score_unweighted | length_matched | 5 | -0.85 | -7.50 | 2 / 0 / 3 |
| Sol matched controls | completion | raw | 6 | -16.67 | +0.00 | 0 / 5 / 1 |
| Sol matched controls | completion | persona | 6 | -16.67 | +0.00 | 0 / 5 / 1 |
| Sol matched controls | completion | length_matched | 6 | +0.00 | +0.00 | 0 / 6 / 0 |

- **Easy workplace.** Structured improved BRFSS exhibits, including omitted or weak chart elements, but the structured EPA trial exhausted its actions and never produced the memo. Its remaining valid output received partial rubric credit. Several municipal submissions produced valid files with little credit because they missed pricing and reconciliation checks. Read [criterion decisions](results/jobbench-criterion-decisions.csv) alongside [trial metrics](results/gemini-jobbench-trials.csv).
- **Controls.** The Easy mean structured–length contrast was −0.04 points and the median −8.10. Three of five tasks favored length. The six Sol blocks show identical binary outcomes for structured and length and a single discordant loss for structured against both raw and persona. Neither pattern demonstrates an overall benefit beyond role or length. There is no repeat-based estimate of stochastic variation.
- **Sol.** Primary submissions were 8/10 raw and 7/10 structured. Supplemental pooled checks were 30/33 and 28/30 across different evaluated task sets. Scheduling contributes inferred 3/3 each. Compare matched evaluated tasks separately, yielding 27/30 and 28/30. The ten-task official binary paired test yields exact McNemar p=1.00. Evaluation-level checks within a task are dependent.
- **Costs and efficiency.** Raw and structured Sol primary used 154 and 146 requests and cost $0.944618 and $0.878450. In Easy, structured used slightly more requests and roughly 21% more input tokens and 16% more active runtime in total. Differences reflect work, failure modes and action histories jointly.

See the [figures index](figures/README.md), [per-task contrasts](results/per-task-contrasts.csv), [historical paid trials](results/historical-paid-trials.csv), and [all Sol trials](results/sol-terminal-trials.csv). Counts and denominators are cohort-specific.

## Cohort coverage outside the paired comparisons

Historical paid trials are grouped by experimental stage in the history document. The separate trial and usage CSVs retain benchmark, task, condition, effort and available scores. The Gemini historic probe export contains eight rows: one completion, two failures and five infrastructure interruptions. The Gemini terminal pilot saw 13 requests and 11 returned responses across two conditions, with no evaluated submission. The Sol follow-on contains 12 finished control trials and one interrupted attempt.

# Resources, failure patterns and recommendations

Later requests consumed about 99% of input in Easy raw/structured and 98% in the Sol core. They include repeated fixed instructions as well as evolving workspace state and tool feedback. First-input overhead is observable, but later total minus the first input cannot isolate history tokens. Reasoning is included in output and is never counted twice. Gemini records normalize separately observed thinking to zero here, which is not evidence of absent internal reasoning. Provider attempts without responses have no token usage.

For Easy, raw used fewer input tokens and requests than all other conditions in aggregate, with the highest observed completion and mean weighted score. Structured used 238,263 more input tokens than raw. About 84% of that gap came from the EPA task. In the full staged control wave, structured used 259,149 fewer input tokens than persona and 21,183 fewer than length-matched. These are measured same-roster totals. Earlier five-task control efficiency figures describe a different subset.

In Sol, persona used 236,276 input tokens and $0.680032 across ten tasks versus generic structured's 311,331 and $0.878450, with two more official successes. Enhanced used $0.409421 in its five-task wave versus $0.320644 for fresh generic, with identical binary outcomes. Do not extrapolate the savings to other tasks or models.

Sol core successful and unsuccessful trials used median 7 versus 24 actions, 11,376 versus 52,794 input tokens, and $0.036674 versus $0.146829. Length and task difficulty are associated. The within-task contrasts show that failed chess and G-code used more total input but less per turn, and passing COBOL used more total input at the same action count. Easy control runs with native completion used a median of 11 actions, compared with 40 for failures. Four of five incomplete Easy controls ended at the action limit. The fifth is the recovered EPA persona submission on its final action, with an invalid PDF. The earlier incomplete BRFSS persona remains in the data.

Both original Scheme trials spent 32 actions on inspection without an evaluable artifact. The Sol runner bounded history, so earlier actions could be omitted. Trimming is observed and longer trials had more opportunities to encounter it. The data do not establish that it caused failure. Raman's local JSON parse passed while the official 2D fit check failed. A parse or compile is evidence about format or syntax. Substantive checks must cover the task requirement.

## Recommendations for Anote

1. Test concise defaults against task-adaptive checks. Ask for independent totals, source reconciliation, or boundary behavior as appropriate. Keep the same task and execution settings across comparisons.
2. Test compact verified state and an index of inspected source spans. Detect repeated reads with no change in workspace state and reserve opportunities for a viable candidate and final verification.
3. Separate file validation from rubric adherence and record evidence for each substantive assertion. Include invalid and partial submissions in end-to-end monitoring.
4. Benchmark changes with repeated, paired runs on a frozen task set, including difficult tasks. Report correctness, reuse of source findings, calls, tokens, latency and cost. The proposed workflow remains unvalidated.

[Resource trials](results/resource-trials.csv) · [Paired quality-efficiency data](results/paired-resource-tradeoffs.csv) · [Within-task outcomes](results/resource-within-task-outcomes.csv) · [Execution patterns](results/execution-patterns.csv) · [Proposed future workflow](figures/proposed-anote-workflow.png)

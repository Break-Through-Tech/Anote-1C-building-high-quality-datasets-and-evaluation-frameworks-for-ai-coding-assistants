# Experiment history

| Stage | Trials | Pass / fail / missing |
| --- | --- | --- |
| pilot | 12 | 3 / 9 / 0 |
| calibration | 12 | 8 / 4 / 0 |
| reasoning-diagnostic | 6 | 2 / 3 / 1 |
| main-sequential | 12 | 5 / 6 / 1 |
| amended-validation | 4 | 0 / 4 / 0 |

1. **Pilot and calibration.** GPT-5.4 mini ran across all three benchmarks. Calibration introduced correction and improved native completion. Official Terminal-Bench results remained poor. These runs established feasibility and cost information separately from the main experiment.
2. **Reasoning diagnostic.** GPT-5.4 mini none and medium, raw only. Medium completed the terminal case and none completed the AA case. One workplace outcome was missing after a transport failure. Reasoning sometimes consumed the available output budget.
3. **Original paid benchmark.** Frozen GPT-5.2-2025-12-11 at none and GPT-5.4-2026-03-05 blinded grader. Three four-condition blocks. Terminal passed under length-matched and structured. JobBench produced no valid outputs despite 103,334 output tokens. AA had three mechanical completions and one missing structured condition after a connection reset. Several rubric criteria remained unscored.
4. **Amended paid validation.** Three-action workplace loop, four conditions, same frozen generator and grader. Relative source path and action-limit problems prevented usable artifacts. Ten-action correction was prepared and tested with fixtures. No associated paid run ledger exists in this snapshot.
5. **Gemini probes and interface diagnostics.** Historic probe and follow-up saved 8 rows. The subsequent direct Flash workplace attempts met 503 interruptions. Flash Lite initially produced action responses the parser could not execute. Parser and command feedback fixes exposed remaining file-write, response accounting, and stdout limits. These diagnostic attempts are separate from the successful technical-writing pair.
6. **Gemini workplace cohorts.** Flash Lite minimal. Technical writing succeeded under incremental-files-v2 at 16 actions and 6,000 output tokens. The structured run continued after 503. Main and Easy used 40 actions and 8,000 output tokens. The civil structured and statistics raw Main runs continued from saved state. Main and Easy used official task-specific rubrics and are separate cohorts. Five Easy control blocks exist across two original and three supplementary tasks.
7. **Gemini TerminalBench feasibility.** Flash Lite pilot with six actions. Both conditions stopped without official submission or verifier evaluation. Preserve the initial interruptions and saved segments.
8. **Sol TerminalBench.** GPT-6.2 Sol low, ten frozen raw/structured pairs, 24 or 32 actions, and official task timeout capped at 20 minutes. The local runner trims older tool history until the serialized UTF-8 request plus 512 bytes of headroom fits within 12,000 bytes. After generation, it checks provider-reported usage against ceilings of 12,000 input tokens and 3,000 output tokens. Follow-on persona and exact length controls reused the same limits. Six blocks finished and chess persona timed out during its fourth request.

Methods changed to investigate observed interface, environment, grading and budget problems. Cross-protocol outcome changes cannot isolate model capability or prompting.

## Final update

The remaining ten Easy control blocks are resolved and graded. TerminalBench core and exploratory trials are complete. Where earlier documentation refers to pending work or smaller subsets, it reflects the historical stage. Use the [final findings](findings.md) for current counts.

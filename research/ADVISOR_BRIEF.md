# December 1 advisor briefing

**Research question**  
Does structured prompt engineering improve the completion accuracy and rubric adherence of an LLM on real-world professional tasks across diverse occupations?

**What we verified**  
The pinned datasets contain 158 distinct tasks. The earlier count of 217 includes 63 AA checks spanning four tasks. In the paid pilot, all 12 trials ran and 25 requests settled at $0.388176. Terminal-Bench passed in zero conditions. JobBench completed only under raw and passed 3/31 criteria. AA completed under persona and structured, each passing 1/12 binary checks. In direct AA comparisons, structured won analytical quality and persona won presentation. Four other pairwise wins reflected missing workbooks. [Paid pilot results](PILOT_RESULTS.md)

**How scoring works**  
Completion uses the upstream Terminal-Bench tests or independent deliverable checks. JobBench content quality uses a blinded criterion judge. AA binary rubric adherence uses 55 checks across four tasks. The eight AQ and presentation checks produce separate wins, losses and ties for structured prompting against each control. A/B positions are reproducibly randomized and counterbalanced. This study uses one pinned judge, textual workbook evidence and raw preference counts. The full AA leaderboard uses judge panels and Elo aggregation. [Official AA methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking#aa-briefcase-v1-1)

**Decision for the meeting**  
The pilot established that the paid workflow runs and exposed floor effects, output-limit failures and low rubric adherence among completed files. Before scaling, review the blinded full workbooks, agree on a common allowance for complex file tasks and calibrate the main-study limits in a separately authorized block. Keep three trials per condition where feasible. If the full $20 was available, about $19.61 remains before other team charges, supporting a planning range of 156 to 240 main runs at $0.12 to $0.08 per run before calibration or reserve. [Paid pilot results](PILOT_RESULTS.md)

## Paper revision draft

We designed a paired study across Terminal-Bench 2.0, JobBench and AA-Briefcase-Lite. After offline validation, we ran a paid 12-trial pilot with one task per benchmark and one trial per condition. Three trials met the benchmark-specific completion criteria. The pilot exposed output truncation, generated-code errors, verifier failures and a distinction between file completion and rubric quality. The results describe feasibility under the frozen pilot configuration. Historical preprocessing and traditional classifiers characterize the datasets.

We will report completion and rubric adherence separately for each benchmark. Terminal-Bench uses task-provided tests. JobBench and AA use independent checks of the requested deliverables. JobBench uses a blinded criterion judge. AA uses its 55 binary checks for rubric adherence and reports eight head-to-head checks separately as blinded, counterbalanced preferences by control. The four AA tasks will be treated as case studies. The pilot will inform feasibility and costs. The main study will retain three trials per condition where feasible.

## Presentation outline

1. Research question and the four prompt conditions.
2. Benchmark units, pinned revisions and the 158-task scope.
3. Actual deliverables, independent completion checks and blinded grading.
4. Paid pilot findings, failure modes and actual cost.
5. Main-study design and limitations.

## Follow-up calibration

The separate calibration completed 12 trials at $0.607713. File completion improved from 3/8 workplace trials in the pilot to 8/8 after calibration, with two recoveries after execution feedback. Terminal-Bench remained 0/4 and workplace rubric adherence remained low. All six calibrated AA pairwise judgments used valid workbooks. The structured workbook lost all six excerpt-based comparisons. The team should finish blinded full-artifact review, retain the same generator, and prioritize independent task coverage over uniform third repeats. [Calibration results](CALIBRATION_RESULTS.md)

The reasoning diagnostic finished with five usable outcomes. Medium reasoning passed the official regex verifier. None reasoning delivered the AA workbook but passed 0/12 binary checks. Medium produced neither workplace deliverable, and the JobBench none response was interrupted. Propose GPT-5.4 mini at none for the qualified 48-run main roster with an $18.28 combined cap, pending approval. [Verified findings](VERIFIED_FINDINGS.md)

The budget reassessment proposes a 24-to-28-run sequential main study on six or seven independent tasks. The HR occupation passed offline qualification. A shared $18.39 cap covers generation, grading and contingency. The project has made no additional paid calls for this revision.

A separate free-tier Gemini probe passed offline transport and sandbox checks. Live Hydrogen, Flash-Lite and Decision 1 results remain pending the unbilled project credential. The GPT-5.2 sequential fallback remains available. [Gemini suitability probe](GEMINI_PROBE.md).

Live Gemini results favor retaining the prepared GPT-5.2 sequential study on deadline and evidence quality grounds. Hydrogen returned two HTTP 503s, Flash-Lite completed only the AA workbook and its formula audit found material defects, and Decision 1 matched four mechanical controls. The bounded free-tier follow-up is ready for the existing masked launcher. [Gemini suitability probe](GEMINI_PROBE.md).

The Gemini follow-up closed model selection. The main study will use GPT-5.2 for generation and GPT-5.4 for blinded workplace evaluation. The first six tasks are a core tranche and the pre-outcome expansion queue prioritizes independent task coverage. The paid launch remains pending approval. [Main-study expansion](MAIN_EXPANSION.md).

The offline qualification pass verified 11 tasks and identified a path to 15 with the existing harness once task-specific registration and the pinned JobBench search workflow pass a mock extension. Only seven tasks are registered in the initial launcher. No paid calls were made. [Qualification evidence and cost projections](TASK_QUALIFICATION.md).

The expansion runner has 17 offline-qualified tasks available under the proposed $18.39 sequential cap. Every admitted task receives all four conditions. Only measured spending and pending reservations can determine how many expansion blocks fit. [Expansion readiness](MAIN_EXPANSION.md).

# Pilot diagnostics and calibration proposal

The original 12 trials, manifest, artifacts, and ledger are frozen. New work is offline and lives under `.experiment-runs/pilot-diagnostics/`. No additional paid calls were made.

This document records the offline diagnostic and original proposal. The subsequently authorized run is documented in [paid calibration results](calibration-results.md).

## Terminal-Bench root causes

The pinned `regex-log` task asks for the last valid YYYY-MM-DD date on a line containing a valid IPv4 address. It requires `/app/regex.txt` and evaluates against the upstream Python test. The task has no starter files. The published environment has an Ubuntu base and a 900-second agent and verifier budget. Our offline adapter uses the original test module with a 35-second verifier budget. In the pilot every verifier reached a substantive assertion. A local positive-control fixture passed this same adapter in the workflow test. The logs show no missing dependency, permission problem, timeout, or output-cap hit for this task. [Terminal-Bench 2.0](https://hub.harborframework.com/datasets/terminal-bench/terminal-bench-2/latest) | [Pinned task](https://github.com/harbor-framework/terminal-bench-2/tree/69671fbaac6d67a7ef0dfec016cc38a64ef7a77c/regex-log)

| Condition | Output tokens | Evidence and diagnosis |
| --- | ---: | --- |
| Raw | 252 | The script wrote a regex, but the date pattern was day-month-year and required the IPv4 address after the date. The test returned zero of nine expected matches. |
| Persona | 341 | The script wrote a regex that starts with the IPv4 address and captures a following date without enforcing the last valid date. The test returned six matches, beginning with a date that should not have been returned. |
| Length-matched | 445 | The response was the literal regex, which failed the Python-only interface before creating a file. A no-API replay using the reply directly as the artifact still failed the official test with five extra matches. The wrapper was one contributor and the task logic independently failed. |
| Structured | 473 | The script wrote a regex requiring a date before and after an IPv4 address, with no reliable last-date selection. It returned one of the nine expected dates. |

All four responses ended normally, well below 5,500 tokens. These runs show difficulties translating edge cases into a correct regex and, in one case, conforming to the output interface. They do not establish the model's capability with a chance to execute and revise its own public checks.

## Workplace generation and runtime failures

| Trial | What failed | What the offline diagnostic establishes |
| --- | --- | --- |
| JobBench structured | Stopped at 5,500 output tokens. Python could not parse the unfinished dictionary. | The continuation was absent from the response. Completion with a larger allowance remains unknown. |
| JobBench persona | Stopped at 5,500 tokens inside a string literal. | Same output ceiling, with no complete executable script. |
| AA length-matched | Stopped at 5,500 tokens inside a string literal. | Same output ceiling, with no complete executable script. |
| JobBench length-matched | Finished at 5,400 tokens, then raised `NameError` for `np` at line 195. | Adding only the missing NumPy import to a copy let it produce all three files, which passed integrity checks. The diagnostic files were never rubric-graded. |
| AA raw | Finished at 4,670 tokens, then used an unbound column-letter variable inside an f-string at line 248. | Fixing the first expression exposed another use of the same undefined name. Replacing both remaining references with the already imported column-letter helper let a second diagnostic copy produce an openable workbook. The workbook was never rubric-graded. |

The original frozen trial scores remain unchanged. These successful local replays show that the current environment can produce the file formats and that a bounded feedback turn could address some source-code defects. They do not show that the generation model would repair those defects or that the files satisfy the rubric.

## Environment adequacy

- **Terminal-Bench.** Harbor normally gives an agent an interactive terminal within the task environment. The pilot has a one-shot Python writer and a separate test runner. The dependencies were adequate here. The model had no opportunity to run a visible test or see execution feedback. The gap is iteration and the output interface rather than installed tools for this task. [Harbor Terminal-Bench 2.0](https://hub.harborframework.com/datasets/terminal-bench/terminal-bench-2/latest)
- **JobBench.** The pilot gives code read-only access to starter inputs, then passes inspection stdout through a bounded excerpt to a fresh generation pass. This selected task has no separate search bundle. Many upstream tasks do expect agents to discover external materials. An offline runner should qualify tasks with available permitted inputs or provide identical approved search access before including search-dependent tasks. Preserve actual file submission checks and separate criterion grading. [JobBench dataset](https://huggingface.co/datasets/JobBench/job-bench) | [Official evaluation runner](https://github.com/Job-Bench/job-bench-eval)
- **AA-Briefcase-Lite.** The published environment provides a richer offline document stack, image viewing, iterative code execution, up to 500 turns, and explicit submission. The pilot offers one inspection pass and one Python generation pass with no visual verification or revision. This is a study-specific harness. The workbook task can execute here, while slide, PDF/TeX, and video tasks need format-specific readiness checks before inclusion. [AA-Briefcase-Lite dataset card](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite)

## Blinded review and pairwise accounting

The reviewer-only packet `.experiment-runs/pilot-diagnostics/blinded-review/` contains all three valid original submissions under neutral IDs, three full criterion forms totaling 55 verdict slots, and two AA pairwise review forms. Share only this directory with reviewers. The separate private key maps IDs to conditions and judge verdicts. It is outside the packet. Record PASS, FAIL, or UNVERIFIABLE with cell, formula, or paragraph evidence. Open a copy, recalculate without external connections when available, and check actual presentation. Lock the human decisions before joining to judge results. If possible, use two independent reviewers and adjudicate disagreements before comparing. No independent human judgments have yet been collected.

Targeted full-artifact checks corroborate the malformed structured AA control formula, both AA workbooks' lack of explicit USD presentation and named Calthorpe citation, and absence of spreadsheet formula cells in the JobBench raw submission. Persona's complete workbook did contain a generic demand-elasticity row. That detail alone cannot satisfy the named RetailIQ and substitution check. This is evidence that excerpts may omit relevant partial features, rather than a demonstrated label reversal. Report agreement by judged criterion, false negatives associated with clipped evidence, and the number unverifiable. Do not treat these targeted checks as a complete human validation.

AA pairwise accounting has two groups. The two valid-versus-valid judgments compare structured and persona, with structured winning analytical quality and persona winning presentation. Four structured wins against raw and length-matched arose solely from missing control workbooks. Report those separately as completion defaults. No ties were observed. No repair artifact was included in those comparisons.

## Proposed calibration for approval

Run one fresh trial per condition on each of the same three tasks, for 12 calibration trials. Reuse the pinned GPT-5.4 mini generator and GPT-5.4 judge, unchanged condition templates, temperature, top-p, and data. Use a separate run directory and ledger. There is no model switch. This tests whether a common execution policy gives the existing model a fair opportunity. It does not isolate the causal contribution of every harness change.

- Allow **8,000 output tokens per production call**, versus 5,500 in the pilot. Keep the existing 1,800-token inspection limit wherever starter inputs exist. Make one additional corrective call available under the same policy to every condition. Trigger only on output truncation, parse or runtime failure, missing required files, or a failed public-format check. Use bounded diagnostic feedback and, where it fits, the prior script. Never return official test cases, hidden criteria, or judge outcomes as feedback.
- Keep execution offline in fresh Docker containers. Allow 45 seconds for inspection and 90 seconds for each production attempt. Keep the 35-second isolated verifier. No paid transport retries. Mark unresolved transport charges and stop as before. On the regex task, allow a single literal regex as a file submission under the same rule for every condition. Offer a public compile check before submission. For file tasks, give the model only script status, sanitized traceback and missing output names. Record first-pass and final completion, triggering failure, cap hits, and repair outcome separately.
- Reuse the existing sandbox, request ledger, graders and artifact checks. Validate the narrow adapter and cap with offline fixtures before any paid launch. Pin a new calibration configuration, keep the original pilot code and evidence recoverable, and avoid extensive agent redesign.

| Cost item | Upper bound |
| --- | ---: |
| Pilot first-attempt envelope including all grading | $2.5638 |
| 2,500 additional production tokens x 12 at $4.50/M | $0.1350 |
| Up to 12 corrective calls, each reserving 60,000 input and 8,000 output tokens | $0.9720 |
| Global uncertainty reserve | $0.2500 |
| Total design bound | **$3.9208** |

Request **$3.93**. Local tool fees are $0. A planning range of **$0.55 to $1.25** assumes roughly four to eight corrective calls and more grading than in the pilot. It is not an observed cost. Estimated serial runtime is about 10–20 minutes at pilot-like speeds, with longer possible when repairs or timeouts occur. The requested amount is for this block only. Additional paid execution requires approval. [Generator pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini) | [Judge pricing](https://developers.openai.com/api/docs/models/gpt-5.4)

## Main-study analysis and deadline

Freeze the main design after calibration and blinded review. Retain all three benchmarks and four prompts. Register original-prompt length, source file count, requested output count and formats, and existing difficulty tags before selecting tasks. Use these factors for balanced selection and exploratory complexity analysis. Keep pilot and calibration observations out of confirmatory estimates.

Report results by benchmark. Report completion for every eligible trial, rubric adherence with missing defaults, and conditional quality on valid artifacts with its denominator. Tabulate criterion IDs and failure modes, including recurring failures across repeats. Report first-to-final correction success, cost, output tokens, and runtime jointly with completion. Use cost per verified success with a zero-success flag, and keep pairwise artifact comparisons separate from completion defaults. Aggregate repeats within task and assess uncertainty across tasks, without counting rubric criteria or repetitions as independent tasks. Small AA coverage remains descriptive.

If the full initial $20 was available, reserving $3.93 after the pilot leaves **$15.68** before other team charges. At a planning rate of $0.10–$0.14 per main run, that supports **108–156 runs** in nine to 13 complete task blocks. Start with a nine-task target of four Terminal-Bench, four JobBench and one AA task, with four prompts and three trials per task. Add blocks only when eligibility and measured costs permit. Prioritize independent task coverage within each block and keep AA descriptive. Use a new AA task only after its output format and rubric evidence pass readiness checks. If no new AA format is ready by the cutoff, report existing AA only as a separate exploratory case study and disclose the reduced confirmatory scope.

Target December 1–2 for blinded review, a paid calibration decision and offline fixture checks. Freeze the task cohort, budget and scoring rules before main execution on December 3–6. Reserve December 7 for verification and reporting before the December 8 deadline. Recommend a model change only if the existing model still shows widespread substantive failures after a fair execution budget, or if calibration demonstrates a floor that prevents meaningful comparisons. A changed model would require a separately scoped, balanced design.

For the same approximate workload, two repeats on 13 independent tasks require 104 runs, compared with 108 for three repeats on nine tasks. The broader option is preferable if ready tasks span distinct occupations and both repeats can be completed in every condition. Make the first two repeats the primary paired analysis, average within task, and use a third repeat only for prespecified reliability strata if budget remains. Three repeats on every task are preferable if calibration shows high within-task variability and there are too few eligible tasks to broaden the cohort. Set the policy before observing any main outcomes. With two repeats, task-level mean differences replace the original majority-vote completion test as the primary estimator.

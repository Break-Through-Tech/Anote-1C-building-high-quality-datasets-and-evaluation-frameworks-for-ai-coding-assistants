# Offline main-study qualification pass

This pass used the original asset audit, isolated generation workspace, output format checks, official Terminal verifiers and hash-checked AA OCR evidence. It did not launch any model or alter the frozen candidate order.

| Benchmark | Dataset tasks | Qualified offline | Attempted, blocked | Preliminary-use exclusion | No task-level attempt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Terminal-Bench 2.0 | 89 | 4 | 0 | 1 | 84 |
| JobBench | 65 | 6 | 8 | 1 | 50 |
| AA-Briefcase-Lite | 4 | 1 | 2 | 1 | 0 |
| Total | 158 | 11 | 10 | 3 | 134 |

All 158 passed the local asset inventory audit. Asset inventory checks do not count as runtime qualification. Qualification requires both a positive and empty-submission control in a reviewed local configuration. Eleven passed offline, including four that still need registration in an expansion runner. The current executable tranche remains six tasks plus conditional HR.

## Qualified tasks

- Terminal-Bench includes log-summary-date-ranges and three newly confirmed tasks. constraints-scheduling passed 3/3 with original calendars also staged in the verifier. raman-fitting passed 3/3 using the pinned derived image with the reference dependency versions preinstalled. cancel-async-tasks passed 6/6 with the official auxiliary test mounted in the evaluator only. Empty submissions failed each verifier. The standard single-output adapter failed these three exact cases before the task-specific setup was applied. Generator workspace tests passed non-root isolation, persistence, and absence of answer artifacts and hidden tests. The other 84 non-pilot tasks have no matching task image in local Docker and have not run.
- JobBench includes purchasing agents task 3, administrative assistants task 1, social science research assistants task 1, sociology teachers task 1, HR specialists task 1, and newly tested training and development specialists task 1. Training passed six input hashes, five output formats and an empty-submission rejection. The pinned template is labeled Training Attendance and contains Smartsheet attribution. The external original SKU was not independently matched byte for byte.
- AA includes w1_t3. The excluded preliminary tasks are regex-log, supply_chain_managers__task1 and w1_t2.

## Attempted tasks with open gates

| Task | Evidence and blocker |
| --- | --- |
| Management analysts task 1 | Public FRED CSV plus starter inputs and XLSX, CSV, DOCX controls passed when staged. The current production runner rejects all tasks with a separate search directory. |
| Licensing examiners task 1 | Both public CSVs and XLSX/PDF controls passed in the local staging test. The same production search gate applies. |
| Customer service task 1 | Both EIA workbooks and XLSX/DOCX/PDF controls passed in the local staging test. The same production search gate applies. |
| Reporters task 1 | CDC and EPA public assets and DOCX/XLSX/CSV controls passed in the local staging test. The same production search gate applies. |
| Online merchants task 1 | Search gate and conditional choice of PDF filename. The adapter currently expects a fixed deliverable list. |
| Bookkeeping task 2 | Search gate and no plain-text grading extractor for the required memo. |
| Technical writers task 1 | Search gate and no Markdown grading extractor for the required deliverables. |
| Data entry task 1 | Separate OCR sandbox produced text and recovered IDs for all ten forms. Authoritative field accuracy, frozen sidecar access in production, and exact output mapping remain unqualified. |
| AA w1_t1 | 154 permitted files including five OCR sidecars verified. The generation image lacks a TeX compiler and the grader has no TeX extractor. |
| AA w1_t4 | The same verified inputs are available. The generation image lacks a video toolchain, host completion lacks ffprobe, and the grader has no MP4/SRT evidence path. |

The 50 unattempted JobBench tasks all have separate search assets. That is a prerequisite for future qualification, not a failed task result. All three remaining Terminal candidates have reviewed offline fixes. The 84 other Terminal tasks require pinned images and individual verifier checks. AA has no unchecked cases. Additional AA tasks share the existing scenario and do not increase independent scenario coverage.

## Cost and coverage

All costs use one repetition and four conditions. Historical-usage estimates reprice observed calibration requests to GPT-5.2, scaled by benchmark and excluding contingency. Actual costs can differ due to task complexity, input lengths, corrections and grader evidence. Fully reserved bounds include a shared $0.25 contingency.

| Scope | Task mix (Terminal / Job / AA) | Historical-usage generation | Historical-usage grading | Generation bound | Grading bound | All-reserved total |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Registered tranche with HR | 1 / 5 / 1 | $2.54 | $0.96 | $16.632 | $4.452 | $21.334 |
| Offline-qualified expansion | 4 / 6 / 1 | $3.19 | $1.10 | $25.116 | $4.962 | $30.328 |
| Conditional 15-task roster | 4 / 10 / 1 | $4.84 | $1.66 | $34.860 | $7.002 | $42.112 |

The first six fit within the proposed $18.39 cap at their full bound. The seven-, eleven- and fifteen-task rows illustrate the cost of reserving every block upfront. The sequential policy only reserves enough capacity for the next complete four-condition block, retaining prior actual spend and unresolved reservations. No all-roster bound above $18.39 authorizes higher spending. Only seven tasks are registered today. Eleven have offline qualification evidence. Fifteen is a realistic upper target after registering the verified Terminal and training configurations and validating the production search path for the four shadow-qualified JobBench tasks. Twenty independent units is unsupported by this pass.

Before expansion, register task-specific Terminal configurations and training in the existing runner. Verify a deterministic allowlist for the JobBench public-search bundles and review the effect of staged search references on benchmark fidelity. Run a no-API sequential replay of the eligible expansion in frozen order using the same conditions and judge, preserving the core ledger and checkpoints. Require budget headroom before each block. Leave blocked AA cases out until the requisite generation and evidence controls pass.

Private local evidence is recorded in .experiment-runs/qualification-inventory.json and the qualification batch records in that directory. It contains no paid results from this pass.

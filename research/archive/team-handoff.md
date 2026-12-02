# Main-study evidence handoff

This handoff records launch readiness and points to the evidence used in the study. It contains no paid main-study findings yet.

## Confirmed configuration

GPT-5.2-2025-12-11 generates at reasoning effort none. GPT-5.4-2026-03-05 grades anonymized workplace artifacts. Terminal-Bench uses the official verifier in its evaluator sandbox. Each task has one raw, persona, length-matched and structured trial, with identical task inputs, tools and resource limits across conditions. Pilot, calibration and diagnostic tasks stay outside the primary analysis. The originally registered 17 tasks retain their order. Civil engineering, production management, mechanical engineering, COBOL modernization and technical sales follow as appended blocks.

The original 22 eligible tasks include six Terminal-Bench tasks, 15 distinct JobBench occupations and one AA case. See the appended qualification record below for the active roster. The next block is admitted only if its entire generation and evaluation bound fits after settled requests, uncertain holds, and the $0.25 contingency. The approved ceiling, if authorized, is $18.39, with no automatic paid retries. Cutting off at a budget boundary can change benchmark and occupation representation. Present realized coverage and report the original six-task core separately.

Search-dependent workplace tasks use hash-pinned public downloads. Their upstream benchmark normally expects live source discovery. Hidden search references, rubrics and tests are withheld from generation. The offline tests establish that required inputs and output formats can pass through the harness. Securities format controls passed, but dated source fit remains unverified. Tasks with unsupported evidence or unclear historical assets remain excluded.

## Preliminary evidence and corrections

The pilot and calibration are genuine paid feasibility results on the same three tasks. The mock continuation and synthetic qualification fixtures are engineering checks. Raw reasoning and Gemini probes are also preliminary. Do not combine these sources with primary results.

- [Pilot results](pilot-results.md) and [calibration results](calibration-results.md) report execution outcomes, criterion scores, and costs.
- [Verified preliminary findings](verified-findings.md) explains the reasoning diagnostic and the unresolved $0.062001 reservation.
- [Gemini probe and workbook correction](gemini-probe.md) records the independently recalculated intermediary links and the corrected three matches and one abstention.
- [Registered analysis](main-analysis-registration.md) defines the primary structured-versus-length and structured-versus-persona contrasts. Structured versus raw is secondary. One run per condition means main-study repeat consistency is unmeasured.

## Reproduction and post-run deliverables

After explicit spending approval and a successful Docker preflight, launch the first three frozen blocks from the repository root. Enter the project API key at the masked local prompt. The launcher clears the key from its process environment on exit when it supplied the key. Keep the key out of chat, files and command arguments.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1 -SequentialMain -FirstThreeBlocks
```

These are 12 primary-study trials across one Terminal-Bench, one AA and one JobBench block. Their combined conservative API bound is $9.30 before the shared $0.25 contingency. Review the ledger after block three. Use settled generation and grading charges by benchmark for the affordability projection. Deduct unresolved holds and the contingency from the cap before testing the full reservation for the next frozen task. Three blocks give one cost observation per benchmark, so report the projection as preliminary. Base continuation on cost and eligibility alone. These blocks remain in the primary analysis.

```powershell
python -m research.analysis.main_handoff .experiment-runs/main-sequential --cost-checkpoint
```

Resume from the same ledger after the cost review, under the approved cap. An unresolved or over-reservation charge requires reconciliation before resume. Freeze the qualified roster, public source manifest and code before the first paid block to preserve manifest continuity.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_pilot.ps1 -SequentialMain -ResumeMain
```

The active run writes .experiment-runs/main-sequential. The root contains the frozen manifest, ledger, scored records, AA pairwise comparison evidence and study summary. Each block contains original artifacts, public traces, local status, evidence and grader verdicts. Treat evaluator-only inputs as private.

### Infrastructure interruption recovery

The first AA structured production request ended in a connection reset before a response or usage was saved. Its $0.199121 hold stays in the ledger. The approved checkpoint resume records the trial as an infrastructure-related missing outcome and continues the remaining work in the first three blocks. Keep the inspection trace, the original request reservation and the missing-outcome record.

For any later recovery attempt, use the same eligibility rule across benchmarks and conditions. A trial qualifies for consideration if documented infrastructure failure prevented an observable outcome and there is no authenticated original response or completed artifact to recover. Select candidates in frozen task and condition execution order, independently of observed performance. Record provider reconciliation, if available, and the combined spend exposure before seeking explicit approval. Keep any approved replacement attempt separately linked to the original and retain its own charges and outcomes. Report the frozen original analysis with its missing outcomes and label any analysis that incorporates replacement outcomes as a sensitivity analysis.

After a paid run, build the evidence tables with:

```powershell
python -m research.analysis.main_handoff .experiment-runs/main-sequential .experiment-runs/main-handoff
```

The report separates benchmark and condition outcomes, grade availability, quality among completed artifacts, paired percentage-point effects, failures, usage and costs. Bootstrap intervals are exploratory and use independent task pairs, with a minimum of six usable task pairs. One AA case is descriptive. The completion figure command exports PNG and SVG from the supplied records. Use paid main records for the main-study figures. Keep deterministic formula and LibreOffice validation secondary, report engine limitations and preserve originals and hashes.

```powershell
python -m research.analysis.plot_completion .experiment-runs/main-handoff/figures .experiment-runs/main-sequential/scored.jsonl
python -m research.analysis.plot_completion .experiment-runs/main-handoff/figures .experiment-runs/main-sequential/scored.jsonl --rubric
```

For the results workbook, import each handoff CSV into its own tab. Keep task IDs, conditions and criterion IDs as text, costs and percentage points as numbers, and missing values as blanks. The trial table is the join source for benchmark, task and condition. Use `condition_summary.csv` for rates and denominators, `paired_effects.csv` for contrasts, `criteria.csv` for item-level evidence, and `api_costs.csv` for settled amounts and holds. Use `evidence.json` for the original core and the AA preference counts. Keep feasibility figures and mock fixture files outside the paid main-study workbook and publication figures.

## Frozen execution order

1. log-summary-date-ranges
2. w1_t3
3. purchasing_agents_except_wholesale_retail_and_farm_products__task3
4. secretaries_and_administrative_assistants_except_legal_medical_and_executive__task1
5. social_science_research_assistants__task1
6. sociology_teachers_postsecondary__task1
7. human_resources_specialists__task1
8. constraints-scheduling
9. training_and_development_specialists__task1
10. management_analysts__task1
11. raman-fitting
12. customer_service_representatives__task1
13. cancel-async-tasks
14. online_merchants__task1
15. bookkeeping_accounting_and_auditing_clerks__task2
16. technical_writers__task1
17. multi-source-data-merger
18. civil_engineers__task1
19. producers__task1
20. mechanical_engineering_technicians__task1
21. cobol-modernization
22. sales_representatives_wholesale_and_manufacturing_technical_and_scientific_products__task2

The final qualification rerun passed all 22 hashes and the local project spending gate with provider access disabled. The historical-usage projection is $7.06 generation and $2.36 grading, about $9.43 combined before contingency. Reserving every eligible block simultaneously would cost $60.874 including contingency. The actual cap remains $18.39. Plan for roughly two to five and a half hours if all blocks are admitted. That is a planning estimate, not a measured main-study duration.

## Appended qualification record

The offline batch added 18 tasks in this order after the original 22. New controls are in `.experiment-runs/qualification-next-isolated`. The reporter's existing shadow control is in `.experiment-runs/qualification-job-shadow-reporters_and_correspondents__task1.json`. Keep those records with the workspace when transferring execution.

23. `medical_and_health_services_managers__task2`
24. `medical_secretaries__task1`
25. `computer_and_information_systems_managers__task1`
26. `schemelike-metacircular-eval`
27. `supply_chain_managers__task2`
28. `lawyers__task1`
29. `computer_user_support_specialists__task2`
30. `reporters_and_correspondents__task1`
31. `chess-best-move`
32. `gcode-to-text`
33. `bn-fit-modify`
34. `mechanical_engineers__task1`
35. `computer_and_information_research_scientists__task1`
36. `sparql-university`
37. `online_merchants__task2`
38. `mechanical_engineering_technicians__task2`
39. `training_and_development_specialists__task2`
40. `sales_representatives_wholesale_and_manufacturing_technical_and_scientific_products__task1`

The hospital download succeeded through the publisher's direct URL. The workbook contains the 2025 Q1 rolling four-quarter sheet and 444 hospital records. The medical secretary reference is the 2018 coding table explicitly named in the task and includes 6,484 unique M-chapter codes. The IT reconciliation sources include the AWS vCPU/memory fields and the 216-question NIST CSF assessment. Scheme passed the official verifier with public interpreter code and evaluator-only shadow cases mounted separately. Both distribution-search and regex-chess exceeded the existing Terminal artifact export limit on the positive fixture. AA TeX and video retain their production and evidence gates.

The CDC now publishes the exact 2017–2022 workbook used by the reporter's existing shadow control. Its hash matches the prior positive and no-submission evidence, and the EPA factsheet remains unchanged. The CDC data are reported surveillance counts. The paper should avoid treating them as population prevalence estimates.

The final mix is 11 Terminal-Bench, 28 JobBench and one AA, for 160 scheduled trials. The JobBench tasks cover 24 occupations. The four occupations represented twice have distinct scenarios and no byte-identical starter files across their two tasks. Some public references can overlap. Keep the task-paired primary analysis and report the occupation coverage as a limitation on generalizing the results. The AA scenario remains descriptive.

The later Terminal tasks passed official positive and empty-submission controls using the pinned public toolchains. The SPARQL reference graph stays evaluator-only. The mechanical engineering and HPC cases reuse the common blinded text evidence limits for JSON and SQL, respectively. SQL remains unexecuted during grading. The file check recognizes a complete query-shaped statement. Substantive semantics are evaluated through the existing rubric.

At historical calibration usage rates the 40-task projection is about $17.01 before the $0.25 contingency. The $18.39 cap is unchanged. Even at that projected total, conservative reservation can stop the stream before 40 blocks. Replay of the historical benchmark averages in the frozen order suggests that block 38 may be the first that cannot be admitted. Recalculate with the first three actual blocks, without consulting scores.

The provider-free preflight records roster order, task mix, scheduled trial count and the initial reservation bound in `.experiment-runs/main-roster-40-preflight.json`. It checks all qualification snapshots and the project spending gate. Key setup and launch still require explicit spending approval.

## Next qualification gates

| Candidate | Remaining gate |
| --- | --- |
| `computer_and_information_research_scientists__task2` | Obtain a nonempty official copy of LBNL-2001637 and verify its facility-class benchmarks. The publisher returned 403 and the University of California repository returned an empty 202 response. |
| `personal_financial_advisors__task1` | The FRED and IRS files were retrieved. The Treasury daily 2024 export and official archive returned timeouts. Verify any alternative Treasury copy before adding it. |
| `court_clerks__task1` | The public AOC instructions were retrieved. The task still needs completed-form fidelity and an updated SQLite deliverable with evaluator evidence. |
| `licensing_examiners_and_inspectors__task1` and `sales_agents_securities_and_commodities__task1` | Independently establish as-of-period source fit before reusing format controls. |
| AA `w1_t1` and `w1_t4` | Validate the TeX/TikZ or video/subtitle production and grading paths. They share the existing scenario. |

Share the paper, blog and slide drafts separately from the evidence exports. Transfer public-ready figures, tables and documented aggregates to the team Drive after review. Keep dataset answers, private rubrics, grading packets and keys in the study workspace.

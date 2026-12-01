# Amended JobBench validation

This block is a feasibility gate for the revised workflow. The original three blocks remain frozen. The candidate is the first JobBench task in the proposed stratified cohort, administrative assistance at Heartland Community Services. Its XLSX and PDF outputs exercise reconciliation, native document creation and blinded grading. Run one raw, persona, length-matched and structured trial, using the existing randomized order and prompt templates.

The generator is GPT-5.2-2025-12-11 at reasoning effort none and the judge is GPT-5.4-2026-03-05. Each condition uses the same deterministic input inventory, pinned image, isolated writable workspace and allowance of three incremental actions. Workspace state persists within a trial. The model receives bounded execution diagnostics and file presence after each action. Evaluator inputs and the host credential stay outside the generator container. The grader receives bounded anonymous workbook and page-level PDF evidence. The grader records unknown criteria where the available evidence is insufficient. PDF layout rendering and workbook recalculation are outside this gate.

## Budget

The existing main ledger has $2.383520 settled and one $0.199121 hold. Earlier project ledgers account for $1.438468 in additional settlements and holds. After the $0.25 shared contingency, $15.557359 remains under the $18.39 main-study cap and $15.728891 remains under the $20 shared project ceiling.

At most 12 generation calls reserve 10,000 input and 2,000 output tokens each. At most four grader calls reserve 24,000 input and 2,500 output tokens each. The full reservation is $0.546 generation plus $0.390 grading, or **$0.936**. This uses the existing shared contingency. A planning point of about **$0.47** assumes all 12 generation calls average 6,000 input and 1,200 output tokens, and all four grading calls average 9,000 input and 900 output tokens. Actual usage is unknown.

## Acceptance and stopping rules

- Require a resolved trial record for each of the four conditions and no unresolved new API charges. Require at least two conditions to produce all three valid native files.
- Require at least 75 percent of rubric criteria to receive a verdict in every complete trial. Report the number scored and all abstentions. Report native file completion separately from criterion performance. No condition is required to win.
- Target completion within 20 minutes of wall time for the block. Report actual runtime, spent and held amounts, token use, truncation, execution failures and grader coverage. Review actual costs against complete-block reservations before any further paid work.
- Stop at the end of this block. Stop early on an ambiguous API charge, budget error or missing infrastructure. Retain saved checkpoints and holds. A trial whose workspace was lost can be recorded as missing only through explicit acknowledgement. An approved acknowledgement never resends the affected request.
- If the block fails the feasibility gate, retain its outcomes. Seek approval for a TerminalBench-focused paired study with at least six previously unobserved tasks across capability families if feasible. Report the original JobBench and AA blocks as exploratory feasibility evidence. A scope change requires approval.

After explicit approval, run from the repository root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\start_amended_validation.ps1 -ApprovedCap 0.936
```

Outputs go to `.experiment-runs/amended-validation`. Keep the original runner paused while the validation uses the shared budget. For the mock presentation on December 2, distinguish original paid findings from the fixture results. Target an interpretable checkpoint by December 4 and assembled final evidence by December 6.

## Final workplace feasibility proposal

The first amended block ended with four observed artifact failures and settled at $0.045678. It produced no grader calls and no new holds. The completed records remain in `.experiment-runs/amended-validation`. The launcher below supersedes the historical command above.

The final proposed block uses the same task, frozen generator and grader, condition order, rubric, and sandbox image. Read-only source files have direct relative paths in `/work` and absolute paths under `/inputs`. Every condition gets up to ten incremental actions with the same limits. With at most 6,000 input and 1,200 output tokens per action, generation reserves $1.092 across four trials. The grader reservation remains $0.390. The full cumulative ceiling is **$1.482**. A planning range of **$0.30 to $0.55** allows for more substantive generation than the first validation and grading when files pass. Actual costs are unknown until execution.

Use the existing acceptance thresholds and stop after this block, or earlier on an ambiguous charge, budget error, or infrastructure blocker. If the block fails the feasibility gate, end workplace tuning for the December 8 study and seek approval for the prespecified TerminalBench-focused fallback. Report both JobBench validations and AA as exploratory feasibility evidence. A pass permits a review of actual costs and outputs before deciding on any larger cohort.

After explicit approval:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\start_amended_validation.ps1 -ApprovedCap 1.482
```

The final block uses `.experiment-runs/amended-validation-final`. It accounts for the first validation alongside the original main-study ledger. The original AA hold is unaffected.

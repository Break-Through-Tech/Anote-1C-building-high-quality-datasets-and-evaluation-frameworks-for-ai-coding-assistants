# Research presentation draft

1. **Does structure improve professional task outcomes?** Introduce the paired four-condition design and three benchmark families.
2. **How we measure success.** Distinguish official terminal correctness, workplace file completion, and blinded criterion quality. Explain the length-matched and persona controls.
3. **What the paid feasibility runs found.** Pilot 3/12 complete at $0.388176. Calibration 6/12 on first pass and 8/12 final at $0.607713. Two workplace corrections recovered file delivery.
4. **File delivery and quality diverged.** The calibrated workplace tasks completed in all eight cells. JobBench passed 17/124 criteria and AA passed 3/48 checks across their four conditions. Terminal-Bench remained 0/4.
5. **What needed repair.** The earlier terminal runner gave no interactive shell. The offline controls now exercise persistent command feedback and isolation. OCR improves access to AA scans. Automated quality judgments still require full-artifact checks.
6. **Main-study design.** Schedule all four conditions once per qualified task. Use the frozen GPT-5.2 generator and blinded GPT-5.4 workplace grader. Report paired effects by benchmark and present the AA scenario descriptively. Label pilot, calibration and diagnostic evidence as feasibility evidence.
7. **Three-block main-study checkpoint.** Show 5 passes, 6 failures and 1 infrastructure-related missing outcome. Explain the JobBench truncation and CSV parsing failures and the AA evidence limits. Reserve the study-level effect slide for the final eligible analysis.
8. **What can we conclude now?** Structured and length-matched tied on completion in the two tasks with both outcomes. The AA comparison is missing. The checkpoint is too small to establish a general prompting effect. Compare methods using task-paired completion and criterion evidence alongside runtime and cost.
9. **What Anote can act on.** Give agents feedback they can use to repair the same work. Inspect native artifacts to distinguish file delivery from substantive quality, and record infrastructure gaps separately. Use the bounded workplace validation to decide whether to proceed with the stratified cohort or seek approval for a narrower TerminalBench study.

Speaker note for feasibility slides: One task per benchmark and one trial per condition cannot establish a general prompting effect. Report the pilot and calibration as separate configurations.

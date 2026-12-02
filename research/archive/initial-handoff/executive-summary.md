# Executive summary

The research asks whether a generic structured prompt improves completion and rubric adherence on professional tasks, including whether it adds value beyond length and persona. The current evidence supports task-dependent differences and does not establish a general advantage.

- **JobBench Easy, 15 paired tasks in 10 occupations.** Raw completed 15/15 and structured 14/15. Mean weighted rubric scores were 60.76% and 59.48%. Structured won eight weighted contrasts, tied one, and lost six. A few large losses pulled the mean below raw even though the paired median was +0.80 points.
- **JobBench Easy, five matched four-condition cases.** Structured scored 78.43% weighted versus 78.46% for exact length-matched filler. Structured was +1.47 points versus persona on average, with a negative median and three losses. These are staged comparisons.
- **TerminalBench, ten Sol pairs.** Raw and structured each passed 6/10 tasks. Structured won chess and G-code, lost COBOL and SPARQL, and tied six. For the six tasks with all four conditions, raw and persona passed 4/6 each, structured and length-matched passed 3/6 each. Chess persona is an infrastructure interruption outside that subset.
- **Main JobBench and AA.** Gemini Main reached a rubric floor in three cases, including two with mechanically complete outputs. AA offers preliminary paid case evidence with partial grading and one missing condition. Keep both separate from Easy.
- **Practical takeaway.** Measure native file validity and substantive correctness separately. Evaluate generic wrappers under the target task and tool protocol. Give priority to scoring reliability and outcome-independent controls before interpreting small differences.

# Failure analysis and limitations

| Evidence | Verified observation | Interpretation boundary |
| --- | --- | --- |
| Paid original JobBench | Three invalid responses and one script error, with very heavy generator output and no required artifacts | Observed zero completion under script-first execution cannot isolate model capability |
| Paid amended JobBench | Relative paths failed in the execution directory, and four trials exhausted three actions | This was an environment and allowance stress test |
| Early Gemini workplace | Parser rejected Markdown-fenced JSON, later commands hit write-size and stdout limits | Those diagnostic zeros are interface results |
| Gemini Main | Statistics exhausted 40 actions per condition. Recovered raw left invalid notebook JSON, a mislabeled workbook and no PDF. Civil and management passed native checks with incomplete content | Treat rubric floor separately from mechanical validity |
| Gemini terminal | Raw recovered after 503 then stopped on invalid action. Structured recovered a 503 and reached its six-action limit after a Python syntax error. A candidate existed without official evaluation | No individual verifier failure was observed |
| Sol primary | Raman both missed the 2D fit width/baseline target. Structured COBOL left a syntax-failing candidate, raw chess left a wrong move, and both Scheme trials plus structured SPARQL had no evaluable deliverable | Action exhaustion is observed. Task complexity and context trimming may contribute, but the traces do not identify a causal effect |
| Sol structured/controls | Chess persona attempt 4 timed out and has no saved response | Mark as infrastructure missing. Paid status of the unresolved request is uncertain |

History trimming retained recent execution feedback rather than unlimited context. Repeated inspection and commands may indicate loss of useful state or ordinary task exploration. Output-cap hits, malformed actions, invalid artifacts, missing submissions, verifier failures, and API interruptions are separate. Sol raw COBOL hit the output cap once and still passed.

The projects used different professional artifact and terminal environments, scaffolds, graders and quotas. Stage, cohort, benchmark and model are confounded. Easy eligibility screening limits occupation and format generalization. Small samples and single repetitions limit power and repeatability. Manual Gemini grading was often unblinded. Paid judge scores can be partial or evidence-limited, especially for AA. Official binary verifiers have different test counts and scope. Complete-task matching excludes interrupted and unfinished cells. These data cannot rule out benchmark exposure during model training.

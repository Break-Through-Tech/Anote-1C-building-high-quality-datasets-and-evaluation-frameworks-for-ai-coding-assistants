# Research methodology

The working hypothesis was that explicitly organizing role, context, constraints, procedure and output would improve task completion and adherence over the unchanged benchmark instruction. The registration made structured versus exact length-matched and structured versus persona the primary contrasts, and structured versus raw secondary. An earlier design called for two repetitions. The sequential amendment used one, a frozen order, and complete-block admission under a shared budget. The original paid 40-task roster was planned across TerminalBench, JobBench Main and AA-Briefcase-Lite. Only its first three blocks were attempted. The later cohorts are separate feasibility or comparative studies, with staged controls added to earlier raw and structured trials.

## Task and protocol selection

TerminalBench 2.0 is pinned to `69671fbaac6d67a7ef0dfec016cc38a64ef7a77c`. The local retrieval pins for JobBench and AA-Briefcase-Lite are `d43a66575635da0d3f6cb9a20976dc1a60f3ffc9` and `4dec557b47d43867a1648c0974db1d8208c8b677`. For Easy, use the separate per-task official parquet and snapshot pins in the local launcher and registries. Easy and Main may share identifiers and must remain separate. Eligibility required complete official prompts, locally resolvable sources, original rubrics or official tests, feasible artifact tooling, and an approved data route. Free-model screening excluded unresolved provenance, sensitive inputs, and inaccessible dependencies. The Easy sample spans ten occupations and is a screened sample. The trial CSV records occupation and task coverage. The six Sol four-condition tasks reflect completed frozen blocks, and the interrupted seventh is retained.

## Exact wrapper construction

In the examples below, `ORIGINAL` denotes the unchanged complete benchmark generation instruction. Literal wrapper text and newline composition are shown. The actual original is available only in the authorized checkout and saved requests.

- **Raw** equals `ORIGINAL` byte for byte.
- **Persona** equals `You are an expert professional.

` followed by `ORIGINAL`.
- **Length-matched** equals a token-verified prefix of the repeated neutral text below, single spaces between words, then `

` and `ORIGINAL`. A final word may end a partial sentence. The added text supplies no work instructions. It can still affect attention or tone.
- **Structured** equals the following five lines, a blank line, and `ORIGINAL`.

```text
Role: Work as an expert professional.
Context: Use the task and available materials as the source of context.
Constraints: Follow the stated requirements and respect the available inputs.
Steps: Identify the requested work, inspect relevant inputs, produce the deliverables, and verify them against the task description.
Output format: Use the names, formats, and locations specified in the original task.
```

Neutral text: `The following section is part of this message. This introductory text is included before the original passage.`

Gemini saved counts establish equality for both the user prompt and first request on the five matched tasks. Sol counts establish equality of first-request inputs with the same model, tools and system context. Subsequent feedback can change length. Raw/structured share the input inventory, tools, system instructions, limits and rubric or verifier within task and protocol. Staged controls were run later. Quota resets, project assignment and provider timing are possible confounds. The generic wrapper adds a process reminder, particularly inspection and verification, while repeating instructions already present in some official task cards.

See the [final findings](01_Final_Findings.md) for completed cohort coverage.

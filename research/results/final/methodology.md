# Research methodology

The working hypothesis was that explicitly organizing role, context, constraints, procedure and output would improve task completion and adherence over the unchanged benchmark instruction. The registration made structured versus exact length-matched and structured versus persona the primary contrasts, and structured versus raw secondary. An earlier design called for two repetitions. The sequential amendment used one, a frozen order, and complete-block admission under a shared budget. The original paid 40-task roster was planned across TerminalBench, JobBench Main and AA-Briefcase-Lite. Only its first three blocks were attempted. The later cohorts are separate feasibility or comparative studies, with staged controls added to earlier raw and structured trials.

## Task and protocol selection

TerminalBench 2.0 is pinned to `69671fbaac6d67a7ef0dfec016cc38a64ef7a77c`. The local retrieval pins for JobBench and AA-Briefcase-Lite are `d43a66575635da0d3f6cb9a20976dc1a60f3ffc9` and `4dec557b47d43867a1648c0974db1d8208c8b677`. For Easy, use the separate per-task official parquet and snapshot pins in the local launcher and registries. Easy and Main may share identifiers and must remain separate. Eligibility required complete official prompts, locally resolvable sources, original rubrics or official tests, feasible artifact tooling, and an approved data route. Free-model screening excluded unresolved provenance, sensitive inputs, and inaccessible dependencies. The Easy sample spans ten occupations and is a screened sample. The [curated benchmark inventory](../../../data/README.md) records the exact task selections, provenance, and input checksums. The trial CSV records realized condition coverage and outcomes. The Sol core contains ten completed four-condition task blocks. The earlier chess interruption is retained separately. The enhanced exploratory wave contains five three-condition task blocks.

## Exact wrapper construction

In the examples below, `ORIGINAL` denotes the unchanged complete benchmark generation instruction. Literal wrapper text and newline composition are shown. The actual original is available only in the authorized checkout and saved requests.

- **Raw** equals `ORIGINAL` byte for byte.
- **Persona** equals `You are an expert professional.\n\n` followed by `ORIGINAL`.
- **Length-matched** equals a token-verified prefix of the repeated neutral text below, single spaces between words, then `\n\n` and `ORIGINAL`. A final word may end a partial sentence. The added text supplies no work instructions. It can still affect attention or tone.
- **Structured** equals the following five lines, a blank line, and `ORIGINAL`.

```text
Role: Work as an expert professional.
Context: Use the task and available materials as the source of context.
Constraints: Follow the stated requirements and respect the available inputs.
Steps: Identify the requested work, inspect relevant inputs, produce the deliverables, and verify them against the task description.
Output format: Use the names, formats, and locations specified in the original task.
```

Neutral text: `The following section is part of this message. This introductory text is included before the original passage.`

Gemini saved counts establish equality for both the user prompt and first request on all 15 matched Easy tasks. Sol counts establish equality of first-request inputs with the same model, tools and system context. Subsequent feedback can change length. Raw/structured share the input inventory, tools, system instructions, limits and rubric or verifier within task and protocol. Staged controls were run later. Quota resets, project assignment and provider timing are possible confounds. The generic wrapper adds a process reminder, particularly inspection and verification, while repeating instructions already present in some official task cards.

See the [final findings](findings.md) for completed cohort coverage.

## Implemented enhanced wrapper

The exploratory enhanced condition sent the following exact prefix, then two newline characters, then the unchanged original task instruction. The prefix SHA-256 is `328e526122fb850aa9d0afd707eec3e3dcdb6525dd97817da9653e8a3f2d993e`, verified against all five saved manifests and first requests.

```text
Role: Work as an expert professional.

Context: Use the original task and available materials as the authoritative sources. Identify the objective, required deliverables, relevant inputs and success criteria. Distinguish mandatory requirements from preferences and resolve consequential uncertainties through focused inspection.

Constraints: Preserve input integrity and follow all stated requirements. Work within the available tools and action budget. Avoid unsupported assumptions, unnecessary repeated inspections and unrelated changes.

Steps:

1. Identify the mandatory requirements, dependencies and potential sources of error.
2. Inspect the relevant inputs and choose an efficient approach appropriate to the task.
3. Produce a working solution early enough to allow verification and correction.
4. Validate the solution against the original requirements. Check correctness, completeness, consistency and relevant boundary cases or invariants.
5. If a check fails, diagnose the cause using observed evidence, make a targeted correction and verify the affected behavior.
6. Monitor remaining actions and prioritize completing, validating and submitting mandatory deliverables over optional improvements.

Output format: Produce all requested deliverables using the specified names, formats and locations. Before submission, confirm that the required outputs exist and satisfy the original task requirements.
```

The enhanced neutral length-matched control used this construction. The first space inside the filler string is part of the implementation.

```python
FILLER = ' The following section is part of this message. This introductory text is included before the original passage.'
words = (FILLER * 48).split()
candidate = " ".join(words[:mid]) + "\n\n" + original
```

The search varied `mid` until the provider token count for the full first request matched the enhanced request. It held the developer message, tools and initial state fixed. The first responses confirmed equal reported input tokens for both conditions on all five tasks. The match applies to the first request. Later requests can differ as execution histories diverge.

## Evaluation framework

[Architecture diagram](figures/architecture.png)

1. **Load pinned materials.** `research/retrieve.py` pins sources and `research/tasks.py` constructs generation and evaluator records. The Easy batch launcher validates the official prompt, inputs, rubric and image against reviewed snapshots.
2. **Construct prompts.** `research/prompts.py` contains the frozen role, structured and neutral wrappers. `tools/free_workplace_controls.py` and `tools/terminal_sol_controls.py` verify exact model token counts. The original task remains unchanged. Keep system instructions and tool access fixed within each pair.
3. **Execute.** Earlier paid studies generated scripts. `tools/free_workplace.py` supports input inspection, persistent incremental writes, command output, and feedback on missing files. `tools/free_terminal_pilot.py` handles the historical Gemini terminal route. `tools/terminal_sol_pair.py` runs the Sol Responses API terminal loop with isolated shell feedback. The local runner trims older tool history until the serialized UTF-8 request plus 512 bytes of headroom fits within 12,000 bytes. After generation, it checks provider-reported usage against ceilings of 12,000 input tokens and 3,000 output tokens. `research/terminal_offline.py` creates the local Docker sandbox and runs pinned official verification.
4. **Evaluate separately.** JobBench native completion checks file set and validity. End-to-end scores use every original criterion and retain applicable missing-artifact zeros. Unweighted score averages decisions. Weighted score first averages criteria within each rubric item, then weights the item means. AA evaluation includes criterion and pairwise evidence where available. Terminal official success requires explicit submission and an official pass. Check adherence divides passed by passed plus failed, reporting skips and errors separately. Unevaluated candidates have no check denominator.
5. **Record and govern.** `research/ledger.py` reserves integer microdollars before transport and settles requests from returned usage. A lost response retains the hold. The free route accounts for provider attempts and bounded retries and preserves recoverable segments. Run time is active wall time and may include evaluation depending on protocol. Account separately for token-count and inference calls. `tools/free_workplace_batch.py` requires whole blocks to fit verified quota. Sol controls require conservative complete-block budget admission.

Evaluator-only tests, reference answers and rubrics are isolated from generation inputs. The shareable package uses sanitized decision IDs and figures. An authorized local review can follow request hashes and artifact hashes back to the underlying evidence.

See the [final findings](findings.md) for completed cohort coverage.

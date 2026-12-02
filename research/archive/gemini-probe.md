# Gemini free-tier suitability probe

This probe is separate from the GPT-5.2 sequential study. It runs raw prompting on the existing JobBench supply-chain and AA workbook calibration tasks with Gemini 4 Hydrogen at low thinking and Gemini 3.5 Flash-Lite at minimal. These are the lowest documented settings for the respective models. Use results to assess suitability for this harness, without interpreting the comparison as an isolated model effect or adding the tasks to the primary sample.

The adapter uses synchronous Gemini Interactions with server-side storage disabled. It reuses local inspection, production, one correction when triggered, file checks and existing staged sources. It calls no hosted tools. The combined thinking/output allowances are 5,000 for inspection and 12,000 each for production and correction. The request ledger stores native usage, model response and latency. One timed-out request keeps its quota reservation and is never automatically resent. At most six generation requests per model plus two Decision requests are admitted. Model requests are separated by at least 13 seconds for Hydrogen and five seconds for Flash-Lite within the probe.

Decision 1 uses the separate Decisions endpoint. The two blinded calibration workbooks have verified positive and negative examples for native formulas and explicit cross-sheet references. Probabilities at or above 0.8 and at or below 0.2 receive labels. The middle range is unscored. This is a mechanical check of controlled evidence. It cannot validate correctness of formulas, business quality, pairwise preferences or layout. Native XML already gives deterministic truth for the two checks. Keep the independent main judge for broader quality unless substantive controls support a switch.

Only run on a confirmed unbilled project. The wrapper can accept the key via a masked prompt. Google can use free-tier submissions for product improvement under its terms. Confirm permission to submit the benchmark materials before running, and keep team data, private files and hidden rubrics out of free requests.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_gemini_probe.ps1 -ConfirmedUnbilledProject
```

Live outputs go to .experiment-runs/gemini-probe, separately from synthetic fixtures. Inspect generation.json for execution outcomes and Decision probabilities in decision.json. The Gemini credential was unavailable in the agent process. Live completion and grading reliability remain unmeasured.

With the current six-task main roster, four Terminal runs consume up to 24 calls and 20 workplace runs consume up to 60 calls. Seven tasks raise the bound to 96 generation calls. At 20 RPD, Hydrogen and 3.8 Flash would need five quota days at these bounds, before allowing for other project traffic or task-block scheduling. Flash-Lite at 500 RPD fits a day by quota. Endpoint latency and sandbox runtime still need measurement. Start with the two-task probe. Keep GPT-5.2 as the fallback if the free path cannot demonstrate useful output and fit the December 8 deadline.

## Live results and bounded follow-up

The initial live probe recorded nine requests, seven responses and two unresolved reservations. Each Hydrogen trial stopped on its first request with HTTP 503. Flash-Lite completed five generation requests across two tasks. Decision 1 answered both control requests and matched all four mechanical labels. No OpenAI costs were incurred. The 503s are service interruptions. Google documents them as retryable, and the shared request format returned useful Flash-Lite responses. This supports retrying once without establishing the underlying Hydrogen-specific cause.

Flash-Lite JobBench inspected the required sources and exposed both ITEM_CODE and item_code in the public observation. Initial production returned incomplete at 11,996 of 12,000 tokens and ended mid-string. The correction finished at 11,519 tokens, but joined the uppercase inventory header using the lowercase key. The logs support an output-cap failure followed by a model-authored schema bug. The follow-up maps near-cap incomplete responses to length explicitly. The run produced no deliverables.

The Flash-Lite AA workbook opens and contains 135 formulas, including 21 cross-sheet references, in a model with five populated tabs and one blank sheet. The script never accessed the staged inputs. Several hardcoded values lack traceable source support. The 2025 dashboard market volume points to a 2022 build cell. Dashboard revenue and EBITDA link to blank cells even though those calculations exist elsewhere. The feed-sensitivity table is static. There are no cached formula values. These are material quality failures despite file completion.

The separate follow-up runs the raw regex-log task once per Gemini model with the existing six-turn, 4,000-token-per-call adapter and evaluator-only official verifier. It permits one new Hydrogen workplace trial for each of the original two 503 interruptions. Successful Flash-Lite and Decision requests from the first probe are not resent. One new Decision request checks the workbook's period alignment, revenue link, formula-driven sensitivity, and the underlying EBITDA calculation against offline established labels. This small control checks interpretation of supplied evidence and does not justify replacing the main GPT-5.4 judge.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\research\start_gemini_probe.ps1 -ConfirmedUnbilledProject -Followup
```

At most 19 requests are admitted, including 12 Hydrogen generation requests, six Flash-Lite generation requests and one Decision request. Original results stay in gemini-probe and follow-up results use gemini-followup. Use permitted data on the confirmed unbilled project only. Keep any subsequent Gemini benchmark results separate from main evidence.

Workbook review correction: the Flash-Lite AA dashboard revenue and EBITDA references are populated intermediary formulas, not blank targets. The pinned official LibreOffice worker recalculated both chains without changing the original artifact. The substantive Decision 1 revenue label matches the corrected reference, so the substantive control has three matching labels and one abstention. The period mismatch, static sensitivity values, and unverified source provenance remain. This reinspection does not change original records or the main evaluator.

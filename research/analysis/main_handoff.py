"""Build evidence-labeled main-study tables without calling a provider."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
from statistics import mean, median

from ..analyze import bootstrap, summarize
from ..audit import jsonl
from ..prompts import CONDITIONS
from ..run_pilot import atomic_json


def write_table(path, rows):
    if rows:
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def cost_checkpoint(source):
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((source / "summary.json").read_text(encoding="utf-8"))
    if manifest["evidence"] != "paid" or summary["evidence"] != "paid":
        raise ValueError("The cost checkpoint requires paid main-study accounting")
    order = manifest["order"]
    blocks = summary["completed_blocks"]
    if len(blocks) != 3 or blocks != order[:3]:
        raise ValueError("The cost checkpoint requires exactly the first three completed blocks")
    with closing(sqlite3.connect((source / "ledger.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as db:
        requests = db.execute("SELECT id,actual,held FROM requests").fetchall()
    committed = sum(held if actual is None else actual for _, actual, held in requests)
    if committed != summary["committed_microdollars"]:
        raise ValueError("Ledger differs from the completed-block accounting checkpoint")
    tasks = manifest["snapshot"]["tasks"]
    costs = []
    for tid in blocks:
        benchmark = tasks[tid]["benchmark"]
        generation_prefix = f"main/{benchmark}/{tid}/"
        grouped = [(key, actual, held) for key, actual, held in requests
                   if key.startswith((generation_prefix, f"binary/{tid}/", f"pair/{tid}-1-"))]
        costs.append({"task": tid, "benchmark": benchmark,
                      "generation_usd": sum(actual or 0 for key, actual, _ in grouped
                                            if key.startswith(generation_prefix)) / 1_000_000,
                      "grading_usd": sum(actual or 0 for key, actual, _ in grouped
                                         if not key.startswith(generation_prefix)) / 1_000_000,
                      "unresolved_usd": sum(held for _, actual, held in grouped
                                            if actual is None) / 1_000_000})
    return {"blocks": costs, "remaining_after_contingency_usd":
            (manifest["cap"] - manifest["reserve"] - committed) / 1_000_000}


def run(source, output, mock=False):
    kind = "mock" if mock else "paid"
    records = jsonl(source / "scored.jsonl")
    if not records or any(row["stage"] != "main" or row["evidence"] != kind for row in records):
        raise ValueError("Expected one explicitly labeled main-study evidence source")
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    if manifest["evidence"] != kind:
        raise ValueError("Manifest evidence does not match trial records")
    summary = json.loads((source / "summary.json").read_text(encoding="utf-8"))
    expected = {(tid, condition) for tid in summary["completed_blocks"] for condition in CONDITIONS}
    if expected != {(r["task_id"], r["condition"]) for r in records} or len(expected) != len(records):
        raise ValueError("Main records must contain each admitted four-condition block")
    output.mkdir(parents=True, exist_ok=True)
    result = summarize(records, "main", 1, evidence=kind)
    summary_rows, contrasts, trials, criteria = [], [], [], []
    for benchmark, view in result.items():
        for condition in CONDITIONS:
            rows = [r for r in records if (r["benchmark"], r["condition"]) == (benchmark, condition)]
            completion = [r["completion"] for r in rows if r["completion"] is not None]
            quality = [r["rubric_adherence"] for r in rows if r.get("rubric_adherence") is not None]
            conditional = [r["rubric_adherence"] for r in rows if r["completion"] and r.get("rubric_adherence") is not None]
            summary_rows.append({"evidence": kind, "benchmark": benchmark, "condition": condition,
                                 "usable_completion": len(completion), "completed": sum(completion),
                                 "completion_rate": mean(completion) if completion else None,
                                 "rubric_n": len(quality), "rubric_mean": mean(quality) if quality else None,
                                 "valid_artifact_rubric_n": len(conditional),
                                 "valid_artifact_rubric_mean": mean(conditional) if conditional else None,
                                 "median_generation_sec": median([r["runtime_sec"] for r in rows
                                                                  if r.get("runtime_sec") is not None])
                                 if any(r.get("runtime_sec") is not None for r in rows) else None})
        for name, metric in view["metrics"].items():
            for control, contrast in metric["comparisons"].items():
                differences = [(tid, rates["structured"] - rates[control])
                               for tid, rates in metric["task_scores"].items()]
                ci = bootstrap(differences) if not mock and len(differences) >= 6 else None
                contrasts.append({"evidence": kind, "benchmark": benchmark, "metric": name, "control": control,
                                  "tasks": len(differences), "effect_percentage_points": 100 * contrast["difference"],
                                  "structured_higher": sum(value > 0 for _, value in differences),
                                  "ties": sum(value == 0 for _, value in differences),
                                  "control_higher": sum(value < 0 for _, value in differences),
                                  "ci95_low_pp": 100 * ci[0] if ci else None,
                                  "ci95_high_pp": 100 * ci[1] if ci else None})
    for row in records:
        usage = row.get("usage", [])
        details = row.get("details", {})
        trial = {"evidence": kind, "benchmark": row["benchmark"], "task": row["task_id"], "condition": row["condition"],
                 "completion": row["completion"], "rubric_adherence": row.get("rubric_adherence"),
                 "infrastructure_error": bool(row.get("infrastructure_error")), "error": row.get("error"),
                 "execution_status": details.get("execution", {}).get("status"),
                 "submission_status": details.get("submission_status"),
                 "correction_used": (details.get("initial") or {}).get("corrective_turn"),
                 "truncated_calls": sum(call.get("finish_reason") == "length" for call in usage),
                 "input_tokens": sum(call["input_tokens"] for call in usage),
                 "output_tokens": sum(call["output_tokens"] for call in usage),
                 "reasoning_tokens": sum(call.get("reasoning_tokens") or 0 for call in usage),
                 "runtime_sec": row.get("runtime_sec"), "generation_cost_usd": row.get("api_cost_usd")}
        trials.append(trial)
        criteria.extend({"evidence": kind, "benchmark": trial["benchmark"], "task": trial["task"],
                         "condition": trial["condition"], "criterion": v["id"], "verdict": v["pass"]}
                        for v in row.get("outcomes", []))
    with closing(sqlite3.connect((source / "ledger.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as db:
        grouped = db.execute("SELECT id,actual,held FROM requests").fetchall()
    accounts = []
    for label, prefix in (("generation", "main/"), ("binary", "binary/"), ("pairwise", "pair/")):
        calls = [(actual, held) for key, actual, held in grouped if key.startswith(prefix)]
        accounts.append({"evidence": kind, "role": label, "requests": len(calls),
                         "settled_usd": sum(actual for actual, _ in calls if actual is not None) / 1_000_000,
                         "held_usd": sum(held for actual, held in calls if actual is None) / 1_000_000})
    for label, rows in (("condition_summary", summary_rows), ("paired_effects", contrasts),
                        ("trials", trials), ("criteria", criteria), ("api_costs", accounts)):
        write_table(output / f"{label}.csv", rows)
    pairs = json.loads((source / "aa-pairwise.json").read_text(encoding="utf-8"))
    core = set(manifest["order"][:6])
    core_result = summarize([row for row in records if row["task_id"] in core],
                            "main", 1, evidence=kind)
    atomic_json(output / "evidence.json", {"evidence": kind, "planned_order": manifest["order"],
                "completed_blocks": summary["completed_blocks"], "paired_results": result,
                "original_core_results": core_result, "aa_pairs": pairs,
                "accounting": accounts})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--mock", action="store_true")
    parser.add_argument("--cost-checkpoint", action="store_true")
    args = parser.parse_args()
    if args.cost_checkpoint:
        if args.output or args.mock:
            parser.error("--cost-checkpoint expects only the paid source directory")
        print(json.dumps(cost_checkpoint(args.source), indent=2))
    elif args.output:
        run(args.source, args.output, args.mock)
    else:
        parser.error("Specify an output directory for results tables")


if __name__ == "__main__":
    main()

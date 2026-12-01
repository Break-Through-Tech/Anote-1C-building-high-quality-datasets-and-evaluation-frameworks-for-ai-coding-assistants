"""Summarize verified run records with paired benchmark-specific comparisons."""
import argparse
from collections import Counter, defaultdict
import json
from math import comb
from pathlib import Path
import random
from statistics import mean, stdev

from .audit import jsonl
from .prompts import CONDITIONS


def bootstrap(pairs, seed=42, draws=10000):
    groups = defaultdict(list)
    for group, difference in pairs:
        groups[group].append(difference)
    if len(groups) < 2:
        return None
    units = list(groups.values())
    rng = random.Random(seed)
    sample = sorted(mean(value for unit in rng.choices(units, k=len(units)) for value in unit)
                    for _ in range(draws))
    return [sample[int(draws * 0.025)], sample[int(draws * 0.975) - 1]]


def mcnemar(pairs):
    up = sum(a and not b for a, b in pairs)
    down = sum(b and not a for a, b in pairs)
    n = up + down
    return {"structured_only": up, "control_only": down,
            "p": min(1.0, 2 * sum(comb(n, i) for i in range(min(up, down) + 1)) / 2**n)}


def summarize(rows, stage, trials=3, inference=False, evidence="paid"):
    benchmarks = defaultdict(list)
    seen = set()
    for row in rows:
        if row.get("stage") != stage or row.get("evidence") != evidence:
            continue
        key = tuple(row[field] for field in ("benchmark", "task_id", "condition", "trial"))
        if key in seen:
            raise ValueError(f"Duplicate trial {key}")
        seen.add(key)
        benchmarks[row["benchmark"]].append(row)
    result = {}
    for benchmark, records in sorted(benchmarks.items()):
        output = {"runs": len(records), "errors": dict(Counter(
            row["error"] for row in records if row.get("error"))), "metrics": {}}
        for metric in ("completion", "rubric_adherence"):
            cells = defaultdict(dict)
            groups = {}
            for row in records:
                value = row.get(metric)
                if value is not None and not row.get("infrastructure_error"):
                    task = row["task_id"]
                    groups[task] = row.get("cluster") or task
                    cells[task][row["condition"], row["trial"]] = value
            expected = {(condition, trial) for condition in CONDITIONS for trial in range(1, trials + 1)}
            task_scores = {
                task: {condition: mean(values[condition, trial] for trial in range(1, trials + 1))
                       for condition in CONDITIONS}
                for task, values in sorted(cells.items()) if set(values) == expected
            }
            if not task_scores:
                continue
            scores = {}
            for condition in CONDITIONS:
                values = [row[condition] for row in task_scores.values()]
                scores[condition] = {"mean": mean(values), "sd": stdev(values) if len(values) > 1 else None}
            comparisons = {}
            for control in CONDITIONS[:-1]:
                diffs = [(groups[task], row["structured"] - row[control]) for task, row in task_scores.items()]
                comparison = {"difference": mean(x[1] for x in diffs)}
                if stage == "main" and inference and benchmark != "aa-briefcase-lite":
                    comparison["ci95"] = bootstrap(diffs)
                    if metric == "completion" and trials == 3:
                        comparison["mcnemar"] = mcnemar(
                            [(row["structured"] > 0.5, row[control] > 0.5) for row in task_scores.values()])
                comparisons[control] = comparison
            output["metrics"][metric] = {"complete_paired_tasks": len(task_scores),
                                         "scores": scores, "comparisons": comparisons,
                                         "task_scores": task_scores}
        result[benchmark] = output
    return result


def add_human_scores(rows, review, key, verdicts):
    """Join an adjudicated blinded worklist after review is complete."""
    from .scoring import job_scores

    if set(verdicts) - set(key) or set(key) != set(review):
        raise ValueError("Unknown or mismatched blinded review IDs")
    by_trial = {}
    for alias, decisions in verdicts.items():
        task_id, condition, trial = key[alias].split("/")
        criteria = review[alias]["criteria"]
        ids = {item.get("id", item.get("check_id")) for item in criteria}
        if set(decisions) != ids or not ids or any(v not in (True, False, None) or
                                                  type(v) not in (bool, type(None))
                                                  for v in decisions.values()):
            raise ValueError("Expected a complete keyed true/false/null rubric decision")
        by_trial[task_id, condition, int(trial)] = (criteria, decisions)
    for row in rows:
        match = by_trial.get((row["task_id"], row["condition"], row["trial"]))
        if match is None:
            if row["stage"] == "main" and row["benchmark"] != "terminal-bench-2" and not row["artifacts"]:
                row = {**row, "rubric_adherence": 0, "rubric_source": "missing_artifact_default"}
            yield row
            continue
        criteria, decisions = match
        judged = [{"id": cid, "pass": value} for cid, value in decisions.items()]
        score, weighted = None, None
        if None not in decisions.values():
            if row["benchmark"] == "job-bench":
                score, weighted = job_scores(criteria, judged)
            else:
                score = mean(decisions.values())
        yield {**row, "rubric_adherence": score, "weighted_rubric": weighted,
               "rubric_source": "adjudicated_human", "outcomes": judged}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("--stage", choices=("pilot", "calibration", "main"), required=True)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--inference", action="store_true")
    parser.add_argument("--mock", action="store_true", help="Validate fixtures only")
    parser.add_argument("--human-verdicts", type=Path, help="Adjudicated blinded verdict JSON for a main run")
    args = parser.parse_args()
    if args.mock and (args.inference or args.human_verdicts):
        parser.error("Fixture records do not support inference or human verdict merging")
    rows = jsonl(args.records)
    if args.human_verdicts:
        if args.stage != "main":
            parser.error("This human review import is for the main study")
        root = args.records.parent
        rows = add_human_scores(rows,
                                json.loads((root / "human-review/review.json").read_text(encoding="utf-8")),
                                json.loads((root / "review-key-private.json").read_text(encoding="utf-8")),
                                json.loads(args.human_verdicts.read_text(encoding="utf-8")))
    result = summarize(rows, args.stage, args.trials, args.inference, "mock" if args.mock else "paid")
    if not result:
        parser.error("No verified paid run records for the requested stage")
    print(json.dumps({"evidence": "mock", "results": result} if args.mock else result, indent=2))


if __name__ == "__main__":
    main()

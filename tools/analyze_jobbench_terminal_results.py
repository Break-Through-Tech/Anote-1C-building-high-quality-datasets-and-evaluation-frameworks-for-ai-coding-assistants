"""Offline, task-paired analysis of frozen JobBench and TerminalBench results."""
import argparse
from collections import defaultdict
import csv
from math import comb
from pathlib import Path
from random import Random
from statistics import mean, median

from research.scoring import job_scores

RESULTS = Path("research/results")
CONDITIONS = ("raw", "persona", "length_matched", "structured")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def binary(value):
    return {"True": True, "False": False}[value]


def keyed(rows, key):
    result = {key(row): row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate task, condition or criterion key")
    return result


def summarize(values):
    n = len(values)
    wins = sum(x > 1e-12 for x in values)
    losses = sum(x < -1e-12 for x in values)
    discordant = wins + losses
    row = dict(tasks=n, mean=mean(values), median=median(values), wins=wins, ties=n-discordant, losses=losses)
    if n >= 6:
        rng = Random(2304)
        draws = sorted(mean(rng.choices(values, k=n)) for _ in range(10000))
        row.update(ci_low=draws[250], ci_high=draws[9749],
                   sign_p=min(1, 2 * sum(comb(discordant, k) for k in range(min(wins, losses) + 1))
                              / 2**discordant) if discordant else 1.0)
    return row


def holm(rows):
    eligible = sorted((row for row in rows if "sign_p" in row), key=lambda row: row["sign_p"])
    lower = 0
    for index, row in enumerate(eligible):
        lower = max(lower, min(1, (len(eligible) - index) * row["sign_p"]))
        row["holm_p"] = lower


def add_controls(base, decisions, trials, existing):
    """Validate the final pending ten blocks against the original Easy rubric IDs and weights."""
    expected_tasks = {task for task, _ in base} - {task for task, _ in existing}
    expected_trials = {(task, c) for task in expected_tasks for c in ("persona", "length_matched")}
    by_trial = keyed(trials, lambda x: (x["task_id"], x["condition"]))
    if set(by_trial) != expected_trials or len(expected_trials) != 20:
        raise ValueError("Expected exactly the twenty previously ungraded control trials")
    original = defaultdict(dict)
    for row in read(RESULTS / "gemini-easy-cohort-criteria.csv"):
        cid = row["criterion_id"]
        original[row["task_id"]][cid] = {
            "id": cid, "item": cid.split(".")[0], "weight": float(row["rubric_item_weight"])}
    observed = defaultdict(dict)
    for row in decisions:
        key = row["task_id"], row["condition"]
        cid = row["criterion_id"]
        if key not in expected_trials or cid in observed[key] or cid not in original[key[0]]:
            raise ValueError("Unexpected or duplicate criterion decision")
        if float(row["rubric_item_weight"]) != original[key[0]][cid]["weight"]:
            raise ValueError("A control rubric weight differs from the original Easy rubric")
        observed[key][cid] = binary(row["pass"])
    for key, trial in by_trial.items():
        criteria = original[key[0]]
        unweighted, weighted = job_scores(list(criteria.values()),
            [{"id": cid, "pass": verdict} for cid, verdict in observed[key].items()])
        if (abs(unweighted-float(trial["score_unweighted"])) > 1e-9
                or abs(weighted-float(trial["score_weighted"])) > 1e-9):
            raise ValueError(f"Saved trial score disagrees with criterion decisions: {key}")
        binary(trial["completion"])
    return by_trial


def workplace(row):
    return {"completion": int(binary(row["completion"])),
            "weighted": float(row["score_weighted"]), "unweighted": float(row["score_unweighted"]),
            **{k: float(row[k]) for k in ("request_attempts", "input_tokens", "output_tokens", "active_seconds")}}


def analyze(execution, additional_trials=None, additional_decisions=None):
    contrasts, per_task, means = [], [], []

    def family(label, cells, treatment, comparators, metrics, *, require_complete=False):
        selected = {}
        for task in sorted({t for t, _ in cells}):
            if require_complete and not all((task, c) in cells for c in CONDITIONS):
                continue
            selected[task] = {c: cells[task, c] for c in (treatment, *comparators) if (task, c) in cells}
        rows = []
        for c in (treatment, *comparators):
            for metric in metrics:
                vals = [g[c][metric] for g in selected.values() if c in g and metric in g[c]]
                if vals:
                    means.append(dict(cohort=label, condition=c, metric=metric, tasks=len(vals), mean=mean(vals)))
        for comparator in comparators:
            for metric in metrics:
                values = []
                for task, group in selected.items():
                    if metric in group.get(treatment, {}) and metric in group.get(comparator, {}):
                        d = group[treatment][metric] - group[comparator][metric]
                        values.append(d)
                        per_task.append(dict(cohort=label, task=task, metric=metric, treatment=treatment,
                                             comparator=comparator, difference=d))
                if values:
                    row = summarize(values)
                    if metric not in ("completion", "weighted", "unweighted"):
                        row.pop("sign_p", None)  # Efficiency is descriptive.
                    rows.append(dict(cohort=label, metric=metric, treatment=treatment, comparator=comparator, **row))
        holm(rows)
        contrasts.extend(rows)

    gem = read(RESULTS / "gemini-trials.csv")
    easy = keyed([r for r in gem if r["cohort"] == "Easy"], lambda x: (x["task_id"], x["condition"]))
    original_controls = keyed([r for r in read(RESULTS / "gemini-easy-control-trials.csv")
                               if r["condition"] in ("persona", "length_matched")],
                              lambda x: (x["task_id"], x["condition"]))
    metrics = ("completion", "weighted", "unweighted", "request_attempts", "input_tokens", "output_tokens", "active_seconds")
    easy_values = {k: workplace(r) for k, r in easy.items()}
    family("Easy 15 raw-versus-structured", easy_values, "structured", ("raw",), metrics)
    jointly_complete = {task for task, _ in easy_values if all(easy_values[task, c]["completion"] for c in ("raw", "structured"))}
    family("Easy native-complete sensitivity", {k:v for k,v in easy_values.items() if k[0] in jointly_complete},
           "structured", ("raw",), ("weighted", "unweighted"))
    for cohort in ("Main", "Workplace feasibility"):
        family(f"Gemini {cohort}", {(r["task_id"], r["condition"]): workplace(r) for r in gem if r["cohort"] == cohort},
               "structured", ("raw",), metrics)
    controls = original_controls
    if additional_trials is not None:
        controls = original_controls | add_controls(easy, additional_decisions, additional_trials, original_controls)
    family("Easy 15 four-condition staged" if additional_trials is not None else "Easy five four-condition staged",
           {k: workplace(r) for k, r in (easy | controls).items()}, "structured",
           ("raw", "persona", "length_matched"), metrics, require_complete=True)
    sol = keyed([r for r in execution if r["cohort"] in ("Sol original", "Sol original controls", "Sol exploratory")
                 and r["outcome"] != ""], lambda x: (x["cohort"], x["task"], x["condition"]))
    for label, cohorts, treatment, comparators, complete in (
        ("Sol 10 raw-versus-structured", ("Sol original",), "structured", ("raw",), False),
        ("Sol 10 four-condition staged", ("Sol original", "Sol original controls"), "structured",
         ("raw", "persona", "length_matched"), True),
        ("Sol five enhanced exploratory", ("Sol exploratory",), "enhanced", ("enhanced_length_matched", "structured"), False),
    ):
        cells = {(t, c): {"completion": int(binary(row["outcome"])), "submission": int(binary(row["submitted"])),
                         "actions": int(row["action_slots"])}
                 for (cohort, t, c), row in sol.items() if cohort in cohorts}
        family(label, cells, treatment, comparators, ("completion", "submission", "actions"), require_complete=complete)
    return contrasts, per_task, means


def save_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terminal-patterns", type=Path, required=True)
    parser.add_argument("--additional-trials", type=Path)
    parser.add_argument("--additional-decisions", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if bool(args.additional_trials) != bool(args.additional_decisions):
        parser.error("Provide both finalized additional exports or neither")
    data = analyze(read(args.terminal_patterns), read(args.additional_trials) if args.additional_trials else None,
                   read(args.additional_decisions) if args.additional_decisions else None)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, rows in zip(("paired-statistics.csv", "task-differences.csv", "condition-means.csv"), data):
        save_csv(args.output / name, rows)


if __name__ == "__main__":
    main()

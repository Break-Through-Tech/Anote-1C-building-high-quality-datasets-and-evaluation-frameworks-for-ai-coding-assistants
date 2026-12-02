"""Compare locked reviewer scorecards with preserved original JobBench grades."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

VERDICTS = {"pass", "fail", "insufficient"}


def load_scorecard(path, expected):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    scores = {}
    for row in rows:
        key = row["review_id"], row["criterion_id"]
        verdict = row["verdict"].strip().lower()
        if key in scores or verdict not in VERDICTS or not row["evidence_location"].strip() or not row["rationale"].strip():
            raise ValueError(f"{path.name}: invalid, duplicate or unsupported decision at {key}")
        scores[key] = verdict
    if set(scores) != expected:
        raise ValueError(f"{path.name}: criterion coverage differs from the frozen scorecard")
    return scores


def agreement(first, second):
    n = len(first)
    binary = [(a, b) for a, b in zip(first, second) if a != "insufficient" and b != "insufficient"]
    pp, ff, pf, fp = (binary.count(pair) for pair in (("pass", "pass"), ("fail", "fail"),
                                                    ("pass", "fail"), ("fail", "pass")))
    m = len(binary)
    observed = (pp + ff) / m if m else None
    chance = ((pp + pf) * (pp + fp) + (ff + fp) * (ff + pf)) / m**2 if m else None
    return {"criteria": n, "exact_three_state": sum(a == b for a, b in zip(first, second)) / n,
            "binary_comparable": m, "binary_agreement": observed,
            "positive_agreement": 2 * pp / (2 * pp + pf + fp) if 2 * pp + pf + fp else None,
            "negative_agreement": 2 * ff / (2 * ff + pf + fp) if 2 * ff + pf + fp else None,
            "kappa_binary": (observed - chance) / (1 - chance) if m and chance < 1 else None,
            "insufficient_first": first.count("insufficient"), "insufficient_second": second.count("insufficient")}


def scores(criteria, values):
    # Bound scores without silently converting an independent insufficient-evidence vote.
    items = defaultdict(list)
    weights = {}
    for row, value in zip(criteria, values):
        items[row["item"]].append((int(value == "pass"), int(value != "fail")))
        weights[row["item"]] = row["weight"]
    total = sum(weights.values())
    return {name: [round(value, 12) for value in bounds] for name, bounds in {
        "unweighted": [sum(v[i] for group in items.values() for v in group) / len(values) for i in (0, 1)],
        "weighted": [sum(weights[k] * sum(v[i] for v in group) / len(group)
                         for k, group in items.items()) / total for i in (0, 1)],
    }.items()}


def analyze(key, first, second, consensus):
    expected = {(rid, row["id"]) for rid, item in key.items() for row in item["criteria"]}
    cards = [load_scorecard(path, expected) for path in (first, second, consensus)]
    cases, contrasts, details = [], [], []
    pooled = defaultdict(lambda: [[], []])
    for rid, item in key.items():
        criteria = item["criteria"]
        original = ["pass" if row["original_pass"] else "fail" for row in criteria]
        a, b, c = ([card[rid, row["id"]] for row in criteria] for card in cards)
        groups = {"reviewer_a": a, "reviewer_b": b, "consensus": c, "original": original}
        values = {label: scores(criteria, decision) for label, decision in groups.items()}
        metrics = {}
        for name, one, two in (("reviewers", a, b), ("consensus_vs_original", c, original),
                               ("reviewer_a_vs_original", a, original), ("reviewer_b_vs_original", b, original),
                               ("consensus_vs_reviewer_a", c, a), ("consensus_vs_reviewer_b", c, b)):
            metrics[name] = agreement(one, two)
            pooled[name][0].extend(one)
            pooled[name][1].extend(two)
        delta = {}
        for metric in ("weighted", "unweighted"):
            baseline = item["original_scores"][metric]
            if abs(values["original"][metric][0] - baseline) >= 1e-9:
                raise ValueError(f"Original {metric} score differs from its saved decisions for {rid}")
            lower, upper = values["consensus"][metric]
            delta[metric] = [lower - baseline, upper - baseline]
        cases.append({"review_id": rid, "task": item["task"], "split": item["split"],
                      "condition": item["condition"], "agreement": metrics, "scores": values,
                      "consensus_minus_original": delta,
                      "absolute_difference_when_resolved": {
                          m: abs(x[0]) if x[0] == x[1] else None for m, x in delta.items()}})
        for i, row in enumerate(criteria):
            details.append({"review_id": rid, "criterion_id": row["id"],
                            **{label: decision[i] for label, decision in groups.items()}})
    grouped = defaultdict(dict)
    for case in cases:
        grouped[case["split"], case["task"]][case["condition"]] = case
    for (split, task), group in grouped.items():
        for comparator in ("raw", "persona", "length_matched"):
            if "structured" not in group or comparator not in group:
                continue
            for metric in ("weighted", "unweighted"):
                a, b = (group[c]["scores"] for c in ("structured", comparator))
                lo, hi = a["consensus"][metric]
                blo, bhi = b["consensus"][metric]
                contrasts.append({"split": split, "task": task, "metric": metric, "comparator": comparator,
                                  "original_difference": a["original"][metric][0] - b["original"][metric][0],
                                  "consensus_difference_range": [lo - bhi, hi - blo]})
    by_condition = {}
    for condition in sorted({x["condition"] for x in cases}):
        group = [x for x in cases if x["condition"] == condition]
        by_condition[condition] = {}
        for metric in ("weighted", "unweighted"):
            exact = [x["consensus_minus_original"][metric][0] for x in group
                     if x["absolute_difference_when_resolved"][metric] is not None]
            by_condition[condition][metric] = {"submissions": len(group), "resolved": len(exact),
                                              "mean_signed": sum(exact) / len(exact) if exact else None,
                                              "mean_absolute": sum(map(abs, exact)) / len(exact) if exact else None}
    return {"pooled": {k: agreement(*v) for k, v in pooled.items()}, "submissions": cases,
            "by_condition": by_condition, "paired_sensitivity": contrasts, "criterion_decisions": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--reviewer-a", type=Path, required=True)
    parser.add_argument("--reviewer-b", type=Path, required=True)
    parser.add_argument("--consensus", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    key = json.loads(args.key.read_text(encoding="utf-8"))
    report = analyze(key["submissions"], args.reviewer_a, args.reviewer_b, args.consensus)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()

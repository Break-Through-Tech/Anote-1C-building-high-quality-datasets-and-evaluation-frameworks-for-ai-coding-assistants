"""Prepare the fixed, no-spend three-benchmark pilot schedule."""
import argparse
import json
from pathlib import Path

from .api import GENERATOR, JUDGE, cost
from .prompts import VERSION, digest, render, schedule
from .retrieve import CACHE
from .tasks import load

SELECTION = {
    "terminal-bench-2": ("regex-log", ()),
    "job-bench": ("supply_chain_managers__task1",
                 ("inventory_analysis.xlsx", "negotiation_brief.docx", "replenishment_sop_redline.docx")),
    "aa-briefcase-lite": ("w1_t2", ()),
}
LIMITS = {
    "inspect": (GENERATOR, 8, 18000, 1800),
    "produce": (GENERATOR, 12, 38000, 5500),
    "job": (JUDGE, 4, 30000, 3500),
    "aa": (JUDGE, 4, 60000, 1800),
    "pair": (JUDGE, 6, 32000, 600),
}
RESERVE = 250_000
ATTEMPTS = 1
CALIBRATION_CAP = 3_930_000
CALIBRATION_LIMITS = {
    **LIMITS,
    "produce": (GENERATOR, 12, 38000, 8000),
    "correct": (GENERATOR, 12, 60000, 8000),
}


def estimate(calibration=False):
    limits = CALIBRATION_LIMITS if calibration else LIMITS
    base = {phase: count * cost(model, inp, out)
            for phase, (model, count, inp, out) in limits.items()}
    return {"first_attempt_usd": {phase: value / 1_000_000 for phase, value in base.items()},
            "maximum_input_tokens_reserved": sum(count * inp * ATTEMPTS for _, count, inp, _ in limits.values()),
            "maximum_output_tokens": sum(count * out * ATTEMPTS for _, count, _, out in limits.values()),
            "retry_allowance_usd": sum(base.values()) * (ATTEMPTS - 1) / 1_000_000,
            "local_docker_tool_api_fees_usd": 0, "uncertain_charge_reserve_usd": RESERVE / 1_000_000,
            "worst_case_usd": (sum(base.values()) * ATTEMPTS + RESERVE) / 1_000_000}


def prepare(cache, encode):
    tasks = {}
    for benchmark, (task_id, names) in SELECTION.items():
        generation, evaluation = load(cache, benchmark, task_id, names)
        tasks[benchmark] = generation, evaluation
    planned = []
    for benchmark, condition, trial in schedule(tasks, trials=1):
        task, evaluation = tasks[benchmark]
        prompt = render(task.prompt, condition, encode)
        planned.append({"benchmark": benchmark, "revision": task.revision, "task_id": task.task_id,
                        "condition": condition, "trial": trial, "prompt_tokens": len(encode(prompt)),
                        "prompt_sha256": digest(prompt), "template_version": VERSION,
                        "input_entries": len(task.inputs), "deliverables": task.outputs,
                        "evaluator_items": len(evaluation.criteria)})
    return {
        "stage": "pilot", "status": "planning_only", "order_seed": 42, "runs": planned,
        "generation_model": GENERATOR, "candidate_judge_model": JUDGE,
        "request_limits": LIMITS, "cost_estimate": estimate(),
    }


def main():
    import tiktoken

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=CACHE)
    args = parser.parse_args()
    # Both candidate snapshots are in the o200k model family. Pin this encoding for matching.
    encode = tiktoken.get_encoding("o200k_base").encode_ordinary
    print(json.dumps(prepare(args.root, encode), indent=2))


if __name__ == "__main__":
    main()

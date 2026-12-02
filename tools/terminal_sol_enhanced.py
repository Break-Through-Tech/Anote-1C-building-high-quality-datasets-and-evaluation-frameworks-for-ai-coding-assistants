"""Run the two explicitly launched phases of the exploratory Sol prompt extension."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3

from research.ledger import Ledger
from research.prompts import FILLER, digest, render
from research.run_pilot import atomic_json
from tools import terminal_sol_controls as controls

pair = controls.pair
ROOT = Path(".experiment-runs/terminal-sol-enhanced")
TASKS = ("constraints-scheduling", "raman-fitting", "cancel-async-tasks", "gcode-to-text", "sparql-university")
CONDITIONS = ("structured", "enhanced", "enhanced_length_matched")
BOUND = 3 * 24 * pair.CALL_BOUND
ENHANCED = """Role: Work as an expert professional.

Context: Use the original task and available materials as the authoritative sources. Identify the objective, required deliverables, relevant inputs and success criteria. Distinguish mandatory requirements from preferences and resolve consequential uncertainties through focused inspection.

Constraints: Preserve input integrity and follow all stated requirements. Work within the available tools and action budget. Avoid unsupported assumptions, unnecessary repeated inspections and unrelated changes.

Steps:

1. Identify the mandatory requirements, dependencies and potential sources of error.
2. Inspect the relevant inputs and choose an efficient approach appropriate to the task.
3. Produce a working solution early enough to allow verification and correction.
4. Validate the solution against the original requirements. Check correctness, completeness, consistency and relevant boundary cases or invariants.
5. If a check fails, diagnose the cause using observed evidence, make a targeted correction and verify the affected behavior.
6. Monitor remaining actions and prioritize completing, validating and submitting mandatory deliverables over optional improvements.

Output format: Produce all requested deliverables using the specified names, formats and locations. Before submission, confirm that the required outputs exist and satisfy the original task requirements."""
FILLER_WORDS = (FILLER * 48).split()


def order(index):
    offset = index % len(CONDITIONS)
    return CONDITIONS[offset:] + CONDITIONS[:offset]


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def checked_task(task_id):
    task, image, original, available = pair.preflight(task_id, BOUND)
    actions = controls.baseline_inputs(controls.ROSTER.index(task_id), task, original)
    if actions != 24:
        raise ValueError(f"{task_id} differs from the approved 24-action protocol")
    prior = sum(pair.commitments(p) for root in (controls.ROOT, ROOT) for p in root.glob("*/ledger.sqlite"))
    if available - prior < BOUND:
        raise ValueError("Insufficient budget for the next complete three-condition block")
    return task, image, original, available - prior


def prompt_set(task, original, counter):
    enhanced = ENHANCED + "\n\n" + original
    counts = []

    def count(prompt):
        request, _ = pair.payload(prompt, [], pair.terminal.TASKS[task.name], actions=24)
        tokens = counter(request)
        counts.append({"prompt_sha256": digest(prompt), "first_request_input_tokens": tokens})
        return tokens

    length, target = controls.match(original, count, reference=enhanced, words=FILLER_WORDS)
    prompts = dict(structured=render(original, "structured"), enhanced=enhanced, enhanced_length_matched=length)
    return prompts, target, counts


def run_block(index, task, image, original, key):
    folder = ROOT / task.name
    if folder.exists():
        raise ValueError(f"{task.name} already has evidence. Review it before proceeding.")
    prompts, target, counts = prompt_set(task, original, lambda body: controls.count_input(body, key))
    folder.mkdir()
    atomic_json(folder / "manifest.json", {
        "cohort": "post-hoc exploratory enhanced prompting", "task": task.name, "model": pair.MODEL,
        "effort": "low", "revision": pair.terminal.TERMINAL_REV, "image": image, "condition_order": order(index),
        "actions": 24, "input_cap": pair.INPUT, "output_cap": pair.OUTPUT_TOKENS,
        "timeout_seconds": pair.task_timeout(task), "enhanced_prefix_sha256": digest(ENHANCED),
        "prompt_hashes": {c: digest(p) for c, p in prompts.items()},
        "matched_initial_input_tokens": target, "token_count_log": counts, "reservation_microdollars": BOUND,
    })
    ledger = Ledger(folder / "ledger.sqlite", BOUND, 0)
    rows = []
    for condition in order(index):
        destination = folder / condition
        destination.mkdir()
        row = pair.trial(destination, prompts[condition], task, image, ledger, condition, key, controls.urlopen)
        trace_path = destination / "trace.json"
        trace = load(trace_path) if trace_path.is_file() else []
        row["action_slots_used"] = sum("usage" in entry for entry in trace)
        row["tool_actions"] = sum(bool(entry.get("action")) for entry in trace)
        if condition != "structured" and (destination / "response-01.json").is_file():
            reported = load(destination / "response-01.json")["usage"]["input_tokens"]
            row["initial_input_tokens"] = reported
            if reported != target:
                row["extension_issue"] = "First generation input count differs from the frozen token match"
        rows.append(row)
        atomic_json(folder / "summary.json", rows)
        print(json.dumps(row), flush=True)
        if row["issue"] or row.get("extension_issue") or row["stop"] == "wall_clock_limit":
            raise SystemExit("Stopped at an infrastructure, token-count or time limit. Review saved evidence.")


def verify_initial_checkpoint():
    for index, task in enumerate(TASKS[:2]):
        folder = ROOT / task
        path = folder / "summary.json"
        rows = load(path) if path.is_file() else []
        if (tuple(row["condition"] for row in rows) != order(index)
                or any(row["issue"] or row.get("extension_issue") or row["stop"] == "wall_clock_limit" for row in rows)):
            raise ValueError("The initial checkpoint must contain six resolved trials before phase 2")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("initial", "remaining"), required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--approved", action="store_true")
    parser.add_argument("--confirm-no-training-sharing", action="store_true")
    args = parser.parse_args()
    tasks = tuple(enumerate(TASKS))
    selected = tasks[:2] if args.phase == "initial" else tasks[2:]
    if args.preflight:
        for index, task_id in selected:
            *_, available = checked_task(task_id)
            print(f"{task_id}: {' -> '.join(order(index))}; block reserve ${BOUND/1e6:.3f}; available ${available/1e6:.6f}")
        return
    key = os.getenv("OPENAI_API_KEY")
    if not key or not args.confirm_no_training_sharing:
        parser.error("Set OPENAI_API_KEY locally and confirm training-data sharing is disabled")
    ROOT.mkdir(exist_ok=True)
    controls.ROOT.mkdir(exist_ok=True)
    lock = controls.ROOT / "active.lock"
    with lock.open("x"):
        pass
    try:
        if args.phase == "remaining":
            verify_initial_checkpoint()
        if any((ROOT / task_id).exists() for _, task_id in selected):
            raise ValueError("This phase already has evidence. Review it before proceeding.")
        for index, task_id in selected:
            task, image, original, available = checked_task(task_id)
            print(f"{task_id}: block reserve ${BOUND/1e6:.3f}; available ${available/1e6:.6f}", flush=True)
            run_block(index, task, image, original, key)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()

"""Run the prespecified free-only Flash Lite JobBench pairs sequentially."""

import argparse
from collections import deque
import json
import os
from pathlib import Path
from time import monotonic, sleep

from tools import free_workplace as runner


TASKS = ("civil_engineers__task1",)
TURNS, OUTPUT = 40, 8000
ROOT = Path(".experiment-runs/free-workplace/gemini-3.5-flash-lite/paired-v2-40a-8k")
EASY_TASK = "computer_user_support_specialists__task1"
EASY_PIN = Path(".benchmark-cache/job-bench-easy/iowa-follow-on.json")
EASY_EXPANSION = ("online_merchants__task1", "mechanical_engineers__task2",
                  "personal_financial_advisors__task1", "statisticians__task2")
EASY_EXPANSION_PIN = EASY_PIN.with_name("expansion-four-task.json")
EASY_NEXT = ("reporters_and_correspondents__task1", "civil_engineers__task1", "statisticians__task1")
EASY_NEXT_PIN = EASY_PIN.with_name("next-follow-on.json")
EASY_REGISTERED_PIN = EASY_PIN.with_name("registered-follow-on.json")
MAIN_FOLLOW_ON = ("management_analysts__task3", "statisticians__task1")
MAIN_PIN = Path(".benchmark-cache/job-bench/main-follow-on.json")
CIVIL_TRACE = "55c17a1cb04294e11fc10a98f12c7965874d70ef57cda925e05bf17bd4165094"
STATISTICS_RAW_TRACE = "04cd38a3f6baf6a8c3855c6b4b6dd56ae89e771a19dfe521b81c3b8f44a260ae"


def reviewed_empty_checkpoint(checkpoint):
    return (
        checkpoint.parts[-3:] == ("statisticians__task1", "raw", "attempt-0001")
        and runner.file_hash(checkpoint / "trace.json") == STATISTICS_RAW_TRACE
        and not read(checkpoint / "result.json")["artifacts"]
        and not (checkpoint / "response-34.json").exists()
    )


def reviewed_scratch(checkpoint):
    if not checkpoint or checkpoint.parts[-3:] != ("civil_engineers__task1", "structured", "attempt-0001"):
        return None
    if runner.file_hash(checkpoint / "trace.json") != CIVIL_TRACE:
        return None

    def restore(container):
        script = (
            "from pathlib import Path; from pypdf import PdfReader; "
            "pdf=PdfReader('/inputs/public_search/WSDOT_Bid_Tabulation_24Z011.pdf'); "
            "Path('/work/wsdot_bids.txt').write_text('\\n---PAGE---\\n'.join(p.extract_text() for p in pdf.pages), "
            "encoding='utf-8')"
        )
        runner.docker("exec", container, "python3", "-c", script, timeout=50)

    return restore


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pending(output, assigned, conditions=("raw", "structured")):
    jobs = []
    for index, task in enumerate(assigned):
        order = conditions if index % 2 == 0 else conditions[::-1]
        for condition in order:
            base = output / task / condition
            attempts = sorted(base.glob("attempt-*"))
            prior = None
            used = 0
            if attempts:
                latest = attempts[-1]
                if not (latest / "result.json").is_file():
                    raise ValueError(f"Unfinished checkpoint requires review: {latest}")
                row = read(latest / "result.json")
                if not row["interruption"]:
                    continue
                steps = read(latest / "trace.json") if (latest / "trace.json").is_file() else []
                written = {step["file"] for step in steps if step["status"] == "write"}
                restorable = (
                    all(step["status"] in {"read", "write", "invalid_action", "incomplete",
                                          "length", "missing_outputs", "write_error"}
                        and "exit" not in step for step in steps)
                    and written == set(row["artifacts"])
                )
                reviewed_reset = (row["interruption"].startswith("[WinError 10054]")
                                  and reviewed_empty_checkpoint(latest))
                if (not reviewed_reset and (row["interruption"] not in ("Gemini HTTP 503", "Gemini HTTP 429")
                                            or not (restorable or reviewed_scratch(latest)))):
                    raise ValueError(f"Checkpoint requires review before resuming: {latest}")
                prior, used = latest, len(steps)
                if used == 0:
                    # There is no model or workspace state to restore.
                    prior = None
            jobs.append((task, condition, base / f"attempt-{len(attempts) + 1:04}", prior, TURNS - used))
    return jobs


def easy_tasks(order=(EASY_TASK,), pin_path=EASY_PIN):
    from pyarrow.parquet import read_table
    from research.tasks import Evaluation, Generation

    root = Path(".benchmark-cache/job-bench-easy")
    pin = read(pin_path)
    rows = {row["task_id"]: row for row in read_table(root / "easy.parquet").to_pylist()}
    tasks = {}
    for key in order:
        row = rows[key]
        files = {Path(name).name: root / name for name in row["reference_files"]}
        occupation, task = key.split("__")
        rubrics = read(root / "dataset_easy" / occupation / task / "RUBRICS.json")
        if rubrics != json.loads(row["rubric_json"]):
            raise ValueError("Easy rubric differs from the official parquet")
        criteria = tuple({"id": f"{i}.{j}", "item": i, "weight": item["weight"], "criterion": rule}
                         for i, item in enumerate(rubrics["rubrics"], 1)
                         for j, rule in enumerate(item["criterion"], 1))
        outputs = pin["outputs"][key] if isinstance(pin["outputs"], dict) else pin["outputs"]
        generation = Generation("job-bench-easy", key, pin["revision"], row["prompt"], tuple(files.values()),
                                tuple(outputs))
        tasks[key] = generation, Evaluation(criteria), files, None
    expected = {**pin["snapshot"], "tasks": {key: pin["snapshot"]["tasks"][key] for key in order}}
    if runner.snapshot(tasks) != expected:
        raise ValueError("Easy prompt, inputs, rubric, or image differ from the reviewed snapshot")
    return tasks, expected


def main_follow_on_tasks():
    from research.tasks import load

    cache = MAIN_PIN.parent.parent
    pin = read(MAIN_PIN)
    tasks = {}
    for tid in MAIN_FOLLOW_ON:
        spec = pin["tasks"][tid]
        generation, evaluation = load(cache, "job-bench", tid, tuple(spec["outputs"]))
        files = {path.name: path for path in generation.inputs}
        occupation, task = tid.split("__")
        sources = MAIN_PIN.parent / "dataset" / occupation / task / "files_required_to_search"
        for name in spec["public_sources"]:
            files[f"public_search/{name}"] = sources / name
        tasks[tid] = generation, evaluation, files, None
    snap = runner.snapshot(tasks)
    if snap != pin["snapshot"]:
        raise ValueError("Main follow-on prompt, inputs, rubric, or image differ from the reviewed snapshot")
    return tasks, snap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirmed-unbilled-project", action="store_true", required=True)
    parser.add_argument("--confirmed-batch-data", action="store_true", required=True,
                        help="Confirm the selected inputs are permitted under Gemini's free-tier data terms.")
    split = parser.add_mutually_exclusive_group()
    split.add_argument("--easy-follow-on", action="store_true")
    split.add_argument("--main-follow-on", action="store_true")
    split.add_argument("--easy-expansion", action="store_true")
    split.add_argument("--easy-next", action="store_true")
    split.add_argument("--easy-registered", action="store_true")
    split.add_argument("--easy-controls", action="store_true")
    split.add_argument("--easy-controls-supplementary", action="store_true")
    split.add_argument("--easy-controls-remaining", action="store_true")
    split.add_argument("--easy-enhanced", action="store_true")
    parser.add_argument("--max-control-blocks", type=int, default=0,
                        help="Stop after this many blocks in the remaining Easy controls batch; zero is unlimited.")
    parser.add_argument("--rpm", type=int, required=True)
    parser.add_argument("--remaining-rpd", type=int, required=True)
    args = parser.parse_args()
    if not 0 <= args.max_control_blocks <= 10 or (args.max_control_blocks and not args.easy_controls_remaining):
        parser.error("Use 0-10 control blocks with --easy-controls-remaining.")
    key = os.environ.get("GEMINI_API_KEY")
    if not key or not 1 <= args.rpm <= 15 or not 1 <= args.remaining_rpd <= 500:
        parser.error("Use an unbilled Gemini project and the verified account quota.")
    if args.easy_follow_on:
        tasks, snap = easy_tasks()
        run_batch(args, key, ROOT.with_name(ROOT.name + "-easy"), (EASY_TASK,), tasks, snap["tasks"],
                  snap["workplace_image"])
        return
    if args.easy_expansion:
        tasks, snap = easy_tasks(EASY_EXPANSION, EASY_EXPANSION_PIN)
        run_batch(args, key, ROOT.with_name(ROOT.name + "-easy-expansion"), EASY_EXPANSION,
                  tasks, snap["tasks"], snap["workplace_image"])
        return
    if args.easy_next:
        tasks, snap = easy_tasks(EASY_NEXT, EASY_NEXT_PIN)
        run_batch(args, key, ROOT.with_name(ROOT.name + "-easy-next"), EASY_NEXT,
                  tasks, snap["tasks"], snap["workplace_image"])
        return
    if args.easy_registered:
        order = tuple(read(EASY_REGISTERED_PIN)["order"])
        tasks, snap = easy_tasks(order, EASY_REGISTERED_PIN)
        run_batch(args, key, ROOT.with_name(ROOT.name + "-easy-registered"), order,
                  tasks, snap["tasks"], snap["workplace_image"])
        return
    if args.easy_controls:
        from tools.free_workplace_controls import run
        run(args, key)
        return
    if args.easy_controls_supplementary or args.easy_controls_remaining:
        from tools.free_workplace_controls import run_supplementary
        run_supplementary(args, key, remaining_tasks=args.easy_controls_remaining)
        return
    if args.easy_enhanced:
        from tools.free_workplace_enhanced import run
        run(args, key)
        return
    if args.main_follow_on:
        tasks, snap = main_follow_on_tasks()
        run_batch(args, key, ROOT.with_name(ROOT.name + "-main-follow-on"), MAIN_FOLLOW_ON,
                  tasks, snap["tasks"], snap["workplace_image"])
        return
    manifest = read(Path(".experiment-runs/main-sequential/manifest.json"))
    planned = {tid: manifest["snapshot"]["tasks"][tid] for tid in TASKS}
    jobs = pending(ROOT, TASKS)
    if not jobs:
        print("All prespecified trials have a resolved record.")
        return
    rows = {tid: (benchmark, tid, outputs) for benchmark, tid, outputs in runner.EXPANSION}
    from research.analysis.sequential_main import JOB_CANDIDATES
    rows.update({tid: ("job-bench", tid, names) for tid, names in JOB_CANDIDATES.items()})
    active = list(dict.fromkeys(job[0] for job in jobs))
    tasks = runner.setup(Path(".benchmark-cache").resolve(), [rows[tid] for tid in active],
                         search_assets=runner.public_search())
    pinned = runner.snapshot(tasks)
    image = manifest["snapshot"]["workplace_image"]
    if pinned["workplace_image"] != image or any(pinned["tasks"][tid] != planned[tid] for tid in active):
        raise ValueError("Batch inputs or image differ from the qualified snapshot")
    run_batch(args, key, ROOT, TASKS, tasks, planned, image)


def run_batch(args, key, root, task_order, tasks, planned, image,
              conditions=("raw", "structured"), prompts=None, *, initial_match=None):
    root.mkdir(parents=True, exist_ok=True)
    protocol = {"interface": runner.INTERFACE, "model": runner.LITE, "thinking": "minimal",
                "actions": TURNS, "output_cap": OUTPUT, "image": image,
                "task_order": list(task_order), "condition_order": "alternate raw-first and structured-first",
                "tasks": planned}
    if prompts is not None:
        from research.prompts import digest
        protocol["conditions"] = list(conditions)
        protocol["prompt_hashes"] = {tid: {c: digest(p) for c, p in group.items()}
                                     for tid, group in prompts.items()}
        protocol["condition_order"] = "alternate persona-first and length-matched-first"
    if initial_match is not None:
        protocol["condition_order"] = list(conditions)
        protocol["initial_match"] = initial_match
    lock = root / "active.lock"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        return execute_jobs(args, key, pending(root, task_order, conditions), tasks, planned, image,
                            protocol, root, task_order, conditions, prompts, initial_match)
    finally:
        lock.unlink()


def execute_jobs(args, key, jobs, tasks, planned, image, protocol, root, task_order, conditions, prompts,
                 initial_match=None):
    frozen = root / "manifest.json"
    if frozen.exists() and read(frozen) != protocol:
        raise ValueError("Batch protocol differs from its manifest")
    if not frozen.exists():
        runner.atomic_json(frozen, protocol)
    window = deque()
    remaining = args.remaining_rpd
    for tid, condition, dest, prior, required in jobs:
        # Leave enough requests to finish any still-pending condition in this pair.
        pair_required = sum(job[4] for job in jobs if job[0] == tid and not (job[2] / "result.json").exists())
        if remaining < pair_required:
            print(f"Paused before {tid}: {remaining} requests remain; {pair_required} needed for its pair.")
            break
        retries = min(2, remaining - pair_required)
        calls = []

        def respond(payload):
            nonlocal remaining, retries
            # UTF-8 bytes are a conservative input estimate for these text prompts.
            allowance = len(json.dumps(payload, ensure_ascii=False).encode("utf-8")) + OUTPUT
            if allowance > 250_000:
                raise RuntimeError("Single request exceeds the conservative free TPM envelope")
            for attempt in range(3):
                while True:
                    now = monotonic()
                    while window and now - window[0][0] >= 60:
                        window.popleft()
                    rpm_wait = 60 / args.rpm + .2 - (now - window[-1][0]) if window else 0
                    tpm_wait = (60.2 - (now - window[0][0])
                                if window and sum(tokens for _, tokens in window) + allowance > 250_000 else 0)
                    if max(rpm_wait, tpm_wait) <= 0:
                        break
                    sleep(max(rpm_wait, tpm_wait))
                remaining -= 1
                window.append((monotonic(), allowance))
                calls.append({"request": len(calls) + 1, "attempt": attempt + 1, "status": "sent"})
                runner.atomic_json(dest / "provider-attempts.json", calls)
                try:
                    value = runner.send("interactions", payload, key)
                except RuntimeError as exc:
                    calls[-1]["status"] = str(exc)
                    runner.atomic_json(dest / "provider-attempts.json", calls)
                    if str(exc) != "Gemini HTTP 503" or attempt == 2 or not retries:
                        raise
                    retries -= 1
                    sleep(15 * 2**attempt)
                else:
                    calls[-1]["status"] = "response"
                    runner.atomic_json(dest / "provider-attempts.json", calls)
                    if initial_match and prior is None and sum(c["status"] == "response" for c in calls) == 1:
                        observed = value[0].get("usage", {}).get("total_input_tokens")
                        runner.atomic_json(dest / "initial-token-verification.json",
                                           {"expected": initial_match, "observed": observed})
                        if observed != initial_match:
                            runner.atomic_json(dest / "token-mismatch-response.json", value[0])
                            raise RuntimeError("Initial Interactions token count differs from the verified match")
                    return value

        task, _, files, _ = tasks[tid]
        row = runner.trial(task, files, planned[tid]["inputs"], image, dest, respond, condition,
                           runner.LITE, prior, turns=TURNS, output_cap=OUTPUT,
                           restore_scratch=reviewed_scratch(prior),
                           prompt_override=prompts[tid][condition] if prompts is not None else None)
        progress = {}
        for item in task_order:
            for label in conditions:
                records = sorted((root / item / label).glob("attempt-*/result.json"))
                if records:
                    progress.setdefault(item, {})[label] = read(records[-1])
        runner.atomic_json(root / "progress.json", progress)
        print(json.dumps({"task": tid, "condition": condition, "completion": row["completion"],
                          "interruption": row["interruption"], "requests_remaining": remaining}), flush=True)
        if row["interruption"]:
            raise SystemExit(1)
    return remaining


if __name__ == "__main__":
    main()

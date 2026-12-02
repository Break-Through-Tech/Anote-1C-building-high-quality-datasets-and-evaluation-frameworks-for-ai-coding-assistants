"""Run the prespecified Gemini Easy controls after exact token matching."""

import json
from argparse import Namespace
from pathlib import Path
from time import sleep

from research.prompts import FILLER, digest, render
from tools import free_workplace_batch as batch

TASKS = ("personal_financial_advisors__task1", "statisticians__task2")
CONDITIONS = ("persona", "length_matched")
SUPPLEMENTARY = (
    ("reporters_and_correspondents__task1", batch.EASY_NEXT_PIN, "-easy-next"),
    ("data_entry_keyers__task2", batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("online_merchants__task2", batch.EASY_REGISTERED_PIN, "-easy-registered"),
)
REMAINING = (
    ("computer_user_support_specialists__task1", batch.EASY_PIN, "-easy"),
    ("customer_service_representatives__task2", batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("civil_engineers__task1", batch.EASY_NEXT_PIN, "-easy-next"),
    ("mechanical_engineers__task2", batch.EASY_EXPANSION_PIN, "-easy-expansion"),
    ("secretaries_and_administrative_assistants_except_legal_medical_and_executive__task2",
     batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("online_merchants__task1", batch.EASY_EXPANSION_PIN, "-easy-expansion"),
    ("mechanical_engineers__task3", batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("online_merchants__task3", batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("mechanical_engineers__task1", batch.EASY_REGISTERED_PIN, "-easy-registered"),
    ("statisticians__task1", batch.EASY_NEXT_PIN, "-easy-next"),
)
MAX_COUNT_CALLS = 1 + len((FILLER * 12).split()).bit_length()


def match(original, count, *, reference=None, words=None):
    target = count(render(original, "structured") if reference is None else reference)
    if words is None:
        words = (FILLER * 12).split()
    lo, hi = 1, len(words)
    while lo <= hi:
        mid = (lo + hi) // 2
        prompt = " ".join(words[:mid]) + "\n\n" + original
        tokens = count(prompt)
        if tokens == target:
            return prompt, target
        if tokens < target:
            lo = mid + 1
        else:
            hi = mid - 1
    raise ValueError("No exact Gemini token match found; no control trials were launched")


def count_log(root, tid, original):
    path = root / f"{tid}-token-counts.json"
    legacy = path.with_suffix(".tmp")
    candidates = [p for p in (path, legacy, *root.glob(f".{path.name}.*.tmp")) if p.is_file()]
    records = sorted((batch.read(p) for p in candidates), key=len)
    log = records[-1] if records else []
    if any(rows != log[:len(rows)] for rows in records):
        raise ValueError(f"Conflicting saved token-count records for {tid}")
    allowed = {digest(render(original, "structured"))}
    words = (FILLER * 12).split()
    allowed.update(digest(" ".join(words[:n]) + "\n\n" + original) for n in range(1, len(words) + 1))
    if (len(log) > MAX_COUNT_CALLS or len({row["sha256"] for row in log}) != len(log)
            or any(row["sha256"] not in allowed or type(row["tokens"]) is not int
                   or not 0 < row["tokens"] <= 250_000 for row in log)
            or (log and log[0]["sha256"] != digest(render(original, "structured")))):
        raise ValueError(f"Invalid saved token-count records for {tid}")
    return path, log


def record_match(root, tid, original, key):
    path, log = count_log(root, tid, original)
    cached = {row["sha256"]: row["tokens"] for row in log}
    calls = 0

    def count(prompt):
        nonlocal calls
        hashed = digest(prompt)
        if hashed in cached:
            return cached[hashed]
        payload = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        calls += 1
        result, _ = batch.runner.send(f"models/{batch.runner.LITE}:countTokens", payload, key)
        tokens = result["totalTokens"]
        log.append({"sha256": hashed, "tokens": tokens})
        batch.runner.atomic_json(path, log)
        sleep(.25)
        return tokens

    text, tokens = match(original, count)
    if log != (batch.read(path) if path.is_file() else []):
        batch.runner.atomic_json(path, log)
    return {"prompt": text, "matching_tokens": tokens}, calls


def run(args, key):
    tasks, snap = batch.easy_tasks(TASKS, batch.EASY_EXPANSION_PIN)
    baseline = batch.ROOT.with_name(batch.ROOT.name + "-easy-expansion")
    for tid, (task, _, _, _) in tasks.items():
        prior = sorted((baseline / tid / "structured").glob("attempt-*/result.json"))
        if not prior or batch.read(prior[-1]).get("prompt_sha256") != digest(render(task.prompt, "structured")):
            raise ValueError(f"Structured baseline prompt does not match the pinned control task: {tid}")
    root = batch.ROOT.with_name(batch.ROOT.name + "-easy-controls")
    root.mkdir(parents=True, exist_ok=True)
    match_file = root / "token-matches.json"
    batch_jobs = batch.pending(root, TASKS, CONDITIONS)
    if not batch_jobs:
        print("All prespecified Easy controls already have resolved records.")
        return
    first_pair = sum(job[4] for job in batch_jobs if job[0] == batch_jobs[0][0])
    if args.remaining_rpd < first_pair:
        raise ValueError(f"Verify at least {first_pair} remaining inference requests for the next control pair")
    if match_file.is_file():
        matched = batch.read(match_file)
    else:
        matched = {}
        for tid, (task, _, _, _) in tasks.items():
            matched[tid], _ = record_match(root, tid, task.prompt, key)
        batch.runner.atomic_json(match_file, matched)
    prompts = {tid: {"persona": render(task.prompt, "persona"),
                     "length_matched": matched[tid]["prompt"]}
               for tid, (task, _, _, _) in tasks.items()}
    batch.run_batch(args, key, root, TASKS, tasks, snap["tasks"], snap["workplace_image"], CONDITIONS, prompts)


def run_supplementary(args, key, *, remaining_tasks=False):
    roster = REMAINING if remaining_tasks else SUPPLEMENTARY
    suffix = "-easy-controls-remaining" if remaining_tasks else "-easy-controls-supplementary"
    root = batch.ROOT.with_name(batch.ROOT.name + suffix)
    root.mkdir(parents=True, exist_ok=True)
    lock = root / "active.lock"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        remaining = args.remaining_rpd
        completed_blocks = 0
        max_blocks = args.max_control_blocks if remaining_tasks else 0
        for index, (tid, pin, suffix) in enumerate(roster):
            folder = root / f"{index + 1:02d}"
            conditions = CONDITIONS if index % 2 == 0 else CONDITIONS[::-1]
            jobs = batch.pending(folder, (tid,), conditions)
            if not jobs:
                continue
            match_file = folder / "token-matches.json"
            required = sum(job[4] + 2 for job in jobs)
            if not match_file.is_file():
                required += MAX_COUNT_CALLS
            if remaining < required:
                print(f"Paused before {tid}: {remaining} budgeted calls remain; {required} needed.", flush=True)
                return
            tasks, snap = batch.easy_tasks((tid,), pin)
            task = tasks[tid][0]
            baseline = batch.ROOT.with_name(batch.ROOT.name + suffix)
            manifest = batch.read(baseline / "manifest.json")
            if (manifest["tasks"][tid] != snap["tasks"][tid] or manifest["image"] != snap["workplace_image"]
                    or (manifest["interface"], manifest["model"], manifest["thinking"],
                        manifest["actions"], manifest["output_cap"]) !=
                    (batch.runner.INTERFACE, batch.runner.LITE, "minimal", batch.TURNS, batch.OUTPUT)):
                raise ValueError(f"Pinned baseline protocol differs for {tid}")
            for condition in ("raw", "structured"):
                prior = sorted((baseline / tid / condition).glob("attempt-*/result.json"))
                if not prior:
                    raise ValueError(f"Missing {condition} baseline for {tid}")
                row = batch.read(prior[-1])
                if row["interruption"] or row["prompt_sha256"] != digest(render(task.prompt, condition)):
                    raise ValueError(f"Unresolved or mismatched {condition} baseline for {tid}")
            folder.mkdir(exist_ok=True)
            if match_file.is_file():
                matched = batch.read(match_file)
            else:
                matched, calls = record_match(folder, tid, task.prompt, key)
                remaining -= calls  # Conservative even when countTokens has a separate quota.
                batch.runner.atomic_json(match_file, matched)
            counts = {entry["sha256"]: entry["tokens"]
                      for entry in batch.read(folder / f"{tid}-token-counts.json")}
            text = matched["prompt"]
            filler, separator, original = text.partition("\n\n")
            words = (FILLER * 12).split()
            if (not separator or original != task.prompt or not filler
                    or filler != " ".join(words[:len(filler.split())])
                    or counts.get(digest(text)) != matched["matching_tokens"]
                    or counts.get(digest(render(task.prompt, "structured"))) != matched["matching_tokens"]):
                raise ValueError(f"Saved exact token match differs for {tid}")
            prompts = {tid: {"persona": render(task.prompt, "persona"), "length_matched": text}}
            block_args = Namespace(**{**vars(args), "remaining_rpd": remaining})
            remaining = batch.run_batch(block_args, key, folder, (tid,), tasks, snap["tasks"],
                                        snap["workplace_image"], conditions, prompts)
            completed_blocks += 1
            if completed_blocks == max_blocks and index + 1 < len(roster):
                print(f"Stopped after {completed_blocks} complete control blocks. "
                      f"Budgeted calls remaining: {remaining}.", flush=True)
                return
        print(f"All supplementary control blocks are resolved. Budgeted calls remaining: {remaining}.", flush=True)
    finally:
        lock.unlink()

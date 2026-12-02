"""Separate exploratory JobBench Easy extension on the five matched tasks."""
from argparse import Namespace
import json
from time import sleep

from research.prompts import FILLER, digest, render
from tools import free_workplace_batch as batch, free_workplace_controls as controls
from tools.terminal_sol_enhanced import ENHANCED

ROSTER = tuple((tid, batch.EASY_EXPANSION_PIN, "-easy-expansion") for tid in controls.TASKS) + controls.SUPPLEMENTARY
CONDITIONS = ("enhanced", "enhanced_length_matched")
WORDS = (FILLER * 48).split()
COUNT_BOUND = 1 + len(WORDS).bit_length()


def baseline(tid, pin, suffix):
    tasks, snap = batch.easy_tasks((tid,), pin)
    task = tasks[tid][0]
    folder = batch.ROOT.with_name(batch.ROOT.name + suffix)
    manifest = batch.read(folder / "manifest.json")
    if (manifest["tasks"][tid] != snap["tasks"][tid] or manifest["image"] != snap["workplace_image"]
            or (manifest["interface"], manifest["model"], manifest["thinking"], manifest["actions"],
                manifest["output_cap"]) != (batch.runner.INTERFACE, batch.runner.LITE, "minimal", batch.TURNS, batch.OUTPUT)):
        raise ValueError(f"Historical baseline settings differ for {tid}")
    history = sorted((folder / tid / "structured").glob("attempt-*/result.json"))
    row = batch.read(history[-1])
    if row["interruption"] or row["prompt_sha256"] != digest(render(task.prompt, "structured")):
        raise ValueError(f"Unresolved or mismatched historical structured baseline for {tid}")
    record = batch.read(history[0].with_name("request-01.json"))
    messages = record["messages"]
    if ([entry["role"] for entry in messages] != ["system", "user", "user"]
            or messages[1]["content"] != render(task.prompt, "structured")
            or json.loads(messages[2]["content"])["remaining_actions"] != batch.TURNS
            or json.loads(messages[2]["content"])["execution_history"]):
        raise ValueError(f"Historical first-request context differs for {tid}")
    return tasks, snap, messages


def count_body(messages, prompt):
    # Interactions joins the prompt and initial state into one user input.
    model = f"models/{batch.runner.LITE}"
    return {"generateContentRequest": {
        "model": model,
        "systemInstruction": {"parts": [{"text": messages[0]["content"]}]},
        "contents": [{"role": "user", "parts": [{"text": prompt + "\n\n" + messages[2]["content"]}]}],
    }}


def matched_prompts(folder, original, messages, key, rpm):
    enhanced = ENHANCED + "\n\n" + original
    path = folder / "token-match.json"
    calls = 0
    if path.is_file():
        data = batch.read(path)
    else:
        log = []

        def count(prompt):
            nonlocal calls
            if calls:
                sleep(60 / rpm + .2)
            calls += 1
            log.append({"prompt_sha256": digest(prompt), "status": "sent"})
            batch.runner.atomic_json(folder / "token-count-attempts.json", log)
            result, _ = batch.runner.send(f"models/{batch.runner.LITE}:countTokens", count_body(messages, prompt), key)
            tokens = result["totalTokens"]
            if type(tokens) is not int or not 0 < tokens <= 250_000:
                raise ValueError("Invalid Gemini input token count")
            log[-1].update(status="response", tokens=tokens)
            batch.runner.atomic_json(folder / "token-count-attempts.json", log)
            return tokens

        # Preserve logs from a prior failed matching attempt for manual review.
        if (folder / "token-count-attempts.json").exists():
            raise ValueError("An earlier token-count attempt has no frozen match. Review before proceeding.")
        text, target = controls.match(original, count, reference=enhanced, words=WORDS)
        sleep(60 / rpm + .2)
        data = {"length_prompt": text, "tokens": target, "enhanced_sha256": digest(enhanced),
                "count_context_sha256": digest(json.dumps(messages, ensure_ascii=False))}
        batch.runner.atomic_json(path, data)
    text = data["length_prompt"]
    filler, separator, task = text.partition("\n\n")
    counts = {row["prompt_sha256"]: row.get("tokens")
              for row in batch.read(folder / "token-count-attempts.json")}
    if (not separator or not filler or task != original or filler != " ".join(WORDS[:len(filler.split())])
            or data["enhanced_sha256"] != digest(enhanced)
            or data["count_context_sha256"] != digest(json.dumps(messages, ensure_ascii=False))
            or counts.get(digest(enhanced)) != data["tokens"] or counts.get(digest(text)) != data["tokens"]):
        raise ValueError("Saved enhanced exact-token match differs from the frozen protocol")
    return dict(zip(CONDITIONS, (enhanced, text))), data["tokens"], calls


def run(args, key):
    root = batch.ROOT.with_name(batch.ROOT.name + "-easy-enhanced")
    root.mkdir(parents=True, exist_ok=True)
    lock = root / "active.lock"
    with lock.open("x"):
        pass
    try:
        remaining = args.remaining_rpd
        for index, (tid, pin, suffix) in enumerate(ROSTER):
            folder = root / f"{index + 1:02d}"
            order = CONDITIONS if index % 2 == 0 else CONDITIONS[::-1]
            jobs = batch.pending(folder, (tid,), order)
            if not jobs:
                continue
            required = sum(job[4] + 2 for job in jobs)
            if not (folder / "token-match.json").is_file():
                required += COUNT_BOUND
            if remaining < required:
                print(f"Paused before {tid}: {remaining} budgeted calls remain; {required} needed.", flush=True)
                return
            tasks, snap, messages = baseline(tid, pin, suffix)
            folder.mkdir(exist_ok=True)
            prompts, tokens, calls = matched_prompts(folder, tasks[tid][0].prompt, messages, key, args.rpm)
            block_args = Namespace(**{**vars(args), "remaining_rpd": remaining - calls})
            remaining = batch.run_batch(block_args, key, folder, (tid,), tasks, snap["tasks"],
                                        snap["workplace_image"], order, {tid: prompts}, initial_match=tokens)
            sleep(60 / args.rpm + .2)
        print(f"All enhanced blocks are resolved. Budgeted calls remaining: {remaining}.", flush=True)
    finally:
        lock.unlink()

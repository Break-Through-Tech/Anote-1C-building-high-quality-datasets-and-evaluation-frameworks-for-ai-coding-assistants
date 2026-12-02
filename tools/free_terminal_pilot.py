"""Run the isolated Flash Lite TerminalBench pilot with a free-only project."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from unittest.mock import patch

from research import reasoning_diagnostic as diagnostic
from research.analysis.gemini_probe import generation_payload, normalize, send
from research.prompts import digest, render
from research.run_pilot import atomic_json, file_hash
from research.tasks import load
from research.terminal_offline import check_revision, task_image
from tools.free_workplace import LITE

TASK = "log-summary-date-ranges"
LIMITS = diagnostic.TERMINAL["terminal"]
ROOT = Path(".experiment-runs/free-terminal-pilot/flash-lite")
IMAGE = "sha256:cbeb6ba905c2fec294f16cd5e16e3ea7f2e04d38ac2484d51a11de262aa7dc51"


def run(root, respond, quota=12, resume=False, wait=sleep):
    cache = Path(".benchmark-cache")
    task, _ = load(cache, "terminal-bench-2", TASK)
    path = check_revision(cache / "terminal-bench-2") / TASK
    image = task_image(path)
    prompts = {condition: render(task.prompt, condition) for condition in ("raw", "structured")}
    hashes = {condition: digest(text) for condition, text in prompts.items()}
    if image != IMAGE or hashes != {
        "raw": "d43bec1c9c66bc96037c93e1192909bfdf53a2927e54d9f3c88e5ce2499c0e98",
        "structured": "39ff3db54d14c09fdad332b7bb4453554ef35fe876fdc3f2e9efe3ff6ed75d58",
    }:
        raise ValueError("Terminal pilot inputs differ from the frozen pilot")
    root.mkdir(parents=True, exist_ok=True)
    with (root / "active.lock").open("x", encoding="utf-8"):
        pass
    try:
        manifest = {"task": TASK, "image": image, "limits": list(LIMITS), "model": LITE,
                    "thinking": "minimal", "conditions": list(prompts), "prompt_hashes": hashes}
        pin = root / "manifest.json"
        if pin.exists() and json.loads(pin.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Terminal pilot manifest changed")
        if not pin.exists():
            atomic_json(pin, manifest)
        jobs = []
        for condition, prompt in prompts.items():
            folder = root / condition
            checkpoint = None
            if folder.exists():
                result = folder / "result.json"
                if result.is_file() and json.loads(result.read_text(encoding="utf-8"))["completion"] is not None:
                    continue
                if not resume or condition != "raw":
                    raise ValueError("Unresolved Terminal pilot checkpoint requires review")
                checkpoint = folder
                if (not result.is_file() or json.loads(result.read_text(encoding="utf-8")).get("interruption") != "Gemini HTTP 503"
                        or (checkpoint / "response-05.json").exists()
                        or file_hash(checkpoint / "response-04.json") != "a19d01451e368a642deb240c1250f9a51b866ada86088e0bfcd5f38b4ccf6d43"
                        or file_hash(checkpoint / "request-05.json") != "4297bd0341c6cad7e9c9b3bbf0253bce84bfa55ee96aabc06d182b1d44c902c1"):
                    raise ValueError("Terminal checkpoint differs from the reviewed interruption")
                folder = root / "raw-resume-1"
                if folder.exists():
                    saved = folder / "result.json"
                    if saved.is_file() and json.loads(saved.read_text(encoding="utf-8"))["completion"] is not None:
                        continue
                    raise ValueError("Unresolved Terminal continuation requires review")
            jobs.append((condition, prompt, folder, checkpoint))
        required = sum(LIMITS[0] - (4 if old else 0) for _, _, _, old in jobs)
        if quota < required:
            raise ValueError(f"Confirm at least {required} remaining free requests")
        retry_credit = quota - required
        for condition, prompt, folder, checkpoint in jobs:
            folder.mkdir()
            request_number = 0
            attempts, retry_count = [], 0
            workspace_name = None
            original_workspace, original_observe = diagnostic.workspace, diagnostic.observe
            if checkpoint:
                saved_request = json.loads((checkpoint / "request-05.json").read_text(encoding="utf-8"))
                saved_trace = json.loads(saved_request["input"].rsplit("\n\n", 1)[-1])

            @contextmanager
            def workspace(image_id):
                nonlocal workspace_name
                with original_workspace(image_id) as name:
                    workspace_name = name
                    yield name

            def observe(name, command):
                if checkpoint and request_number <= len(saved_trace):
                    evidence = saved_trace[request_number - 1]
                    if command[:420] != evidence["command"]:
                        raise ValueError("Saved Terminal action differs from its trace")
                    if request_number < len(saved_trace):
                        return {k: v for k, v in evidence.items() if k != "command"}
                    actual = original_observe(name, command)
                    if any(actual[k] != evidence[k] for k in ("exit", "stdout", "stderr")):
                        raise ValueError("Deterministic Terminal output reconstruction failed")
                    return actual
                return original_observe(name, command)

            def generate(_ledger, _key, model, messages, allowance, **_kwargs):
                nonlocal request_number, retry_credit, retry_count
                request_number += 1
                payload = generation_payload(model, messages, allowance)
                payload["response_format"] = {"type": "text", "mime_type": "application/json",
                    "schema": {"type": "object", "properties": {"command": {"type": "string"},
                               "submit": {"type": "boolean"}}, "additionalProperties": False}}
                if checkpoint and request_number <= 4:
                    old = json.loads((checkpoint / f"request-{request_number:02}.json").read_text(encoding="utf-8"))
                    if old != payload:
                        raise ValueError("Terminal checkpoint prompt drift")
                    response = json.loads((checkpoint / f"response-{request_number:02}.json").read_text(encoding="utf-8"))
                    return normalize(response, allowance)
                if checkpoint and request_number == 5 and payload != saved_request:
                    raise ValueError("Terminal continuation differs from interrupted request")
                atomic_json(folder / f"request-{request_number:02}.json", payload)
                for attempt in range(3):
                    attempts.append({"turn": request_number, "attempt": attempt + 1, "status": "sent"})
                    atomic_json(folder / "provider-attempts.json", attempts)
                    try:
                        response, _ = respond(payload)
                    except (OSError, RuntimeError) as exc:
                        attempts[-1]["status"] = str(exc)
                        atomic_json(folder / "provider-attempts.json", attempts)
                        if str(exc) != "Gemini HTTP 503" or not retry_credit or retry_count >= 2:
                            trace = json.loads(messages[-1]["content"])
                            atomic_json(folder / "trace.json", trace)
                            blob = diagnostic.read_artifact(workspace_name, TASK)
                            if blob:
                                (folder / "artifacts").mkdir(exist_ok=True)
                                (folder / "artifacts/summary.csv").write_bytes(blob)
                            raise
                        retry_count += 1
                        retry_credit -= 1
                        wait(15 * 2**attempt)
                    else:
                        attempts[-1]["status"] = "response"
                        atomic_json(folder / "provider-attempts.json", attempts)
                        break
                atomic_json(folder / f"response-{request_number:02}.json", response)
                return normalize(response, allowance)

            try:
                with (patch.object(diagnostic, "request", generate), patch.object(diagnostic, "usage_cost", return_value=0),
                      patch.object(diagnostic, "workspace", workspace), patch.object(diagnostic, "observe", observe)):
                    row = diagnostic.run_trial(task, prompt, "none", {}, (path, image), folder, None, None, None,
                                               stage="gemini_terminal_pilot", condition=condition, model=LITE)
            except (OSError, RuntimeError) as exc:
                atomic_json(folder / "result.json", {"completion": None, "interruption": str(exc),
                                                     "requests": len(attempts), "condition": condition})
                raise
            row.update(model=LITE, thinking="minimal", requests=len(attempts) + (5 if checkpoint else 0),
                       resumed_from=checkpoint.name if checkpoint else None)
            atomic_json(folder / "result.json", row)
            print(condition, row["completion"], request_number, flush=True)
    finally:
        (root / "active.lock").unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--confirmed-unbilled-project", action="store_true")
    mode.add_argument("--offline", action="store_true")
    parser.add_argument("--rpm", type=int, default=15)
    parser.add_argument("--remaining-rpd", type=int, default=0)
    parser.add_argument("--resume-503", action="store_true")
    args = parser.parse_args()
    if args.offline:
        def fixture(payload):
            first = payload["input"].endswith("[]")
            value = {"command": "test -d /app/logs && test ! -e /tests"} if first else {"submit": True}
            return {"status": "completed", "steps": [{"type": "model_output", "content": [
                {"type": "text", "text": json.dumps(value)}]}]}, 0

        with TemporaryDirectory() as tmp:
            run(Path(tmp), fixture)
        return
    key = os.environ.get("GEMINI_API_KEY")
    if not key or not 1 <= args.rpm <= 15 or not 1 <= args.remaining_rpd <= 500:
        parser.error("Confirm a free-only key and the remaining quota")
    last = float("-inf")

    def respond(payload):
        nonlocal last
        sleep(max(0, 60 / args.rpm + .2 - (monotonic() - last)))
        last = monotonic()
        return send("interactions", payload, key)

    run(ROOT, respond, quota=args.remaining_rpd, resume=args.resume_503)


if __name__ == "__main__":
    main()

"""Run only the persona and length-matched controls for frozen Sol TerminalBench pairs."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
from contextlib import closing
from urllib.request import Request, urlopen

from research.api import verify_model_access
from research.ledger import Ledger
from research.prompts import FILLER, digest, render
from research.run_pilot import atomic_json
from tools import terminal_sol_pair as pair

ROSTER = (pair.TASK, *pair.FOLLOW_ON, *pair.NEXT_TASKS, *pair.FINAL_TASKS)
BASELINES = ("terminal-sol-constraints-pair", *(pair.FOLLOW_ON_DIR,) * 2,
             *(pair.NEXT_DIR,) * 3, *(pair.FINAL_DIR,) * 4)
ROOT = Path(".experiment-runs/terminal-sol-controls")
WORDS = (FILLER * 12).split()
CHESS = "chess-best-move"
CHESS_CONTINUATION = "chess-best-move-continuation"


def reservation(task):
    return 2 * pair.CALL_BOUND * pair.ACTION_OVERRIDES.get(task, pair.ACTIONS)


def match(original, count, *, reference=None, words=WORDS):
    target = count(render(original, "structured") if reference is None else reference)
    low, high = 1, len(words)
    while low <= high:
        mid = (low + high) // 2
        candidate = " ".join(words[:mid]) + "\n\n" + original
        tokens = count(candidate)
        if tokens == target:
            return candidate, target
        if tokens < target:
            low = mid + 1
        else:
            high = mid - 1
    raise ValueError("No exact neutral-prefix match was verified. No generation was launched.")


def count_input(payload, key):
    fields = ("model", "input", "tools", "tool_choice", "parallel_tool_calls", "reasoning", "truncation")
    body = {k: payload[k] for k in fields}
    request = Request("https://api.openai.com/v1/responses/input_tokens",
                      data=json.dumps(body).encode(), headers={
                          "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urlopen(request, timeout=30) as response:
        data = json.load(response)
    tokens = data.get("input_tokens")
    if data.get("object") != "response.input_tokens" or type(tokens) is not int or not 0 < tokens <= pair.INPUT:
        raise ValueError("Unexpected Responses token count")
    return tokens


def baseline_inputs(index, task, original):
    root = ROOT.parent / BASELINES[index]
    folder = root if index == 0 else root / task.name
    actions = pair.ACTION_OVERRIDES.get(task.name, pair.ACTIONS)
    for condition in ("raw", "structured"):
        directory = folder / condition
        result = json.loads((directory / "result.json").read_text(encoding="utf8"))
        saved = json.loads((directory / "request-01.json").read_text(encoding="utf8"))
        expected, _ = pair.payload(render(original, condition), [], pair.terminal.TASKS[task.name], actions=actions)
        if result["issue"] is not None or saved != expected:
            raise ValueError(f"Saved baseline differs from the requested control protocol for {task.name}")
    return actions


def chess_prompts(task, image, original, actions):
    folder = ROOT / CHESS
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    result = json.loads((folder / "persona/result.json").read_text(encoding="utf8"))
    source = (folder / "ledger.sqlite").resolve().as_uri()
    with closing(sqlite3.connect(source + "?mode=ro", uri=True)) as db:
        requests = db.execute("SELECT id, actual, held, response IS NOT NULL FROM requests ORDER BY id").fetchall()
    if ((folder / "length_matched").exists() or result["completion"] is not None
            or result["issue"] != {"type": "TimeoutError", "http_status": None}
            or requests != [(f"{CHESS}/persona/{i}", actual, pair.CALL_BOUND, int(actual is not None))
                            for i, actual in enumerate((1092, 1474, 1586, None), 1)]
            or result["held_microdollars"] != 60000):
        raise ValueError("Chess evidence differs from the approved interrupted attempt")
    expected = dict(task=CHESS, model=pair.MODEL, effort="low", image=image,
                    revision=pair.terminal.TERMINAL_REV, condition_order=["persona", "length_matched"],
                    actions=actions, input_cap=pair.INPUT, output_cap=pair.OUTPUT_TOKENS,
                    timeout_seconds=pair.task_timeout(task), match_tokens=445,
                    generation_reservation_microdollars=reservation(CHESS))
    if any(manifest[k] != v for k, v in expected.items()):
        raise ValueError("Chess manifest differs from the frozen controls")
    hashes = manifest["prompt_hashes"]
    log = manifest["token_count_log"]
    if (log[0] != {"prompt_sha256": digest(render(original, "structured")), "first_request_input_tokens": 445}
            or log[-1] != {"prompt_sha256": hashes["length_matched"], "first_request_input_tokens": 445}):
        raise ValueError("Saved 445-token verification is inconsistent")
    persona = render(original, "persona")
    original_request, _ = pair.payload(persona, [], pair.terminal.TASKS[CHESS], actions=actions)
    saved_request = json.loads((folder / "persona/request-01.json").read_text(encoding="utf8"))
    if digest(persona) != hashes["persona"] or saved_request != original_request:
        raise ValueError("Replacement persona request differs from the original")
    for i in range(1, len(WORDS) + 1):
        text = " ".join(WORDS[:i]) + "\n\n" + original
        if digest(text) == hashes["length_matched"]:
            return {"persona": persona, "length_matched": text}, manifest
    raise ValueError("Could not reconstruct the exact saved length-matched prompt")


def run_chess_continuation(task, image, prompts, manifest, key):
    folder = ROOT / CHESS_CONTINUATION
    folder.mkdir()  # Exclusive: never overwrite or repeat the approved replacement.
    atomic_json(folder / "manifest.json", {
        **manifest, "original_attempt": f"../{CHESS}/persona",
        "persona_attempt": "replacement", "preserved_original_hold_microdollars": 60000,
    })
    ledger = Ledger(folder / "ledger.sqlite", reservation(CHESS), 0)
    rows = []
    for condition in manifest["condition_order"]:
        destination = folder / condition
        destination.mkdir()
        row = pair.trial(destination, prompts[condition], task, image, ledger, condition, key, urlopen)
        rows.append(row)
        atomic_json(folder / "summary.json", rows)
        print(json.dumps(row), flush=True)
        if row["issue"]:
            raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--approved-batch", action="store_true")
    parser.add_argument("--first", type=int, required=True, choices=range(1, 11))
    parser.add_argument("--blocks", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--confirm-no-training-sharing", action="store_true")
    parser.add_argument("--chess-continuation", action="store_true")
    args = parser.parse_args()
    if args.chess_continuation and (ROSTER[args.first - 1] != CHESS or args.blocks != 1):
        parser.error("Chess continuation requires --first 7 --blocks 1")
    if args.first + args.blocks - 1 > len(ROSTER):
        parser.error("Batch exceeds the frozen roster")
    selected = list(enumerate(ROSTER))[args.first - 1:args.first - 1 + args.blocks]
    cap = sum(reservation(task) for _, task in selected)
    tasks = [(index, *pair.preflight(tid, cap)) for index, tid in selected]
    for index, task, image, original, _ in tasks:
        actions = baseline_inputs(index, task, original)
        if args.chess_continuation:
            if (ROOT / CHESS_CONTINUATION).exists():
                raise ValueError("Chess continuation already has evidence. Review before proceeding.")
            prompts, chess_manifest = chess_prompts(task, image, original, actions)
    available = min(entry[-1] for entry in tasks)
    spent_controls = sum(pair.commitments(p) for p in ROOT.glob("*/ledger.sqlite"))
    if available - spent_controls < cap:
        raise ValueError("Shared budget cannot reserve the selected complete control pairs")
    print(f"Control reserve: ${cap / 1e6:.3f}; shared available: ${(available - spent_controls) / 1e6:.6f}")
    if args.preflight:
        return
    key = os.environ.get("OPENAI_API_KEY")
    if not key or not args.confirm_no_training_sharing:
        parser.error("Set OPENAI_API_KEY and confirm training-data sharing is disabled")
    ROOT.mkdir(exist_ok=True)
    lock = ROOT / "active.lock"
    with lock.open("x"):
        pass
    try:
        used = sum(pair.commitments(p) for p in ROOT.glob("*/ledger.sqlite"))
        if min(pair.preflight(t.name, cap)[-1] for _, t, *_ in tasks) - used < cap:
            raise ValueError("Budget changed before launch")
        if args.chess_continuation:
            run_chess_continuation(task, image, prompts, chess_manifest, key)
            return
        if any((ROOT / t.name).exists() for _, t, *_ in tasks):
            raise ValueError("A selected control block already has evidence. Review it before proceeding.")
        verify_model_access(models=(pair.MODEL,))
        prepared = []
        for index, task, image, original, _ in tasks:
            log = []
            actions = pair.ACTION_OVERRIDES.get(task.name, pair.ACTIONS)

            def count(text):
                payload, _ = pair.payload(text, [], pair.terminal.TASKS[task.name], actions=actions)
                n = count_input(payload, key)
                log.append({"prompt_sha256": digest(text), "first_request_input_tokens": n})
                return n

            length, tokens = match(original, count)
            prepared.append((index, task, image, original, length, tokens, log))
        for index, task, image, original, length, tokens, log in prepared:
            folder = ROOT / task.name
            folder.mkdir()
            prompts = {"persona": render(original, "persona"), "length_matched": length}
            order = list(prompts) if index % 2 == 0 else list(reversed(prompts))
            atomic_json(folder / "manifest.json", {
                "task": task.name, "model": pair.MODEL, "effort": "low", "image": image,
                "revision": pair.terminal.TERMINAL_REV, "condition_order": order,
                "actions": pair.ACTION_OVERRIDES.get(task.name, pair.ACTIONS),
                "input_cap": pair.INPUT, "output_cap": pair.OUTPUT_TOKENS,
                "timeout_seconds": pair.task_timeout(task), "match_tokens": tokens,
                "token_count_log": log, "prompt_hashes": {c: digest(p) for c, p in prompts.items()},
                "generation_reservation_microdollars": reservation(task),
            })
            ledger = Ledger(folder / "ledger.sqlite", reservation(task), 0)
            rows = []
            for condition in order:
                destination = folder / condition
                destination.mkdir()
                row = pair.trial(destination, prompts[condition], task, image, ledger, condition, key, urlopen)
                rows.append(row)
                atomic_json(folder / "summary.json", rows)
                print(json.dumps(row), flush=True)
                if row["issue"]:
                    raise SystemExit(1)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()

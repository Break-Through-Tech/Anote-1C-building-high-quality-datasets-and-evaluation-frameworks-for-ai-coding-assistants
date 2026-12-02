"""Continue unaffected reasoning cells while retaining uncertain reservations."""
from contextlib import closing
import json
from pathlib import Path
from random import Random
import sqlite3
from urllib.error import URLError
from urllib.request import urlopen

from ..api import verify_model_access
from ..automated_review import grade_diagnostic
from ..ledger import BudgetExceeded, Ledger
from ..offline_sources import supplemented_inputs
from ..pilot import RESERVE, SELECTION
from ..reasoning_diagnostic import CAP, OUTPUT, run_trial
from ..run_pilot import atomic_json, file_hash, input_files
from ..sandbox import IMAGE, docker
from ..tasks import load
from ..terminal_offline import check_revision, task_image


# This checkout adds post-run grading and verifies the judge snapshot.
# The original manifest is retained. All other original source hashes must match.
REVIEWED_DIAGNOSTIC_HASH = "0fc6c3f6072fc8a0e5f0e6135675c804d6c1139dc9617d69cb8c67e3bb6a6e5f"
ORIGINAL_DIAGNOSTIC_HASH = "a674f88a18e8dc1e33b4f46f3636f917f35abe304e5023e92c750f9f3294e8a0"
REVIEWED_GRADER_HASH = "f9019c78011800f67a1b6707350386d0fb6d1535e70c91643f1de35144134dfa"


def extended_read(call, timeout):
    parameters = json.loads(call.data)
    allowance = parameters["max_completion_tokens"]
    return urlopen(call, timeout=420 if allowance >= 5000 else 210)


def interrupted(task, effort, reason):
    return {"stage": "reasoning_diagnostic", "benchmark": task.benchmark, "task_id": task.task_id,
            "condition": "raw", "trial": 1, "reasoning_effort": effort, "completion": None,
            "infrastructure_error": True, "error": reason, "artifacts": {}, "rubric_adherence": None}


def resume():
    cache = Path(".benchmark-cache")
    manifest = json.loads((OUTPUT / "manifest.json").read_text(encoding="utf-8"))
    root = check_revision(cache / "terminal-bench-2")
    implementation = {p.name: file_hash(p) for p in Path(__file__).resolve().parents[1].glob("*.py")}
    if (implementation.get("reasoning_diagnostic.py"), implementation.get("automated_review.py")) == (
            REVIEWED_DIAGNOSTIC_HASH, REVIEWED_GRADER_HASH):
        implementation["reasoning_diagnostic.py"] = ORIGINAL_DIAGNOSTIC_HASH
        implementation.pop("automated_review.py")
    if manifest["evidence"] != "paid" or implementation != manifest["implementation"]:
        raise ValueError("Original paid diagnostic implementation changed")
    if docker("image", "inspect", "--format", "{{.Id}}", IMAGE).stdout.decode().strip() != manifest["workplace_image"]:
        raise ValueError("Original workplace image changed")
    tasks = {}
    for benchmark, (task_id, outputs) in SELECTION.items():
        task, evaluation = load(cache, benchmark, task_id, outputs)
        inputs = (supplemented_inputs(cache, task_id, cache / "aa-ocr-w1-t2")
                  if benchmark == "aa-briefcase-lite" else input_files(cache, task))
        terminal = (root / task_id, task_image(root / task_id)) if benchmark == "terminal-bench-2" else None
        expected = manifest["tasks"][benchmark]
        evaluator = file_hash(terminal[0] / "tests/test_outputs.py") if terminal else list(evaluation.criteria)
        actual = {"id": task_id, "revision": task.revision, "prompt": task.prompt,
                  "inputs": {name: file_hash(path) for name, path in inputs.items()}, "outputs": list(task.outputs),
                  "terminal_image": terminal[1] if terminal else None, "evaluator": evaluator}
        if expected != actual:
            raise ValueError("Original task inputs, prompt or evaluator changed")
        tasks[benchmark] = task, evaluation, inputs, terminal
    verify_model_access()
    with closing(sqlite3.connect(OUTPUT / "lock.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        ledger = Ledger(OUTPUT / "ledger.sqlite", CAP, RESERVE)
        with closing(sqlite3.connect(ledger.path)) as db:
            holds = {key for (key,) in db.execute("SELECT id FROM requests WHERE actual IS NULL")}
        generation_holds = {key for key in holds if key.startswith("reasoning_diagnostic/")}
        skipped = {(key.split("/")[1], key.split("/")[5]) for key in generation_holds}
        if not skipped:
            raise ValueError("Use the original launcher when no generation reservation is unresolved")
        order = [(b, e) for b in tasks for e in ("none", "medium")]
        Random(42).shuffle(order)
        rows = []
        for benchmark, effort in order:
            task, _, inputs, terminal = tasks[benchmark]
            checkpoint = f"{benchmark}/{effort}"
            folder = OUTPUT / benchmark / effort
            prior = ledger.load(checkpoint)
            if prior is None and (benchmark, effort) in skipped:
                marker = folder / "interruption.json"
                if marker.exists():
                    prior = json.loads(marker.read_text(encoding="utf-8"))
                else:
                    prior = interrupted(task, effort, "read_timeout_unresolved_transport_reservation")
                    prior["uncertain_requests"] = sorted(
                        key for key in generation_holds
                        if (key.split("/")[1], key.split("/")[5]) == (benchmark, effort)
                    )
                    folder.mkdir(parents=True, exist_ok=True)
                    atomic_json(marker, prior)
            if prior is None:
                try:
                    prior = run_trial(task, task.prompt, effort, inputs, terminal, folder, ledger, extended_read, None)
                except (TimeoutError, URLError, BudgetExceeded) as exc:
                    if isinstance(exc, BudgetExceeded) and str(exc).startswith("Provider usage exceeded"):
                        raise
                    prior = interrupted(task, effort,
                                        "budget_guard" if isinstance(exc, BudgetExceeded)
                                        else "transport_interrupted_charge_held")
                    folder.mkdir(parents=True, exist_ok=True)
                    atomic_json(folder / "interruption.json", prior)
                else:
                    atomic_json(folder / "result.json", prior)
                    ledger.checkpoint(checkpoint, prior)
            for filename, digest in prior["artifacts"].items():
                if file_hash(folder / "artifacts" / filename) != digest:
                    raise ValueError("Saved artifact hash drift")
            rows.append({**prior, "evidence": "paid"})
        atomic_json(OUTPUT / "results.json", rows)
        grading_status = "interrupted_grade_requests_preserved"
        if holds == generation_holds:
            try:
                grade_diagnostic(cache, OUTPUT, [row for row in rows if not row.get("infrastructure_error")], tasks, ledger)
                grading_status = "scored_or_marked_unscored"
            except (TimeoutError, URLError, BudgetExceeded) as exc:
                if isinstance(exc, BudgetExceeded) and str(exc).startswith("Provider usage exceeded"):
                    raise
        with closing(sqlite3.connect(ledger.path)) as db:
            actual, held = db.execute("SELECT COALESCE(SUM(actual),0),"
                                      "COALESCE(SUM(CASE WHEN actual IS NULL THEN held END),0) FROM requests").fetchone()
        summary = {"evidence": "paid", "planned_trials": len(rows),
                   "completed_records": sum(not row.get("infrastructure_error") for row in rows),
                   "grading_status": grading_status,
                   "actual_settled_api_spend_usd": actual / 1_000_000, "uncertain_charge_held_usd": held / 1_000_000}
        atomic_json(OUTPUT / "summary.json", summary)
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    resume()

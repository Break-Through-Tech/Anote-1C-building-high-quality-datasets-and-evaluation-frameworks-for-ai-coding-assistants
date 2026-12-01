"""Apply blinded generated-artifact grading after the authorized primary run."""
import argparse
from contextlib import closing
from io import BytesIO
import json
from pathlib import Path
import sqlite3
from urllib.error import URLError
from urllib.request import urlopen

from ..api import JUDGE, request, verify_model_access
from ..audit import jsonl
from ..grading import CONTROLS, compare_order, pairwise_messages
from ..ledger import Ledger, UncertainCharge
from ..run_pilot import atomic_json, file_hash
from ..tasks import load
from .main_scoring import AA, JOB, PAIR, criterion_batches, extract, grader_messages, pair_evidence, validate_binary

CAP = 7_890_000
MAIN = Path(".experiment-runs/main")


def fixture_transport(call, timeout):
    body = json.loads(json.loads(call.data)["messages"][1]["content"])
    data = ({"outcomes": [{"id": cid, "pass": None, "evidence": "Offline fixture only"}
                         for cid in body["criteria"]]} if "criteria" in body
            else {"winner": None, "evidence": "Offline fixture only"})
    return BytesIO(json.dumps({"usage": {"prompt_tokens": 2, "completion_tokens": 2},
                              "choices": [{"message": {"content": json.dumps(data)}}]}).encode())


def check_budget():
    spent = 0
    for stage in ("pilot", "calibration", "reasoning-diagnostic", "main"):
        path = MAIN.parent / stage / "ledger.sqlite"
        if path.is_file():
            with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                charge, = db.execute("SELECT COALESCE(SUM(COALESCE(actual,held)),0) FROM requests").fetchone()
                spent += charge
    if spent + CAP > 20_000_000:
        raise ValueError("Main grading would exceed the shared project ceiling")


def ask(ledger, key, messages, limits, send):
    reply = request(ledger, key, JUDGE, messages, limits[1], approved=True, input_limit=limits[0],
                    send=send, credential="fixture" if send is not urlopen else None)
    choice = reply["choices"][0]
    if choice.get("finish_reason") == "length":
        raise ValueError("Judge output truncated")
    return json.loads(choice["message"]["content"])


def grade(cache, source, dest, send, *, block_ledger=None, mock=None):
    if mock is None:
        mock = send is not urlopen
    records = jsonl(source / "main.jsonl")
    if len(records) != (4 if block_ledger else 48) or any(r["evidence"] != ("mock" if mock else "paid") for r in records):
        raise ValueError("Expected a complete authorized six-task run")
    if not mock and block_ledger is None:
        check_budget()
        verify_model_access(models=(JUDGE,))
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))["snapshot"]["tasks"]
    dest.mkdir(exist_ok=True)
    ledger = block_ledger if block_ledger else Ledger(dest / "ledger.sqlite", CAP, 0)
    tasks, artifacts, rows, pairs = {}, {}, [], []
    for row in records:
        benchmark, task_id, condition, trial = (row[k] for k in ("benchmark", "task_id", "condition", "trial"))
        if benchmark == "terminal-bench-2":
            rows.append(row)
            continue
        if task_id not in tasks:
            info = manifest[task_id]
            task, evaluation = load(cache, benchmark, task_id, info["outputs"])
            if list(evaluation.criteria) != info["verifier"] or task.prompt != info["prompt"]:
                raise ValueError("Evaluator or prompt changed")
            tasks[task_id] = task, evaluation
        task, evaluation = tasks[task_id]
        scope = f"{task_id}/{condition}/{trial}"
        content = {}
        for name, digest in row["artifacts"].items():
            path = source / scope / "artifacts" / name
            if file_hash(path) != digest:
                raise ValueError("Artifact hash drift")
            if row["details"]["files"].get(name) == "pass":
                content[name] = extract(path)
        artifacts[task_id, condition, trial] = None if row.get("infrastructure_error") else content
        directory = dest / scope
        directory.mkdir(parents=True, exist_ok=True)
        rated = []
        for i, batch in enumerate(criterion_batches(evaluation.criteria, benchmark)):
            messages, ids = grader_messages(task.prompt, batch, content, benchmark)
            atomic_json(directory / f"judge-{i}.json", messages)
            if row.get("infrastructure_error"):
                rated.extend({"id": cid, "pass": None, "evidence": "Generation interrupted"} for cid in ids)
                continue
            if not content:
                rated.extend({"id": cid, "pass": False, "evidence": "Required artifact absent"} for cid in ids)
                continue
            try:
                verdict = ask(ledger, f"binary/{scope}/{i}", messages, JOB if benchmark == "job-bench" else AA, send)
                rated.extend(validate_binary(verdict, ids)["outcomes"])
            except (ValueError, KeyError, TypeError, IndexError, TimeoutError, URLError, UncertainCharge) as exc:
                rated.extend({"id": cid, "pass": None, "evidence": "Unscored judge response",
                              "diagnostic": str(exc)} for cid in ids)
        n = sum(r["pass"] is not None for r in rated)
        p = sum(r["pass"] is True for r in rated)
        rows.append({**row, "outcomes": rated, "scored_criteria": n,
                     "observed_criterion_rate": p / n if n else None,
                     "rubric_adherence": p / n if n and n == len(rated) else None,
                     "rubric_source": ("infrastructure_interrupted" if row.get("infrastructure_error")
                                       else "blinded_api_judge" if content else "missing_artifact_default")})
    for task_id, (task, evaluation) in tasks.items():
        if task.benchmark != "aa-briefcase-lite":
            continue
        for check in (c for c in evaluation.criteria if c["scoring_type"] == "pairwise"):
            for trial in ((1,) if block_ledger else (1, 2)):
                for control in CONTROLS:
                    pos = compare_order(task_id, trial, check["check_id"], control)
                    a, b = [artifacts[task_id, pos[k], trial] for k in ("A", "B")]
                    path = f"{task_id}-{trial}-{check['check_id']}-{control}"
                    source_label = "completion_default"
                    reason = "One or both required artifacts absent"
                    if a is None or b is None:
                        source_label, winner, reason = "infrastructure_interrupted", None, "Generation interrupted"
                    elif not a or not b:
                        winner = "A" if a else "B" if b else "tie"
                    else:
                        source_label = "blinded_api_judge"
                        msgs = pairwise_messages(task.prompt, check, pair_evidence(a), pair_evidence(b))
                        msgs[0]["content"] += " Use null for winner if evidence does not support a preference or tie."
                        atomic_json(dest / f"{path}.json", msgs)
                        try:
                            response = ask(ledger, f"pair/{path}", msgs, PAIR, send)
                            winner, reason = response["winner"], response["evidence"]
                            if winner not in ("A", "B", "tie", None) or not isinstance(reason, str) or not reason.strip():
                                raise ValueError("Invalid preference or evidence")
                        except (ValueError, KeyError, TypeError, IndexError, TimeoutError, URLError, UncertainCharge) as exc:
                            winner, reason = None, str(exc)
                    outcome = ("unscored" if winner is None else "tie" if winner == "tie"
                               else "win" if pos[winner] == "structured" else "loss")
                    pairs.append({"task_id": task_id, "criterion": check["check_id"], "trial": trial,
                                  "control": control, "positions": pos, "source": source_label,
                                  "structured_outcome": outcome, "evidence": reason})
    (dest / "scored.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                     encoding="utf-8")
    atomic_json(dest / "aa-pairwise.json", pairs)
    return rows, pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mock", action="store_true")
    parser.add_argument("--paid-cap-usd", choices=("7.89",))
    args = parser.parse_args()
    if args.mock == bool(args.paid_cap_usd):
        parser.error("Choose --mock or separately approved --paid-cap-usd 7.89")
    source = MAIN.with_name("main-mock") if args.mock else MAIN
    rows, pairs = grade(Path(".benchmark-cache"), source, source / "automated-review",
                        fixture_transport if args.mock else urlopen)
    print(json.dumps({"evidence": "mock" if args.mock else "paid", "trials": len(rows), "aa_pairs": len(pairs)}))

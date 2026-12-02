"""Run a separately approved raw-versus-structured cohort."""

import argparse
from contextlib import closing
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
from urllib.request import urlopen

from research.analysis.resume_reasoning import extended_read
from research.analysis.sequential_main import ALTERNATIVES, EXPANSION, ORDER, QUALIFIED_ADDITIONS, JOB_CANDIDATES, public_search
from research.api import STUDY_GENERATOR, request
from research.ledger import Ledger
from research.main_runner import setup, snapshot
from research.prompts import digest, render, schedule
from research.reasoning_diagnostic import run_trial
from research.run_pilot import atomic_json, file_hash
from tools.amended_validation import BOUND, accounting, commitments, generate, grade, inventory

# Capability ordering, selected without using condition outcomes. Exclude previously run tasks.
POSITIONS = (8, 11, 13, 17, 21, 32, 36, 31, 33, 26,
             5, 15, 12, 34, 28, 29, 7, 16, 18, 23, 19, 30, 14, 25)
TERMINAL_BOUND = 1_008_000
WORKPLACE_BOUND = BOUND // 2
RESERVE = 250_000


def balances(runs):
    main_names = ("main-sequential", "amended-validation", "amended-validation-final")
    earlier_names = ("pilot", "calibration", "reasoning-diagnostic", "tmpjudjrxlo")
    def total(names):
        paths = (runs / name / "ledger.sqlite" for name in names)
        return sum(commitments(path) for path in paths if path.is_file())
    main = total(main_names)
    return min(18_390_000 - RESERVE - main, 20_000_000 - RESERVE - main - total(earlier_names))


def validation_passed(runs):
    path = runs / "amended-validation-final" / "summary.json"
    if not path.is_file():
        return False
    record = json.loads(path.read_text(encoding="utf-8"))
    rows = record["results"]
    complete = [row for row in rows if row["completion"] is True]
    return (record["evidence"] == "amended-validation" and len(rows) == 4
            and not record["accounting"]["held_microdollars"] and len(complete) >= 2
            and all(not row.get("infrastructure_error") and row["completion"] is not None for row in rows)
            and all(row["outcomes"] and
                    sum(o["pass"] is not None for o in row["outcomes"]) / len(row["outcomes"]) >= .75
                    for row in complete))


def export(output, records, ledger_path, paid):
    comparisons = {}
    for benchmark in sorted({row["benchmark"] for row in records}):
        cells, rubric = {}, {}
        for row in (r for r in records if r["benchmark"] == benchmark):
            cells.setdefault(row["task_id"], {})[row["condition"]] = row["completion"]
            outcomes = row.get("outcomes", [])
            if outcomes and all(o["pass"] is not None for o in outcomes):
                rubric.setdefault(row["task_id"], {})[row["condition"]] = (
                    sum(o["pass"] is True for o in outcomes) / len(outcomes))
        differences = [int(cell["structured"]) - int(cell["raw"]) for cell in cells.values()
                       if set(cell) == {"raw", "structured"} and None not in cell.values()]
        rubric_diffs = [cell["structured"] - cell["raw"] for cell in rubric.values() if len(cell) == 2]
        comparisons[benchmark] = {"pairs": len(differences), "structured_only": differences.count(1),
                                  "raw_only": differences.count(-1), "ties": differences.count(0),
                                  "difference_pp": 100 * sum(differences) / len(differences) if differences else None,
                                  "rubric_pairs": len(rubric_diffs),
                                  "rubric_difference_pp": 100 * sum(rubric_diffs) / len(rubric_diffs)
                                  if rubric_diffs else None}
    kind = "paid_amended_pair" if paid else "fixture"
    temporary = output / "trials.tmp"
    with temporary.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("evidence", "benchmark", "task", "condition", "completion", "rubric_passed",
                         "rubric_scored", "rubric_total", "runtime_sec", "failure"))
        for row in records:
            outcomes = row.get("outcomes", [])
            writer.writerow((kind, row["benchmark"], row["task_id"], row["condition"], row["completion"],
                             sum(o["pass"] is True for o in outcomes) if outcomes else None,
                             sum(o["pass"] is not None for o in outcomes) if outcomes else None,
                             len(outcomes) if outcomes else None, row.get("runtime_sec"),
                             row.get("error") or row.get("details", {}).get("submission_status")))
    temporary.replace(output / "trials.csv")
    atomic_json(output / "interim.json", {"evidence": kind, "comparisons": comparisons,
                                         "accounting": accounting(ledger_path)})


def execute(root, cap, scope, transport, *, fixture_dir=None):
    runs = root / ".experiment-runs"
    paid = fixture_dir is None
    if not paid and transport in (urlopen, extended_read):
        raise ValueError("Provide a disconnected fixture transport")
    if paid and scope == "mixed" and not validation_passed(runs):
        raise ValueError("Final workplace validation has not passed its preregistered gate")
    output = runs / f"paired-{scope}" if paid else fixture_dir
    if not paid and output.resolve().is_relative_to(runs.resolve()):
        raise ValueError("Keep fixture records outside the paid run directory")
    other = runs / ("paired-terminal" if scope == "mixed" else "paired-mixed") / "ledger.sqlite"
    if paid and other.exists():
        raise ValueError("Use one paired cohort ledger; combined scopes need separate authorization and accounting")
    original = json.loads((runs / "main-sequential/manifest.json").read_text(encoding="utf-8"))
    candidates = {entry[1]: entry for entry in ORDER + EXPANSION}
    candidates.update({tid: (benchmark, tid, JOB_CANDIDATES.get(tid, ()))
                       for benchmark, tid in QUALIFIED_ADDITIONS})
    roster = [candidates[original["order"][i - 1]] for i in POSITIONS]
    if scope == "terminal":
        roster = [entry for entry in roster if entry[0] == "terminal-bench-2"]
    tasks = setup(root / ".benchmark-cache", roster, search_assets=public_search(), alternatives=ALTERNATIVES)
    frozen = snapshot(tasks)
    if (frozen["workplace_image"] != original["snapshot"]["workplace_image"]
            or any(frozen["tasks"][tid] != original["snapshot"]["tasks"][tid] for tid in tasks)):
        raise ValueError("Selected task differs from its frozen qualification")
    manifest = {"evidence": "paid_amended_pair" if paid else "fixture", "cap": cap, "order": list(tasks),
                "conditions": ["raw", "structured"], "snapshot": frozen, "model": STUDY_GENERATOR,
                "effort": "none",
                "implementation": {p.relative_to(root).as_posix(): file_hash(p)
                                   for p in sorted([*root.joinpath("research").rglob("*.py"),
                                                    *root.joinpath("tools").glob("*.py")])}}
    output.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(output / "lock.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        marker = output / "manifest.json"
        if marker.exists() and json.loads(marker.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Paired manifest changed")
        path = output / "ledger.sqlite"
        if paid:
            existing = commitments(path) if path.exists() else 0
            if max(cap, existing) > balances(runs):
                raise ValueError("Approved paired allocation exceeds available shared funds")
        if not marker.exists():
            atomic_json(marker, manifest)
        ledger = Ledger(path, cap, 0)
        with closing(sqlite3.connect(path)) as db:
            if db.execute("SELECT 1 FROM requests WHERE actual IS NULL OR actual > held LIMIT 1").fetchone():
                raise ValueError("A reserved request requires reconciliation; no retry was sent")
        records = []
        for tid, (task, evaluation, files, terminal) in tasks.items():
            bound = TERMINAL_BOUND if terminal else WORKPLACE_BOUND
            if ledger.load(f"admitted/{tid}") is None:
                if commitments(path) + bound > cap:
                    break
                ledger.checkpoint(f"admitted/{tid}", bound)
            pair = []
            for _, condition, _ in schedule([tid], 1):
                if condition not in {"raw", "structured"}:
                    continue
                key = f"{tid}/{condition}"
                folder = output / tid / condition
                row = ledger.load(key)
                if row is None:
                    if ledger.load(f"started/{key}"):
                        raise ValueError("Interrupted workspace requires review; no work was repeated")
                    ledger.checkpoint(f"started/{key}", True)
                    folder.mkdir(parents=True, exist_ok=True)
                    prompt = render(task.prompt, condition)
                    if terminal:
                        row = run_trial(task, prompt, "none", files, terminal, folder, ledger, transport,
                                        None if paid else "fixture", stage="paired",
                                        condition=condition, trial=1, model=STUDY_GENERATOR)
                    else:
                        def send(request_id, model, messages, limits):
                            return request(ledger, request_id, model, messages, limits[1], approved=True,
                                           send=transport, input_limit=limits[0], sampling=False, json_output=True,
                                           credential=None if paid else "fixture")
                        with tempfile.TemporaryDirectory(dir=folder) as tmp:
                            inputs = Path(tmp)
                            for name, src in files.items():
                                target = inputs / name
                                target.parent.mkdir(parents=True, exist_ok=True)
                                shutil.copyfile(src, target)
                                if file_hash(target) != frozen["tasks"][tid]["inputs"][name]:
                                    raise ValueError("Input changed while staging")
                            row = generate(task, prompt, frozen["workplace_image"], inputs,
                                           inventory(inputs, budget=1800), folder, key, send)
                        row["outcomes"] = grade(task, evaluation.criteria, row, folder, key, send)
                    row.update({"task_id": tid, "benchmark": task.benchmark, "condition": condition,
                                "prompt_sha256": digest(prompt)})
                    atomic_json(folder / "result.json", row)
                    ledger.checkpoint(key, row)
                for name, value in row["artifacts"].items():
                    if file_hash(folder / "artifacts" / name) != value:
                        raise ValueError("Stored trial artifact changed")
                pair.append(row)
            records.extend(pair)
            export(output, records, path, paid)
        return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", required=True, choices=("terminal", "mixed"))
    parser.add_argument("--approved-usd", required=True)
    args = parser.parse_args()
    try:
        amount = Decimal(args.approved_usd) * 1_000_000
        if not amount.is_finite() or amount != amount.to_integral_value() or amount < TERMINAL_BOUND:
            raise ValueError()
    except (InvalidOperation, ValueError):
        parser.error("Provide a finite approved limit of at least $1.008 in USD")
    records = execute(Path.cwd().resolve(), int(amount), args.scope, extended_read)
    print(f"Saved {len(records) // 2} completed task pairs.")


if __name__ == "__main__":
    main()

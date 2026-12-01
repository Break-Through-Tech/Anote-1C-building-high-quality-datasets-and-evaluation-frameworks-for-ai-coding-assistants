"""Run blinded, evidence-limited diagnostic rubric review within the same cap."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from .api import JUDGE, cost, request, usage_cost
from .evidence import artifact_evidence
from .grading import evidence_view, grade_aa, grade_job
from .run_pilot import JOB_ITEM_FILES, atomic_json

DIAGNOSTIC_BOUNDS = {"job-bench": (30_000, 3500), "aa-briefcase-lite": (60_000, 1800)}


def grade_diagnostic(cache, output, rows, tasks, ledger):
    result = []
    blocks = ("job-bench", "aa-briefcase-lite")
    for benchmark in blocks:
        task, evaluation, _, _ = tasks[benchmark]
        block = [row for row in rows if row["benchmark"] == benchmark]
        inp, out = DIAGNOSTIC_BOUNDS[benchmark]
        with closing(sqlite3.connect(ledger.path)) as db:
            cap, reserve = db.execute("SELECT cap,reserve FROM budget").fetchone()
            spent, = db.execute("SELECT COALESCE(SUM(COALESCE(actual,held)),0) FROM requests").fetchone()
            sent = {row[0] for row in db.execute("SELECT id FROM requests")}
        pending = sum(bool(row["artifacts"]) and f"diagnostic-judge/{benchmark}/{row['reasoning_effort']}" not in sent
                      for row in block)
        grant = spent + pending * cost(JUDGE, inp, out) <= cap - reserve
        for row in block:
            effort = row["reasoning_effort"]
            key = f"diagnostic-judge/{benchmark}/{effort}"
            work = output / benchmark / effort
            if not grant and row["artifacts"]:
                result.append({"benchmark": benchmark, "effort": effort, "status": "budget_unscored"})
                continue
            calls = []
            try:
                evidence = {name: artifact_evidence(work / "artifacts" / name)
                            for name in row["artifacts"]
                            if row["details"]["files"].get(name) == "pass"}
                view = evidence_view(evidence)
                atomic_json(work / "judge-evidence.json", view)

                def judge(messages, validate, maximum):
                    response = request(ledger, key, JUDGE, messages, maximum, approved=True, input_limit=inp)
                    calls.append({"usage": response["usage"], "microdollars": usage_cost(JUDGE, response["usage"])})
                    choice = response["choices"][0]
                    if choice.get("finish_reason") == "length":
                        raise ValueError("Truncated judge response")
                    return validate(json.loads(choice["message"]["content"]))

                if benchmark == "job-bench":
                    outcomes, score, weighted = grade_job(task, evaluation.criteria, view, judge, JOB_ITEM_FILES)
                else:
                    outcomes, score = grade_aa(cache / benchmark, task, evaluation.criteria, view, judge)
                    weighted = None
                result.append({"benchmark": benchmark, "effort": effort, "status": "scored",
                               "score": score, "weighted": weighted,
                               "source": "blinded_api_judge" if calls else "missing_artifact_default",
                               "outcomes": outcomes, "calls": calls})
            except (ValueError, TypeError, KeyError, AttributeError, IndexError, OSError) as exc:
                if isinstance(exc, OSError) and calls == [] and row["artifacts"]:
                    # A failed request may have an uncertain charge. The ledger retains it.
                    with closing(sqlite3.connect(ledger.path)) as db:
                        pending_call = db.execute("SELECT actual FROM requests WHERE id=?", (key,)).fetchone()
                    if pending_call == (None,):
                        raise
                result.append({"benchmark": benchmark, "effort": effort, "status": "unscored",
                               "error": str(exc), "calls": calls})
    atomic_json(output / "automated-grading.json", result)

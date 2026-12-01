"""Qualify and exercise a six-task main roster with frozen two-repeat blocks."""
import argparse
from collections import Counter
from contextlib import closing
from dataclasses import replace
from io import BytesIO
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
from urllib.request import urlopen

from .analysis.resume_reasoning import extended_read
from .api import GENERATOR, cost, verify_model_access
from .ledger import Ledger
from .offline_sources import supplemented_inputs
from .offline_workplace import SOURCE_PROBE
from .pilot import RESERVE
from .prompts import CONDITIONS, render, schedule
from .reasoning_diagnostic import TERMINAL, WORKPLACE, run_trial
from .run_pilot import atomic_json, file_hash, input_files
from .sandbox import IMAGE, execute, local_image_id
from .scoring import verify
from .tasks import load
from .terminal_offline import (PRIVATE_VERIFIER_FILES, VERIFIER_INPUTS, VERIFIER_IMAGES,
                               check_revision, control, task_image)
from .audit import readable

CACHE = Path(".benchmark-cache")
QUALIFIED = Path(".experiment-runs/main-qualification.json")
OUTPUT = Path(".experiment-runs/main")
ROSTER = (
    ("terminal-bench-2", "log-summary-date-ranges", ()),
    ("job-bench", "purchasing_agents_except_wholesale_retail_and_farm_products__task3",
     ("compliance_audit.csv", "adjusted_bid_tabulation.xlsx", "vendor_scorecard.xlsx", "purchase_recommendation.docx")),
    ("job-bench", "secretaries_and_administrative_assistants_except_legal_medical_and_executive__task1",
     ("Heartland_Donor_Database_Q4_Reconciled.xlsx", "Volunteer_Orientation_Attendance_Dec16.xlsx",
      "Q4_Donor_Acknowledgment_Letters_Tiered.pdf")),
    ("job-bench", "social_science_research_assistants__task1",
     ("Benchmark_Reconciliation.ipynb", "Policy_Briefing_Package.docx")),
    ("job-bench", "sociology_teachers_postsecondary__task1",
     ("SOCI201_EarlyAlert_Week10.xlsx", "Holistic_Intervention_Plan.docx")),
    ("aa-briefcase-lite", "w1_t3", ()),
)
CAP = 10_390_000
GRADING_CAP = 7_890_000


def check_project_budget(output):
    committed = 0
    for stage in ("pilot", "calibration", "reasoning-diagnostic"):
        path = output.parent / stage / "ledger.sqlite"
        if path.is_file():
            with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                charge, = db.execute("SELECT COALESCE(SUM(COALESCE(actual,held)),0) FROM requests").fetchone()
                committed += charge
    if committed + CAP + GRADING_CAP > 20_000_000:
        raise ValueError("Generation and grading envelopes exceed the shared project ceiling")
    return committed

FIXTURE = """
from pathlib import Path
import json
from openpyxl import Workbook
from docx import Document
from pptx import Presentation
from reportlab.pdfgen.canvas import Canvas
import scipy
import matplotlib
for name in names:
    path = Path('/work') / name
    suffix = path.suffix
    if suffix == '.xlsx':
        wb = Workbook()
        wb.active.append(['Offline format fixture', '=1+1'])
        wb.save(path)
    elif suffix == '.docx':
        doc = Document()
        doc.add_paragraph('Offline format fixture')
        doc.save(path)
    elif suffix == '.pptx':
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[0])
        slide.shapes.title.text = 'Offline format fixture'
        deck.save(path)
    elif suffix == '.pdf':
        pdf = Canvas(str(path))
        pdf.drawString(40, 700, 'Offline format fixture')
        pdf.save()
    elif suffix == '.csv':
        path.write_text('kind,value\\\\nfixture,1\\\\n')
    elif suffix == '.ipynb':
        path.write_text(json.dumps({'nbformat': 4, 'nbformat_minor': 5, 'metadata': {}, 'cells': [
            {'id': 'fixture', 'cell_type': 'code', 'metadata': {}, 'source': ['print(1)'],
             'execution_count': None, 'outputs': []}]}))
    elif suffix == '.json':
        path.write_text(json.dumps({'fixture': True}), encoding='utf-8')
    elif suffix == '.sql':
        path.write_text('SELECT 1;', encoding='utf-8')
    elif suffix in ('.txt', '.md'):
        path.write_text('Offline format fixture', encoding='utf-8')
"""


def setup(cache, roster=ROSTER, *, search_assets=None, alternatives=None):
    root = check_revision(cache / "terminal-bench-2")
    tasks = {}
    for benchmark, task_id, names in roster:
        task, evaluation = load(cache, benchmark, task_id, names)
        if alternatives and task_id in alternatives:
            task = replace(task, output_alternatives=alternatives[task_id])
        terminal = None
        if benchmark == "aa-briefcase-lite":
            inputs = supplemented_inputs(cache, task_id, cache / f"aa-ocr-{task_id.replace('_', '-')}")
        else:
            inputs = input_files(cache, task)
        if benchmark == "terminal-bench-2":
            terminal = root / task_id, task_image(root / task_id)
        if benchmark == "job-bench":
            occupation, num = task_id.split("__")
            search = cache / benchmark / "dataset" / occupation / num / "files_required_to_search"
            if search.exists():
                approved = (search_assets or {}).get(task_id)
                if not approved:
                    raise ValueError("Main eligibility requires task-specific pinned public search assets")
                public_dir = cache / "job-public-search" / task_id
                for filename, provenance in approved.items():
                    source = public_dir / filename
                    if (Path(filename).name != filename or source.resolve() != public_dir.absolute() / filename
                            or source.is_symlink() or not source.is_file() or not readable(source)):
                        raise ValueError(f"Invalid pinned public search asset for {task_id}")
                    if source.suffix.lower() not in {".csv", ".xlsx", ".pdf", ".md"}:
                        raise ValueError(f"Unsupported public search asset format for {task_id}")
                    if (not provenance["url"].startswith("https://") or file_hash(source) != provenance["sha256"]):
                        raise ValueError(f"Public search provenance mismatch for {task_id}")
                    if f"public_search/{filename}" in inputs:
                        raise ValueError(f"Public search input collides with a starter asset for {task_id}")
                    inputs[f"public_search/{filename}"] = source
        tasks[task_id] = task, evaluation, inputs, terminal
    return tasks


def verifier_input_hashes(task):
    tests = task / "tests"
    files = []
    for name in VERIFIER_INPUTS[task.name]:
        path = tests / name
        files.extend(sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path])
    return {p.relative_to(tests).as_posix(): file_hash(p) for p in files}


def snapshot(tasks):
    return {"workplace_image": local_image_id(IMAGE),
            "tasks": {tid: {"benchmark": task.benchmark, "revision": task.revision,
                            "prompt": task.prompt, "outputs": list(task.outputs),
                            **({"output_alternatives": list(task.output_alternatives)} if task.output_alternatives else {}),
                            "inputs": {n: file_hash(p) for n, p in inputs.items()},
                            "terminal_image": terminal[1] if terminal else None,
                            "verifier": (file_hash(terminal[0] / "tests/test_outputs.py") if terminal
                                         else list(evaluation.criteria)),
                            **({"verifier_aux": {name: file_hash(terminal[0] / "tests" / name)
                                                for name in PRIVATE_VERIFIER_FILES[tid]}}
                               if tid in PRIVATE_VERIFIER_FILES else {}),
                            **({"verifier_aux": verifier_input_hashes(terminal[0])}
                               if tid in VERIFIER_INPUTS else {}),
                            **({"verifier_image": local_image_id(VERIFIER_IMAGES[tid])}
                               if tid in VERIFIER_IMAGES else {})}
                      for tid, (task, evaluation, inputs, terminal) in tasks.items()}}


def qualification_outputs(task):
    return tuple(name for name in task.outputs if name not in task.output_alternatives[1:])


def qualify(tasks, destination):
    info = snapshot(tasks)
    reports = {}
    for task_id, (task, _, inputs, terminal) in tasks.items():
        if terminal:
            reports[task_id] = control(terminal[0])
            continue
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mount = root / "inputs"
            mount.mkdir()
            for name, source in inputs.items():
                target = mount / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
            script = root / "fixture.py"
            script.write_text(
                SOURCE_PROBE + "\nassert not Path('/tests').exists() and not Path('/solution').exists()\n"
                "import os\nassert not os.getenv('OPENAI_API_KEY')\n"
                f"names = {qualification_outputs(task)!r}\n" + FIXTURE, encoding="utf-8",
            )
            outputs = root / "outputs"
            record = execute(script, mount, outputs, task.outputs)
            passed, checks = verify(outputs, task.outputs, alternatives=task.output_alternatives)
            negative, _ = verify(root / "missing", task.outputs, alternatives=task.output_alternatives)
            if record["status"] != "ok" or not passed or negative:
                raise ValueError(f"Qualification failure for {task_id}: {record} {checks}")
            probe = json.loads(record["stdout"])
            from hashlib import sha256
            expected = sha256(json.dumps(info["tasks"][task_id]["inputs"], sort_keys=True).encode()).hexdigest()
            if probe != {"count": len(inputs), "digest": expected}:
                raise ValueError(f"Sandbox input drift for {task_id}")
            reports[task_id] = {"positive": True, "no_submission_passed": False, "inputs": len(inputs),
                                "outputs": checks}
    destination.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(destination, {"snapshot": info, "controls": reports})
    return reports


def fixture_transport(tasks):
    by_prompt = {task.prompt: task for task, _, _, _ in tasks.values()}

    def send(call, timeout):
        payload = json.loads(call.data)
        system, user, *history = (m["content"] for m in payload["messages"])
        task = next(task for prompt, task in by_prompt.items() if user.endswith(prompt))
        if history:
            output = '{"submit":true}'
        elif "inspection pass" in system:
            output = "print('offline input fixture')"
        else:
            output = f"names = {qualification_outputs(task)!r}\n" + FIXTURE
        return BytesIO(json.dumps({"usage": {"prompt_tokens": 1, "completion_tokens": 1},
                                  "choices": [{"finish_reason": "stop", "message": {"content": output}}]}).encode())
    return send


def publish_review(output, rows, tasks):
    from hashlib import sha256

    public, key = {}, {}
    review = output / "human-review"
    review.mkdir(exist_ok=True)
    for row in rows:
        task, evaluation, _, terminal = tasks[row["task_id"]]
        if terminal or not row["artifacts"]:
            continue
        trial_key = f"{task.task_id}/{row['condition']}/{row['trial']}"
        alias = sha256(("main-review/42/" + trial_key).encode()).hexdigest()[:12]
        target = review / alias
        target.mkdir(exist_ok=True)
        for filename in row["artifacts"]:
            shutil.copyfile(output / trial_key / "artifacts" / filename, target / filename)
        public[alias] = {"task": task.prompt, "artifacts": sorted(row["artifacts"]),
                         "criteria": [item for item in evaluation.criteria if item.get("scoring_type") != "pairwise"]}
        key[alias] = trial_key
    atomic_json(review / "review.json", dict(sorted(public.items())))
    atomic_json(output / "review-key-private.json", key)


def run(tasks, qualification, output, encode, cap, effort, send=urlopen):
    mock = send is not urlopen
    evidence = "mock" if mock else "paid"
    frozen = snapshot(tasks)
    if frozen != qualification["snapshot"] or set(qualification["controls"]) != set(tasks):
        raise ValueError("Roster or assets differ from the offline qualification")
    maximum = RESERVE + sum(8 * sum(n * cost(GENERATOR, i, o)
                                    for n, i, o in (TERMINAL if t[-1] else WORKPLACE).values())
                            for t in tasks.values())
    if cap < maximum:
        raise ValueError(f"Main generation-only envelope requires {maximum / 1_000_000:.2f}")
    if not mock:
        if output.resolve() != OUTPUT.resolve() or cap != CAP:
            raise ValueError("Paid main run requires the canonical path and separately approved cap")
        check_project_budget(output)
        verify_model_access(models=(GENERATOR,))
    output.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(output / "lock.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        manifest = {"evidence": evidence, "snapshot": frozen, "cap": cap, "effort": effort,
                    "policy": {"terminal": TERMINAL, "workplace": WORKPLACE},
                    "implementation": {p.name: file_hash(p) for p in sorted(Path(__file__).parent.glob("*.py"))}}
        manifest = json.loads(json.dumps(manifest))
        marker = output / "manifest.json"
        if marker.exists() and json.loads(marker.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Main manifest differs from the checkpoint")
        atomic_json(marker, manifest)
        ledger = Ledger(output / "ledger.sqlite", cap, RESERVE)
        rows = []
        for task_id, condition, trial in schedule(tasks, trials=2):
            task, _, inputs, terminal = tasks[task_id]
            key = f"{task_id}/{condition}/{trial}"
            folder = output / key
            row = ledger.load(key)
            if row is None:
                row = run_trial(task, render(task.prompt, condition, encode), effort, inputs, terminal,
                                folder, ledger, send if mock else extended_read, "offline-fixture" if mock else None,
                                stage="main", condition=condition, trial=trial)
                row["evidence"] = evidence
                atomic_json(folder / "result.json", row)
                ledger.checkpoint(key, row)
            for name, digest in row["artifacts"].items():
                if file_hash(folder / "artifacts" / name) != digest:
                    raise ValueError("Saved main artifact changed")
            rows.append(row)
        publish_review(output, rows, tasks)
        pending = output / "main.tmp"
        pending.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
        pending.replace(output / "main.jsonl")
        return rows


def main():
    import tiktoken

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualify", action="store_true")
    parser.add_argument("--mock", type=Path)
    parser.add_argument("--paid-cap-usd", choices=("10.39",))
    parser.add_argument("--effort", choices=("none", "medium"))
    args = parser.parse_args()
    if sum(bool(x) for x in (args.qualify, args.mock, args.paid_cap_usd)) != 1:
        parser.error("Choose one of --qualify, --mock PATH, or separately approved --paid-cap-usd 10.39")
    if args.paid_cap_usd and not args.effort:
        parser.error("Explicitly freeze --effort before a paid main run")
    tasks = setup(CACHE)
    if args.qualify:
        print(json.dumps(qualify(tasks, QUALIFIED), indent=2))
        return
    rows = run(tasks, json.loads(QUALIFIED.read_text(encoding="utf-8")), args.mock or OUTPUT,
               tiktoken.get_encoding("o200k_base").encode_ordinary, CAP, args.effort or "none",
               fixture_transport(tasks) if args.mock else urlopen)
    print(json.dumps({"evidence": rows[0]["evidence"], "runs": len(rows),
                      "benchmarks": dict(Counter(row["benchmark"] for row in rows))}, indent=2))


if __name__ == "__main__":
    main()

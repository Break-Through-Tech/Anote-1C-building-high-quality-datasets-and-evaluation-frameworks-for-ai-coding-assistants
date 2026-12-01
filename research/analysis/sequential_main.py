"""Run one balanced task block at a time under a shared generation and grading cap."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from subprocess import SubprocessError
from urllib.error import URLError
from urllib.request import Request, urlopen

from ..api import JUDGE, STUDY_GENERATOR, cost, verify_model_access
from ..ledger import Ledger, UncertainCharge
from ..main_runner import CACHE, OUTPUT, QUALIFIED, ROSTER, check_project_budget, fixture_transport, qualify, setup, snapshot
from ..pilot import RESERVE
from ..prompts import digest, render, schedule
from ..reasoning_diagnostic import TERMINAL, WORKPLACE, run_trial
from ..run_pilot import atomic_json, file_hash
from .grade_main import fixture_transport as judge_fixture, grade
from .main_scoring import budget
from .resume_reasoning import extended_read, interrupted
from ..terminal_offline import EXPANSION_CANDIDATES, check_revision, prepare_image

CACHE = CACHE.resolve()
CAP = 18_390_000
DEST = OUTPUT.with_name("main-sequential")
EXTRA = (("job-bench", "human_resources_specialists__task1",
          ("Workforce_Planning_Report.docx", "Applicant_Screening_Results.xlsx")),)
EXTRA_CONTROLS = QUALIFIED.with_name("main-sequential-extra.json")
# Establish representation first, then finish the original six before expanding.
ORDER = (ROSTER[0], ROSTER[-1], *ROSTER[1:-1], *EXTRA)
EXPANSION = (
    ("terminal-bench-2", "constraints-scheduling", ()),
    ("job-bench", "training_and_development_specialists__task1",
     ("OSHA_Gap_Analysis_Completed.pdf", "Q2_2025_Training_Schedule.xlsx", "Q2_Evaluation_Strategy.docx",
      "Training_ROI_Analysis.xlsx", "Instructor_Risk_Matrix.xlsx")),
    ("job-bench", "management_analysts__task1",
     ("Meridian_Plant_Efficiency.xlsx", "Meridian_COPQ_Analysis.csv", "strategic_investment_memo.docx")),
    ("terminal-bench-2", "raman-fitting", ()),
    ("job-bench", "licensing_examiners_and_inspectors__task1",
     ("application_decision_workbook.xlsx", "examiner_case_report.pdf")),
    ("job-bench", "customer_service_representatives__task1",
     ("Dispute_Investigation_Workbook.xlsx", "Customer_Response_Letters.docx", "January2025_Dispute_Briefing.pdf")),
    ("terminal-bench-2", "cancel-async-tasks", ()),
    ("job-bench", "online_merchants__task1",
     ("Incident_Analysis_Report.xlsx", "Supplier_Quality_Notice.pdf", "Quality_Assessment_Memo.pdf")),
    ("job-bench", "bookkeeping_accounting_and_auditing_clerks__task2",
     ("December_2024_Month_End_Close.xlsx", "December_2024_Variance_Memo.txt")),
    ("job-bench", "technical_writers__task1",
     ("MIGRATION_GUIDE_v2.0_to_v2.2.md", "API_REFERENCE.md", "TROUBLESHOOTING_GUIDE.md", "RELEASE_NOTES_v2.2.md")),
    ("job-bench", "reporters_and_correspondents__task1", ("pitch_memo.docx", "data_analysis.xlsx", "source_log.csv")),
    ("terminal-bench-2", "multi-source-data-merger", ()),
    ("job-bench", "civil_engineers__task1", ("Miller_Creek_Culvert_Estimate.xlsx",)),
    ("job-bench", "producers__task1",
     ("rehearsal_schedule.xlsx", "budget_reconciliation.xlsx", "board_memo.docx", "contact_compliance.xlsx")),
    ("job-bench", "mechanical_engineering_technicians__task1", ("engineering_investigation.pdf",)),
    ("terminal-bench-2", "cobol-modernization", ()),
    ("job-bench", "sales_representatives_wholesale_and_manufacturing_technical_and_scientific_products__task2",
     ("Quotation_Q-2026-CS-0041_Clearwater_Springs_WTP.xlsx", "Internal_Memo_Clearwater_Product_Selection.docx")),
)
ALTERNATIVES = {"online_merchants__task1": ("Supplier_Quality_Notice.pdf", "Quality_Assessment_Memo.pdf")}
EXPANSION_CONTROLS = QUALIFIED.with_name("main-sequential-expansion.json")
SEARCH_MANIFEST = Path(__file__).resolve().parents[1] / "job_public_sources.json"
JOB_CANDIDATES = {
    "medical_and_health_services_managers__task2": (
        "Payer_Service_Profitability.csv", "Peer_Benchmark_Analysis.xlsx", "Recovery_Plan_Memo.docx",
    ),
    "medical_secretaries__task1": (
        "February_2026_Referral_Audit.xlsx", "Records_and_Clarification_Request.docx",
        "Referral_Acknowledgment_Letter.docx", "February_2026_Action_Plan.docx",
    ),
    "computer_and_information_systems_managers__task1": (
        "IT_Operations_Reconciliation_and_Cloud_Readiness_Assessment.docx",
        "Operational_Intelligence_Dashboard.xlsx", "reconciliation_flags.csv",
    ),
    "supply_chain_managers__task2": (
        "Network_Efficiency_and_Capital_Justification.xlsx", "Revised_Warehouse_SOP.docx",
    ),
    "lawyers__task1": (
        "Settlement_Evaluation_Memo.pdf", "Comparative_Regulatory_Analysis.csv", "Settlement_Counter_Proposal.txt",
    ),
    "computer_user_support_specialists__task2": (
        "Migration_Plan.docx", "Incident_Correlation_Analysis.docx", "Executive_Briefing.pptx",
    ),
    "reporters_and_correspondents__task1": ("pitch_memo.docx", "data_analysis.xlsx", "source_log.csv"),
    "mechanical_engineers__task1": (
        "thickness_calculations.csv", "design_audit.json", "design_summary_report.txt",
    ),
    "computer_and_information_research_scientists__task1": (
        "revised_feasibility_report.docx", "resource_allocation.xlsx", "workload_impact.sql", "executive_memo.md",
    ),
    "online_merchants__task2": (
        "Complaint_Triage_and_Response_Package.docx", "Integrated_Performance_Dashboard.xlsx",
        "Customer_Sentiment_and_Catalog_Alignment_Audit.pdf", "optimized_product_listings.csv",
    ),
    "mechanical_engineering_technicians__task2": (
        "Non_Conformance_Report.csv", "Integrated_Pump_Assessment.pdf",
    ),
    "training_and_development_specialists__task2": (
        "Q3_Performance_and_Q4_Readiness_Assessment.xlsx", "Kirkpatrick_Aligned_Evaluation_Redesign.docx",
        "Director_Briefing_Memo.pdf",
    ),
    "sales_representatives_wholesale_and_manufacturing_technical_and_scientific_products__task1": (
        "Compliance_Matrix_RFQ-2025-0472.csv", "NovaPetro_Competitive_Counterproposal.pptx",
        "SafeGuard_Proposal_RFQ-2025-0472_Pricing.xlsx", "Internal_Deal_Strategy_Memo.docx",
    ),
}
ISOLATED_CONTROLS = QUALIFIED.parent / "qualification-next-isolated"
# Appended after the original 22, in offline review order.
QUALIFIED_ADDITIONS = (
    ("job-bench", "medical_and_health_services_managers__task2"),
    ("job-bench", "medical_secretaries__task1"),
    ("job-bench", "computer_and_information_systems_managers__task1"),
    ("terminal-bench-2", "schemelike-metacircular-eval"),
    ("job-bench", "supply_chain_managers__task2"),
    ("job-bench", "lawyers__task1"),
    ("job-bench", "computer_user_support_specialists__task2"),
    ("job-bench", "reporters_and_correspondents__task1"),
    ("terminal-bench-2", "chess-best-move"),
    ("terminal-bench-2", "gcode-to-text"),
    ("terminal-bench-2", "bn-fit-modify"),
    ("job-bench", "mechanical_engineers__task1"),
    ("job-bench", "computer_and_information_research_scientists__task1"),
    ("terminal-bench-2", "sparql-university"),
    ("job-bench", "online_merchants__task2"),
    ("job-bench", "mechanical_engineering_technicians__task2"),
    ("job-bench", "training_and_development_specialists__task2"),
    ("job-bench", "sales_representatives_wholesale_and_manufacturing_technical_and_scientific_products__task1"),
)
REUSED_CONTROLS = {
    "reporters_and_correspondents__task1":
        QUALIFIED.parent / "qualification-job-shadow-reporters_and_correspondents__task1.json",
}


def public_search():
    return json.loads(SEARCH_MANIFEST.read_text(encoding="utf-8")) if SEARCH_MANIFEST.is_file() else {}


def stage_public_search():
    for tid, assets in public_search().items():
        if Path(tid).name != tid:
            raise ValueError("Invalid public source task identifier")
        folder = CACHE / "job-public-search" / tid
        folder.mkdir(parents=True, exist_ok=True)
        for name, pin in assets.items():
            if Path(name).name != name or not pin["url"].startswith("https://"):
                raise ValueError("Invalid pinned public source path or URL")
            path = folder / name
            if path.is_file() and file_hash(path) == pin["sha256"]:
                continue
            with urlopen(Request(pin["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
                content = response.read(pin["bytes"] + 1)
            if len(content) != pin["bytes"] or sha256(content).hexdigest() != pin["sha256"]:
                raise ValueError(f"Public source changed: {tid}/{name}")
            temporary = path.with_suffix(".download")
            temporary.write_bytes(content)
            temporary.replace(path)


def qualify_expansion():
    search = public_search()
    evidence = {"snapshot": None, "controls": {}, "blocked": {}}
    for entry in EXPANSION:
        tid = entry[1]
        try:
            candidate = setup(CACHE, (entry,), search_assets=search, alternatives=ALTERNATIVES)
            part = EXPANSION_CONTROLS.with_name(f"main-expansion-control-{tid}.json")
            qualify(candidate, part)
            report = json.loads(part.read_text(encoding="utf-8"))
            if evidence["snapshot"] is None:
                evidence["snapshot"] = report["snapshot"]
            else:
                if evidence["snapshot"]["workplace_image"] != report["snapshot"]["workplace_image"]:
                    raise RuntimeError("Workplace image changed during qualification")
                evidence["snapshot"]["tasks"].update(report["snapshot"]["tasks"])
            evidence["controls"].update(report["controls"])
        except (OSError, ValueError, RuntimeError, SubprocessError) as exc:
            evidence["blocked"][tid] = str(exc)
        print(tid, "qualified" if tid in evidence["controls"] else evidence["blocked"][tid], flush=True)
    atomic_json(EXPANSION_CONTROLS, evidence)
    return evidence


def previous_matches(previous, current):
    if previous == current:
        return True
    order = previous["order"]
    if not order or current["order"][:len(order)] != order or len(order) >= len(current["order"]):
        return False
    prefix = {**current, "order": order,
              "snapshot": {**current["snapshot"], "tasks": {tid: current["snapshot"]["tasks"][tid] for tid in order}},
              "prompt_hashes": {key: value for key, value in current["prompt_hashes"].items()
                                if key.split("/", 1)[0] in order}}
    return previous == prefix


def maximum(benchmark):
    generation = 4 * sum(n * cost(STUDY_GENERATOR, i, o) for n, i, o in
                         (TERMINAL if benchmark == "terminal-bench-2" else WORKPLACE).values())
    grading = budget(benchmark == "job-bench", benchmark == "aa-briefcase-lite", repeats=1)
    return generation + sum(value for key, value in grading.items() if key.endswith("microdollars"))


def committed(ledger):
    with closing(sqlite3.connect(ledger.path)) as db:
        return db.execute("SELECT COALESCE(SUM(COALESCE(actual,held)),0) FROM requests").fetchone()[0]


PRE_RECOVERY_RUNNER = "89f0c80340641f52c23aeef9d6dcf5b8941e896c9a747fb8c5bd9ab848530f41"
RUNNER_PATH = "analysis/sequential_main.py"


def recovery_manifest_matches(previous, current):
    if previous == current:
        return True
    patched = {**current, "implementation": {**current["implementation"], RUNNER_PATH: PRE_RECOVERY_RUNNER}}
    return previous == patched


def recovery_trial(ledger_path, acknowledged, tasks, block_limit):
    with closing(sqlite3.connect(ledger_path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("SELECT 1 FROM requests WHERE actual > held LIMIT 1").fetchone():
            raise ValueError("Over-reservation charges require reconciliation before resume")
        holds = [key for key, in db.execute("SELECT id FROM requests WHERE actual IS NULL")]
        if acknowledged is None:
            recorded = {row["interrupted_request"] for result, in db.execute("SELECT result FROM trials")
                        if (row := json.loads(result)).get("interrupted_request")
                        and row.get("infrastructure_error")}
            holds = [key for key in holds if key not in recorded]
    if not holds and acknowledged is None:
        return None
    if holds != [acknowledged] or acknowledged is None or block_limit != 3:
        raise ValueError("Resume of the first three blocks requires explicit acknowledgement of the sole unresolved request")
    stage, benchmark, tid, condition, trial, effort, phase, index = acknowledged.split("/")
    if (stage != "main" or tid not in list(tasks)[:block_limit] or benchmark != tasks[tid][0].benchmark
            or condition not in {c for _, c, _ in schedule([tid], trials=1)}
            or trial != "1" or effort != "none" or phase not in {"terminal", "inspect", "produce", "correct"}
            or not index.isdecimal()):
        raise ValueError("Acknowledged request does not identify a generation trial in this checkpoint")
    return f"{tid}/{condition}/{trial}"


def run(output, mock, core_only=False, *, block_limit=None, resume=False, preflight=False,
        acknowledge_interruption=None, recovery_check=False):
    import tiktoken

    qualification_paths = [QUALIFIED, EXTRA_CONTROLS]
    selected = list(ORDER)
    if not core_only:
        expansion = json.loads(EXPANSION_CONTROLS.read_text(encoding="utf-8"))
        selected += [entry for entry in EXPANSION if entry[1] in expansion["controls"]]
        qualification_paths.append(EXPANSION_CONTROLS)
        for benchmark, tid in QUALIFIED_ADDITIONS:
            selected.append((benchmark, tid, JOB_CANDIDATES.get(tid, ())))
            qualification_paths.append(REUSED_CONTROLS.get(tid, ISOLATED_CONTROLS / f"{tid}-control.json"))
    tasks = setup(CACHE, selected, search_assets=public_search(), alternatives=ALTERNATIVES)
    frozen = snapshot(tasks)
    controls = {}
    for path in qualification_paths:
        qualified = json.loads(path.read_text(encoding="utf-8"))
        subset = qualified["snapshot"]
        if subset["workplace_image"] != frozen["workplace_image"]:
            raise ValueError("Workplace image differs from qualification")
        for task_id, item in subset["tasks"].items():
            if frozen["tasks"][task_id] != item:
                raise ValueError(f"Qualification drift for {task_id}")
        for tid, control in qualified["controls"].items():
            if control.get("positive") is not True or control.get("no_submission_passed") is not False:
                raise ValueError(f"Qualification controls did not pass for {tid}")
            controls[tid] = control
    if set(controls) != set(tasks):
        raise ValueError("Every task requires a successful qualification record")
    if not mock:
        if (OUTPUT / "ledger.sqlite").exists():
            raise ValueError("An existing paid main ledger must be reconciled first")
        if check_project_budget(OUTPUT) + CAP > 20_000_000:
            raise ValueError("Sequential cap exceeds the shared project budget")
    evidence = "mock" if mock else "paid"
    encode = tiktoken.get_encoding("o200k_base").encode_ordinary
    prompts = {(tid, condition): render(task.prompt, condition, encode)
               for tid, (task, _, _, _) in tasks.items() for _, condition, _ in schedule([tid], trials=1)}
    if preflight:
        return {"order": list(tasks), "mix": dict(Counter(task.benchmark for task, _, _, _ in tasks.values())),
                "trials": len(prompts), "cap_microdollars": CAP,
                "contingency_microdollars": RESERVE,
                "first_three_bound_microdollars": sum(maximum(tasks[tid][0].benchmark)
                                                       for tid in list(tasks)[:3])}
    manifest = {"evidence": evidence, "snapshot": frozen, "order": list(tasks), "cap": CAP, "reserve": RESERVE,
                "model": STUDY_GENERATOR, "judge": JUDGE, "effort": "none",
                "prompt_hashes": {f"{tid}/{c}": digest(p) for (tid, c), p in prompts.items()},
                "implementation": {p.relative_to(Path("research")).as_posix(): file_hash(p)
                                   for p in sorted(Path("research").rglob("*.py"))},
                "public_search_manifest_sha256": file_hash(SEARCH_MANIFEST)}
    manifest = json.loads(json.dumps(manifest))
    marker = output / "manifest.json"
    ledger_path = output / "ledger.sqlite"
    if recovery_check:
        if not recovery_manifest_matches(json.loads(marker.read_text(encoding="utf-8")), manifest):
            raise ValueError("Sequential manifest changed beyond the recovery patch")
        return {"interrupted_trial": recovery_trial(ledger_path, acknowledge_interruption, tasks, block_limit),
                "provider_calls": 0}
    output.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(output / "lock.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        interrupted_trial = None
        if not mock and (marker.exists() or ledger_path.exists()):
            if not resume or not marker.is_file() or not ledger_path.is_file():
                raise ValueError("Existing paid run requires explicit resume with its manifest and ledger")
            interrupted_trial = recovery_trial(ledger_path, acknowledge_interruption, tasks, block_limit)
        elif resume:
            raise ValueError("No existing paid run to resume")
        if marker.exists():
            previous = json.loads(marker.read_text(encoding="utf-8"))
            if not (previous_matches(previous, manifest) or (resume and recovery_manifest_matches(previous, manifest))):
                raise ValueError("Sequential manifest changed since checkpoint")
        if not mock:
            verify_model_access(models=(STUDY_GENERATOR, JUDGE))
        if not marker.exists() or mock:
            atomic_json(marker, manifest)
        ledger = Ledger(ledger_path, CAP, RESERVE)
        scored, pairs, included = [], [], []
        for tid in list(tasks)[:block_limit]:
            task, _, inputs, terminal = tasks[tid]
            if ledger.load(f"admitted/{tid}") is None:
                if committed(ledger) + maximum(task.benchmark) > CAP - RESERVE:
                    break
                ledger.checkpoint(f"admitted/{tid}", {"maximum_microdollars": maximum(task.benchmark)})
            block = output / "blocks" / tid
            block.mkdir(parents=True, exist_ok=True)
            if not (block / "manifest.json").exists() or mock:
                atomic_json(block / "manifest.json", manifest)
            rows = []
            for _, condition, trial in schedule([tid], trials=1):
                key = f"{tid}/{condition}/{trial}"
                row = ledger.load(key)
                if row is None:
                    folder = block / key
                    if key == interrupted_trial:
                        row = {**interrupted(task, "none", "UncertainCharge"),
                               "stage": "main", "condition": condition, "trial": trial,
                               "interrupted_request": acknowledge_interruption,
                               "recovery_runner_sha256": manifest["implementation"][RUNNER_PATH]}
                        folder.mkdir(parents=True, exist_ok=True)
                    else:
                        try:
                            row = run_trial(task, prompts[tid, condition], "none", inputs, terminal, folder, ledger,
                                            fixture_transport(tasks) if mock else extended_read,
                                            "offline-fixture" if mock else None, stage="main",
                                            condition=condition, trial=trial, model=STUDY_GENERATOR)
                        except (ConnectionError, TimeoutError, URLError, UncertainCharge) as exc:
                            raise RuntimeError(f"API interruption at {key}. Check the ledger before resuming.") from exc
                    row["evidence"] = evidence
                    atomic_json(folder / "result.json", row)
                    ledger.checkpoint(key, row)
                for name, expected in row["artifacts"].items():
                    if file_hash(block / key / "artifacts" / name) != expected:
                        raise ValueError(f"Artifact hash drift for {key}")
                rows.append(row)
            write_rows(block / "main.jsonl", rows)
            block_scores, block_pairs = grade(CACHE, block, block / "automated-review",
                                               judge_fixture if mock else urlopen, block_ledger=ledger, mock=mock)
            scored.extend(block_scores)
            pairs.extend(block_pairs)
            included.append(tid)
            write_rows(output / "scored.jsonl", scored)
            atomic_json(output / "aa-pairwise.json", pairs)
            atomic_json(output / "summary.json", {"evidence": evidence, "completed_blocks": included,
                                                  "committed_microdollars": committed(ledger)})
    return included


def write_rows(path, records):
    temporary = path.with_suffix(".tmp")
    temporary.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records),
                         encoding="utf-8")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--qualify-extra", action="store_true")
    mode.add_argument("--qualify-expansion", action="store_true")
    mode.add_argument("--stage-public-search", action="store_true")
    mode.add_argument("--stage-terminal-image", metavar="TASK")
    mode.add_argument("--qualify-terminal-candidate", choices=EXPANSION_CANDIDATES)
    mode.add_argument("--qualify-job-candidate", choices=JOB_CANDIDATES)
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--recovery-check", action="store_true")
    mode.add_argument("--mock", type=Path)
    mode.add_argument("--paid-cap-usd", choices=("18.39",))
    parser.add_argument("--core-only", action="store_true")
    parser.add_argument("--block-limit", type=int, choices=(3,))
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--acknowledge-interruption")
    args = parser.parse_args()
    if args.resume and not args.paid_cap_usd:
        parser.error("--resume requires the paid mode")
    if args.acknowledge_interruption and not (args.resume or args.recovery_check):
        parser.error("Acknowledging an interruption requires resume or an offline recovery check")
    if args.qualify_extra:
        print(json.dumps(qualify(setup(CACHE, EXTRA), EXTRA_CONTROLS), indent=2))
    elif args.qualify_expansion:
        qualify_expansion()
    elif args.stage_public_search:
        stage_public_search()
    elif args.stage_terminal_image:
        if (("terminal-bench-2", args.stage_terminal_image, ()) not in ORDER + EXPANSION
                and args.stage_terminal_image not in EXPANSION_CANDIDATES):
            parser.error("Choose a Terminal-Bench task with a reviewed adapter configuration")
        print(prepare_image(check_revision(CACHE / "terminal-bench-2") / args.stage_terminal_image))
    elif args.qualify_terminal_candidate or args.qualify_job_candidate:
        tid = args.qualify_terminal_candidate or args.qualify_job_candidate
        destination = ISOLATED_CONTROLS / f"{tid}-control.json"
        if destination.exists():
            parser.error(f"Qualification evidence already exists: {destination}")
        entry = (("job-bench", tid, JOB_CANDIDATES[tid]) if args.qualify_job_candidate
                 else ("terminal-bench-2", tid, ()))
        candidate = setup(CACHE, (entry,), search_assets=public_search())
        print(json.dumps(qualify(candidate, destination), indent=2))
    else:
        if args.mock and args.mock.resolve() == DEST.resolve():
            parser.error("Mock output must be separate from the paid path")
        print(json.dumps(run(args.mock or DEST, bool(args.mock), args.core_only,
                             block_limit=args.block_limit, resume=args.resume,
                             preflight=args.preflight, recovery_check=args.recovery_check,
                             acknowledge_interruption=args.acknowledge_interruption), indent=2))


if __name__ == "__main__":
    main()

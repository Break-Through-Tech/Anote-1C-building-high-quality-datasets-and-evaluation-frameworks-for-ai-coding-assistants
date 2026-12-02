"""Isolated Gemini free-project suitability probe for the two calibration workplace tasks."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from time import monotonic, sleep
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .. import reasoning_diagnostic as diagnostic
from ..evidence import artifact_evidence
from ..ledger import Ledger, UncertainCharge
from ..offline_sources import supplemented_inputs
from ..pilot import SELECTION
from ..run_pilot import atomic_json, file_hash, input_files
from ..tasks import load
from ..terminal_offline import check_revision, task_image

ROOT = Path(".experiment-runs")
CACHE = Path(".benchmark-cache")
MODELS = {"gemini-4-hydrogen": 13, "gemini-3.5-flash-lite": 5}
DECISION = "gemini-decision-1"
BENCHMARKS = ("job-bench", "aa-briefcase-lite")


def send(path, payload, credential, transport=urlopen):
    user_request = Request("https://generativelanguage.googleapis.com/v1beta/" + path,
                           data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                           headers={"x-goog-api-key": credential, "Content-Type": "application/json"})
    started = monotonic()
    try:
        with transport(user_request, timeout=420) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Gemini HTTP {exc.code}") from None
    except (URLError, TimeoutError, ValueError):
        raise RuntimeError("Gemini response interrupted or invalid") from None
    return result, monotonic() - started


def generation_payload(model, messages, allowance):
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    content = "\n\n".join(m["content"] for m in messages if m["role"] == "user")
    level = "minimal" if model == "gemini-3.5-flash-lite" else "low"
    return {"model": model, "input": content, "system_instruction": system, "store": False,
            "generation_config": {"max_output_tokens": allowance, "thinking_level": level}}


def normalize(result, allowance):
    usage = result.get("usage", {})
    visible = usage.get("total_output_tokens", 0)
    thinking = usage.get("total_thought_tokens", 0)
    status = result.get("status")
    reason = ("stop" if status == "completed" else "length"
              if status == "incomplete" and visible + thinking >= allowance - 16 else status)
    text = "".join(part["text"] for step in result.get("steps", []) if step["type"] == "model_output"
                   for part in step.get("content", []) if part["type"] == "text")
    return {"usage": {"prompt_tokens": usage.get("total_input_tokens", 0), "completion_tokens": visible + thinking,
                      "completion_tokens_details": {"reasoning_tokens": thinking}},
            "choices": [{"finish_reason": reason, "message": {"content": text}}]}


def controls():
    base = ROOT / "calibration/aa-briefcase-lite"
    for index, condition in enumerate(("structured", "persona"), 1):
        file = base / condition / "1/artifacts/market_model.xlsx"
        sheets = artifact_evidence(file)["sheets"]
        formulas = [(name, address, cell["value"]) for name, sheet in sheets.items()
                    for address, cell in sheet["cells"].items() if cell["type"] == "f"]
        cross_sheet = [item for item in formulas if "!" in item[2]]
        payload = {
            "model": DECISION,
            "input": json.dumps({"sheets": list(sheets),
                                 "formula_cell_examples": (cross_sheet[:12] + formulas[:12])}),
            "questions": {
                "formula": {"type": "noul", "instructions": "Does the evidence contain at least one native spreadsheet formula?"},
                "cross_sheet": {"type": "noul", "instructions": "Does any displayed formula reference another worksheet? "
                                                          "Require an explicit sheet reference using an exclamation mark."},
            },
        }
        yield f"control-{index}", payload, {"formula": bool(formulas), "cross_sheet": bool(cross_sheet)}, file_hash(file)


def followup_controls():
    path = ROOT / "gemini-probe/gemini-3.5-flash-lite/aa-briefcase-lite/artifacts/market_model.xlsx"
    sheets = artifact_evidence(path)["sheets"]
    cells = {sheet: {cell: sheets[sheet]["cells"].get(cell) for cell in addresses}
             for sheet, addresses in {
                 "Summary & Dashboard": ["A5", "B5", "A6", "B6", "A10", "B10", "A11", "B11"],
                 "Market_Sizing": ["B14", "A19", "B19"],
                 "Aurora_Model": ["A12", "B12", "A18", "B18", "B29", "B38"],
                 "Transition_Sensitivities": ["A12", "B12", "C12", "D12", "A13", "B13", "C13", "D13"],
             }.items()}
    questions = {
        "revenue": "Does dashboard 2025 Aurora revenue link to the populated Gross Revenue formula?",
        "period": "Does the dashboard's 2025 market volume display the matching year of underlying data?",
        "dynamic": "Are the displayed 2025 feed-sensitivity EBITDA values formula-driven?",
        "ebitda": "Does underlying 2025 EBITDA subtract total operating expenses from gross revenue, using a formula? "
                  "The cost subtotal is B17. Assess the operation only.",
    }
    payload = {"model": DECISION, "input": json.dumps(cells),
               "questions": {key: {"type": "noul", "instructions": question}
                             for key, question in questions.items()}}
    yield "workbook-substance", payload, {"revenue": False, "period": False, "dynamic": False, "ebitda": True}, file_hash(path)


def run(output, credential, mock, followup=False):
    output.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(output / "lock.sqlite", timeout=0)) as lock:
        lock.execute("BEGIN EXCLUSIVE")
        checks = list(followup_controls() if followup else controls())
        trials = [(benchmark, model) for benchmark in BENCHMARKS for model in MODELS]
        terminal = None
        if followup:
            prior = json.loads((ROOT / "gemini-probe/generation.json").read_text(encoding="utf-8"))
            retry = {(r["benchmark"], r["model"]) for r in prior if r.get("error") == "Gemini HTTP 503"}
            trials = [("terminal-bench-2", model) for model in MODELS]
            trials += [(benchmark, "gemini-4-hydrogen") for benchmark in BENCHMARKS
                       if (benchmark, "gemini-4-hydrogen") in retry]
            path = check_revision(CACHE / "terminal-bench-2") / SELECTION["terminal-bench-2"][0]
            terminal = path, task_image(path)
        manifest = {"evidence": "mock" if mock else "live_free_project",
                    "models": list(MODELS), "trials": trials,
                    "terminal_image": terminal[1] if terminal else None,
                    "controls": {key: digest for key, _, _, digest in checks},
                    "implementation": {p.name: file_hash(p) for p in Path("research").glob("*.py")}
                                      | {"gemini_probe.py": file_hash(Path(__file__))}}
        marker = output / "manifest.json"
        if marker.exists() and json.loads(marker.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Probe manifest changed")
        atomic_json(marker, manifest)
        ledger = Ledger(output / "quota.sqlite", 19 if followup else 14, 0)
        last = {}

        def booked(key, endpoint, payload, model):
            digest = sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
            old = ledger.reserve(key, 1)
            if old is not None:
                if old["input_hash"] != digest:
                    raise ValueError(f"Probe input changed for {key}")
                return old["response"]
            if mock:
                result, elapsed = fixture(endpoint, payload)
            else:
                if model in last:
                    sleep(max(0, MODELS.get(model, 1) - (monotonic() - last[model])))
                last[model] = monotonic()
                result, elapsed = send(endpoint, payload, credential)
            ledger.settle(key, 1, {"response": result, "runtime_sec": elapsed, "input_hash": digest})
            return result

        def generate(ledger_unused, key, model, messages, allowance, **kwargs):
            return normalize(booked(f"{model}/{key}", "interactions",
                                    generation_payload(model, messages, allowance), model), allowance)

        rows = []
        for benchmark, model in trials:
            tid, names = SELECTION[benchmark]
            task, _ = load(CACHE, benchmark, tid, names)
            inputs = (supplemented_inputs(CACHE, tid, CACHE / "aa-ocr-w1-t2")
                      if benchmark == "aa-briefcase-lite" else input_files(CACHE, task))
            key = f"{model}/{benchmark}"
            folder = output / key
            row = ledger.load(key)
            if row is None:
                folder.mkdir(parents=True, exist_ok=True)
                try:
                    with patch.object(diagnostic, "request", generate), patch.object(diagnostic, "usage_cost", return_value=0):
                        row = diagnostic.run_trial(task, task.prompt, "none", inputs,
                                                   terminal if benchmark == "terminal-bench-2" else None, folder, ledger,
                                                   None, None, model=model, stage="gemini_probe")
                except (RuntimeError, UncertainCharge) as exc:
                    if isinstance(exc, UncertainCharge) or str(exc).startswith("Gemini "):
                        row = {"completion": None, "infrastructure_error": True, "error": str(exc)}
                    else:
                        raise
                row.update(model=model, benchmark=benchmark, task_id=tid)
                atomic_json(folder / "result.json", row)
                ledger.checkpoint(key, row)
            rows.append(row)
            atomic_json(output / "generation.json", rows)
        verdicts = []
        for key, payload, expected, digest in checks:
            try:
                result = booked(key, "decisions", payload, DECISION)
                answers = result["answers"]
                labels = {}
                for criterion in expected:
                    probability = answers[criterion]["noul"]
                    if not 0 <= probability <= 1:
                        raise ValueError("Invalid probability")
                    labels[criterion] = True if probability >= 0.8 else False if probability <= 0.2 else None
                verdicts.append({"control": key, "artifact_sha256": digest, "expected": expected, "answers": answers,
                                 "labels": labels, "all_matched": labels == expected})
            except (RuntimeError, KeyError, ValueError, TypeError) as exc:
                verdicts.append({"control": key, "error": type(exc).__name__})
        atomic_json(output / "decision.json", verdicts)


def fixture(endpoint, payload):
    if endpoint == "decisions":
        return {"answers": {k: {"type": "noul", "noul": 0.5} for k in payload["questions"]}}, 0
    message = '{"submit":true}' if "one shell command" in payload["system_instruction"] else "pass"
    return {"usage": {"total_input_tokens": 4, "total_output_tokens": 3, "total_thought_tokens": 2},
            "status": "completed", "steps": [{"type": "model_output", "content": [{"type": "text", "text": message}]}]}, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--mock", action="store_true")
    mode.add_argument("--confirmed-unbilled-project", action="store_true")
    parser.add_argument("--followup", action="store_true")
    args = parser.parse_args()
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not args.mock and (not key or not key.isascii() or any(c.isspace() for c in key)):
        parser.error("Set GEMINI_API_KEY securely in an unbilled project's terminal")
    target = ("gemini-followup-mock" if args.mock else "gemini-followup") if args.followup else (
        "gemini-interactions-mock" if args.mock else "gemini-probe")
    run(ROOT / target, key, args.mock, args.followup)


if __name__ == "__main__":
    main()

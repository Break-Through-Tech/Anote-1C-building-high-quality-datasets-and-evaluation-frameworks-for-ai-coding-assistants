"""Build generation and evaluator records from a reviewed task selection."""
from dataclasses import dataclass
import json
from pathlib import Path

from .audit import jsonl, readable
from .retrieve import HF, TERMINAL_REV


@dataclass(frozen=True)
class Generation:
    benchmark: str
    task_id: str
    revision: str
    prompt: str
    inputs: tuple[Path, ...]
    outputs: tuple[str, ...]
    output_alternatives: tuple[str, ...] = ()


@dataclass(frozen=True)
class Evaluation:
    criteria: tuple[dict, ...] = ()
    verifier: Path | None = None


def load(cache, benchmark, task_id, job_outputs=()):
    root = cache / benchmark
    if benchmark == "terminal-bench-2":
        task = root / task_id
        return (Generation(benchmark, task_id, TERMINAL_REV,
                           (task / "instruction.md").read_bytes().decode("utf-8"),
                           (task / "environment",), ()),
                Evaluation(verifier=task / "tests"))
    if benchmark == "job-bench":
        from pyarrow.parquet import read_table

        occupation, task_num = task_id.split("__", 1)
        row, = (r for r in read_table(root / "tasks.parquet").to_pylist() if r["task_id"] == task_id)
        folder = root / "dataset" / occupation / task_num
        starter = tuple(sorted(p for p in (folder / "task_folder").rglob("*")
                               if p.is_file() and p.name != "TASK_INSTRUCTIONS.txt"))
        if not job_outputs:
            raise ValueError("JobBench requires reviewed deliverable names")
        rubric = json.loads((folder / "RUBRICS.json").read_text(encoding="utf-8"))
        criteria = tuple(
            {"id": f"{i}.{j}", "item": i, "weight": entry["weight"], "criterion": criterion}
            for i, entry in enumerate(rubric["rubrics"], 1)
            for j, criterion in enumerate(entry["criterion"], 1)
        )
        if not all(readable(path) for path in starter) or not criteria:
            raise ValueError(f"Incomplete JobBench task {task_id}")
        return (Generation(benchmark, task_id, HF[benchmark][1], row["prompt"], starter, tuple(job_outputs)),
                Evaluation(criteria))
    if benchmark == "aa-briefcase-lite":
        task, = (r for r in jsonl(root / "tasks.jsonl") if r["task_id"] == task_id)
        files = tuple(root / name for name in task["shared_files"] + task["week_files"])
        overview = tuple(root / task[key] for key in ("scenario_overview_path", "week_overview_path"))
        checks = tuple(r for r in jsonl(root / "checks.jsonl") if r["task_id"] == task_id)
        return (Generation(benchmark, task_id, HF[benchmark][1],
                           (root / task["task_md_path"]).read_bytes().decode("utf-8"),
                           files + overview, tuple(task["deliverable_filenames"])), Evaluation(checks))
    raise ValueError(f"Unknown benchmark {benchmark}")

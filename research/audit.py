"""Audit upstream assets against the historical benchmark selections."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
from urllib.parse import unquote, urlsplit

from .retrieve import CACHE, HF, TERMINAL_REV


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def historical(pattern):
    with (Path("data") / pattern).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def readable(path):
    if not path.is_file() or path.is_symlink():
        return False
    with path.open("rb") as handle:
        prefix = handle.read(128)
    return bool(prefix) and not prefix.startswith((b"version https://git-lfs.github.com/spec/v1", b"<!DOCTYPE html><html"))


def inventory(root, name):
    manifest = json.loads((root / "_download.json").read_text(encoding="utf-8"))
    source, revision = HF[name]
    if (manifest["source"], manifest["revision"]) != (source, revision):
        raise ValueError(f"Incorrect cache revision for {name}")
    return {"files": len(manifest["files"]),
            "missing_files": [name for name in manifest["files"] if not readable(root / name)]}


def terminal(root):
    from hashlib import sha256

    rows = historical("terminal-bench-2.csv")
    revision = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
    ).strip()
    if revision != TERMINAL_REV:
        raise ValueError(f"Unexpected Terminal-Bench revision {revision}")
    names = sorted(file.parent.name for file in root.glob("*/task.toml"))
    records = []
    for name in names:
        task = root / name
        needed = ["instruction.md", "task.toml", "tests/test.sh"]
        if not any(readable(task / "environment" / filename)
                   for filename in ("Dockerfile", "docker-compose.yaml", "docker-compose.yml")):
            needed.append("environment/Dockerfile")
        missing = [path for path in needed if not readable(task / path)]
        records.append({"id": name, "missing": missing})
    hashes = {
        row["task_id"]: sha256(row["instruction"].strip().replace("\r\n", "\n").encode()).digest()
        for row in rows
    }
    changed = [
        name for name in names if name in hashes and readable(root / name / "instruction.md")
        and sha256((root / name / "instruction.md").read_text(encoding="utf-8").strip().encode()).digest()
        != hashes[name]
    ]
    return {"revision": revision, "historical_rows": len(rows), "tasks": len(names),
            "historical_ids_match": set(names) == set(hashes), "changed_instructions": changed,
            "tasks_with_environment_and_verifier": sum(not r["missing"] for r in records), "details": records}


def job(root):
    from pyarrow.parquet import read_table

    rows = historical("job-bench-dataset.csv")
    pinned = read_table(root / "tasks.parquet").to_pylist()
    upstream = {row["task_id"]: row for row in pinned}
    if len(upstream) != len(pinned):
        raise ValueError("Duplicate JobBench task IDs")
    previous = {row["task_id"]: row for row in rows}
    details = []
    for folder in sorted(root.glob("dataset/*/task*")):
        if not folder.is_dir():
            continue
        inputs = folder / "task_folder"
        needed = [folder / "RUBRICS.json", folder / "task_card.md", inputs / "TASK_INSTRUCTIONS.txt"]
        missing = [p.relative_to(root).as_posix() for p in needed if not readable(p)]
        rubric = json.loads(needed[0].read_text(encoding="utf-8")) if readable(needed[0]) else {}
        criteria = [criterion for item in rubric.get("rubrics", []) for criterion in item["criterion"]]
        task_id = f"{folder.parent.name}__{folder.name}"
        row = upstream[task_id]
        urls = row["reference_file_urls"]
        expected_prefix = "/" + "/".join(("datasets", HF["job-bench"][0], "resolve", "main")) + "/"
        for url in urls:
            parsed = urlsplit(url)
            relative = unquote(parsed.path.removeprefix(expected_prefix))
            if (parsed.scheme != "https" or parsed.netloc != "huggingface.co"
                    or not parsed.path.startswith(expected_prefix)
                    or not relative.startswith(inputs.relative_to(root).as_posix() + "/")
                    or ".." in Path(relative).parts or not readable(root / relative)):
                missing.append(url)
        details.append({"id": task_id, "missing": missing,
                        "criteria": len(criteria),
                        "rubric_matches_parquet": rubric == json.loads(row["rubric_json"]),
                        "reference_urls": len(urls),
                        "prompt_matches_history": task_id in previous and
                        previous[task_id]["prompt"].replace("\r\n", "\n") == row["prompt"].replace("\r\n", "\n"),
                        "starter_files": sum(readable(p) for p in inputs.rglob("*")
                                             if p.name != "TASK_INSTRUCTIONS.txt"),
                        "search_files": sum(readable(p) for p in (folder / "files_required_to_search").rglob("*"))})
    return {**inventory(root, "job-bench"), "historical_rows": len(rows), "tasks": len(details),
            "occupations": len({x["id"].split("__")[0] for x in details}),
            "historical_ids_match": set(previous) == set(upstream) == {r["id"] for r in details},
            "tasks_with_rubrics": sum(r["criteria"] > 0 for r in details),
            "rubrics_matching_parquet": sum(r["rubric_matches_parquet"] for r in details),
            "reference_urls": sum(r["reference_urls"] for r in details),
            "prompts_matching_history": sum(r["prompt_matches_history"] for r in details),
            "criteria": sum(r["criteria"] for r in details),
            "tasks_with_search_files": sum(r["search_files"] > 0 for r in details), "details": details}


def briefcase(root):
    rows = historical("aa-briefcase-dataset.csv")
    tasks, checks = jsonl(root / "tasks.jsonl"), jsonl(root / "checks.jsonl")
    task_ids = {row["task_id"] for row in tasks}
    if len(task_ids) != len(tasks) or len({r["check_id"] for r in checks}) != len(checks):
        raise ValueError("Duplicate task or check IDs")
    if {row["task_id"] for row in checks} != task_ids:
        raise ValueError("AA checks do not map to the complete task set")
    report = inventory(root, "aa-briefcase-lite")
    details = []
    for task in tasks:
        files = [task[key] for key in ("task_md_path", "scenario_overview_path",
                                     "week_overview_path", "rubric_path", "traceability_path")]
        files += task["shared_files"] + task["week_files"]
        missing = []
        for path in files:
            if path.endswith("/"):
                if not any(name.startswith(path) for name in json.loads(
                        (root / "_download.json").read_text(encoding="utf-8"))["files"]):
                    missing.append(path)
                elif any(name.startswith(path) for name in report["missing_files"]):
                    missing.append(path)
            elif not readable(root / path):
                missing.append(path)
        details.append({"id": task["task_id"], "missing": missing,
                        "outputs": task["deliverable_filenames"],
                        "checks": dict(Counter(r["scoring_type"] for r in checks
                                               if r["task_id"] == task["task_id"]))})
    return {**report, "historical_rows": len(rows), "tasks": len(tasks), "checks": len(checks),
            "historical_check_ids_match": {r["check_id"] for r in rows} == {r["check_id"] for r in checks},
            "scoring_types": dict(Counter(r["scoring_type"] for r in checks)), "details": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=CACHE / "audit.json")
    args = parser.parse_args()
    report = {}
    for name, audit in (("terminal-bench-2", terminal), ("job-bench", job), ("aa-briefcase-lite", briefcase)):
        try:
            report[name] = audit(args.root / name)
        except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
            report[name] = {"error": str(exc)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(args.output)
    return int(any("error" in item or item.get("missing_files")
                   or any(key.startswith("historical_") and key.endswith("_match") and not value
                          for key, value in item.items())
                   or item.get("rubrics_matching_parquet", item["tasks"]) != item["tasks"]
                   or any(r["missing"] for r in item["details"]) for item in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())

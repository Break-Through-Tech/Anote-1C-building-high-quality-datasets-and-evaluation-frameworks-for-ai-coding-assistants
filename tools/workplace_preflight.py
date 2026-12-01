"""Provider-free workplace inventory prototype using generation-visible files."""

import argparse
import csv
import json
from pathlib import Path


def csv_sections(path):
    """Return consecutive nonblank row ranges of equal width."""
    sections = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        end = 0
        for row in reader:
            start, end = end + 1, reader.line_num
            if not row or not any(value.strip() for value in row):
                continue
            if sections and sections[-1]["columns"] == len(row) and sections[-1]["end_line"] + 1 == start:
                sections[-1]["end_line"] = end
            else:
                sections.append({"start_line": start, "end_line": end, "columns": len(row)})
    return sections


def inventory(inputs, budget=4500):
    """Keep complete JSON and explicitly flag omitted ranges and files."""
    summary = {"files": [], "omitted_files": 0}
    files = sorted(path for path in inputs.rglob("*") if path.is_file() and not path.is_symlink()
                   and path.resolve().is_relative_to(inputs.resolve()))
    summary["omitted_files"] = len(files)

    def size():
        return len(json.dumps(summary, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))

    for path in files:
        entry = {"file": path.relative_to(inputs).as_posix(), "bytes": path.stat().st_size}
        sections = []
        if path.suffix.lower() == ".csv":
            try:
                sections = csv_sections(path)
            except (csv.Error, UnicodeError, OSError):
                entry["csv_status"] = "unreadable"
        if sections:
            entry["sections"] = []
            entry["omitted_sections"] = len(sections)
        summary["files"].append(entry)
        summary["omitted_files"] -= 1
        if size() > budget:
            summary["files"].pop()
            summary["omitted_files"] += 1
            break
        for section in sections:
            entry["sections"].append(section)
            entry["omitted_sections"] -= 1
            if size() > budget:
                entry["sections"].pop()
                entry["omitted_sections"] += 1
                break
    if size() > budget:
        raise ValueError("Inventory budget cannot hold even the summary metadata")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Directory containing only permitted generation inputs")
    parser.add_argument("--budget", type=int, default=4500)
    args = parser.parse_args()
    if not args.inputs.is_dir():
        parser.error("Expected a directory of generation inputs")
    print(json.dumps(inventory(args.inputs, args.budget), ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()

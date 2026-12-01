"""Check the selected workplace tasks in their offline generation sandbox."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile

from .offline_sources import supplemented_inputs
from .pilot import SELECTION
from .run_pilot import input_files
from .sandbox import execute
from .scoring import verify
from .tasks import load


SOURCE_PROBE = """
import csv
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

root = Path("/inputs")
files = sorted(p for p in root.rglob("*") if p.is_file())
for path in files:
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream)
            assert next(rows) and next(rows)
    elif path.suffix == ".db":
        with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
            assert db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone()
    elif path.suffix == ".docx":
        with ZipFile(path) as archive:
            assert archive.read("word/document.xml")
    elif path.name.endswith(".ocr.txt"):
        assert path.read_text(encoding="utf-8").startswith("Page ")
hashes = {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest() for p in files}
print(json.dumps({"count": len(files), "digest": sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()}))
"""


def check(cache, ocr, calibration):
    report = {}
    for benchmark in ("job-bench", "aa-briefcase-lite"):
        task_id, names = SELECTION[benchmark]
        task, _ = load(cache, benchmark, task_id, names)
        inputs = (supplemented_inputs(cache, task_id, ocr)
                  if benchmark == "aa-briefcase-lite" else input_files(cache, task))
        expected = {name: sha256(path.read_bytes()).hexdigest() for name, path in inputs.items()}
        expected_digest = sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            stage = root / "inputs"
            for name, source in inputs.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, path)
            probe = root / "probe.py"
            probe.write_text(SOURCE_PROBE, encoding="utf-8")
            outcome = execute(probe, stage, root / "outputs", ())
            if outcome["status"] != "ok":
                raise RuntimeError(f"{benchmark} source probe failed: {outcome.get('stderr', '')}")
            if json.loads(outcome["stdout"]) != {"count": len(inputs), "digest": expected_digest}:
                raise RuntimeError(f"{benchmark} sandbox input drift")
            positive, _ = verify(calibration / benchmark / "raw" / "1" / "artifacts", task.outputs)
            negative, _ = verify(root / "outputs", task.outputs)
            if not positive or negative:
                raise RuntimeError(f"{benchmark} file integrity controls failed")
        report[benchmark] = {"task": task_id, "input_count": len(inputs),
                             "ocr_sidecars": sum(name.endswith(".ocr.txt") for name in inputs),
                             "input_digest": expected_digest, "file_integrity_positive": positive,
                             "empty_submission_passed": negative}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("ocr", type=Path)
    parser.add_argument("calibration", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.cache, args.ocr, args.calibration), indent=2))

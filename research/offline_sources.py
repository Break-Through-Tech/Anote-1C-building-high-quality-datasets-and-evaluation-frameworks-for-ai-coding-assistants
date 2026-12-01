"""Build a condition-independent OCR supplement for AA's permitted PDFs."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile

from .run_pilot import input_files
from .sandbox import docker
from .tasks import load


OCR_IMAGE = "anote-research-ocr:1"
PROCESS_PDFS = r"""
from pathlib import Path
import json
import re
import subprocess
import tempfile

def command(*args):
    return subprocess.check_output(args, timeout=45)

results = {}
for source in sorted(Path("/inputs").rglob("*.pdf")):
    name = source.relative_to("/inputs").as_posix()
    pages = int(re.search(rb"^Pages:\s+(\d+)", command("pdfinfo", str(source)), re.M)[1])
    if not 1 <= pages <= 1000:
        raise ValueError(f"Unsupported PDF page count for {name}: {pages}")
    extracted = command("pdftotext", "-layout", str(source), "-").decode().split("\f")
    supplement = {}
    with tempfile.TemporaryDirectory() as directory:
        for page in range(1, pages + 1):
            if page <= len(extracted) and len(extracted[page - 1].strip()) >= 30:
                continue
            prefix = str(Path(directory) / "page")
            command("pdftoppm", "-f", str(page), "-l", str(page), "-singlefile",
                    "-scale-to", "2400", "-png", str(source), prefix)
            words = command("tesseract", prefix + ".png", "stdout", "-l", "eng").decode().strip()
            supplement[page] = words
    results[name] = {"pages": pages, "ocr_pages": supplement}
print(json.dumps(results))
"""


def prepare(cache, task_id, destination):
    task, _ = load(cache, "aa-briefcase-lite", task_id)
    inputs = input_files(cache, task)
    pdfs = {name: path for name, path in inputs.items() if path.suffix.lower() == ".pdf"}
    image = docker("image", "inspect", "--format", "{{.Id}}", OCR_IMAGE).stdout.decode().strip()
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory() as directory:
        for name, source in pdfs.items():
            target = Path(directory) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        output = docker("run", "--rm", "--pull", "never", "--network", "none",
                        "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                        "--memory", "768m", "--cpus", "1", "--pids-limit", "64",
                        "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=96m,mode=1777",
                        "--env", "OMP_THREAD_LIMIT=1",
                        "--mount", f"type=bind,source={directory},target=/inputs,readonly",
                        image, "python", "-I", "-B", "-c", PROCESS_PDFS, timeout=360).stdout
    results = json.loads(output)
    if set(results) != set(pdfs):
        raise RuntimeError("OCR container did not account for every staged PDF")
    manifest = {"task": task_id, "revision": task.revision, "image": image, "pdfs": {}}
    destination.mkdir(parents=True)
    for name, item in sorted(results.items()):
        page_text = item["ocr_pages"]
        record = {"sha256": sha256(pdfs[name].read_bytes()).hexdigest(),
                  "pages": item["pages"], "ocr_page_chars": {p: len(t) for p, t in page_text.items()}}
        if page_text:
            sidecar = destination / (name + ".ocr.txt")
            sidecar.parent.mkdir(parents=True, exist_ok=True)
            content = "\n\n".join(f"Page {page}\n{text}" for page, text in page_text.items())
            data = content.encode()
            sidecar.write_bytes(data)
            record["ocr_sha256"] = sha256(data).hexdigest()
        manifest["pdfs"][name] = record
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def supplemented_inputs(cache, task_id, directory):
    task, _ = load(cache, "aa-briefcase-lite", task_id)
    inputs = input_files(cache, task)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if (manifest["task"], manifest["revision"]) != (task_id, task.revision):
        raise ValueError("OCR manifest is for a different task or dataset revision")
    if set(manifest["pdfs"]) != {name for name, path in inputs.items() if path.suffix.lower() == ".pdf"}:
        raise ValueError("OCR manifest does not cover the permitted PDF inventory")
    for name, item in manifest["pdfs"].items():
        if sha256(inputs[name].read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"OCR source changed: {name}")
        if "ocr_sha256" in item:
            sidecar = name + ".ocr.txt"
            path = directory / sidecar
            if sidecar in inputs or sha256(path.read_bytes()).hexdigest() != item["ocr_sha256"]:
                raise ValueError(f"Invalid OCR supplement: {name}")
            inputs[sidecar] = path
    return dict(sorted(inputs.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("task")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    manifest = prepare(args.cache, args.task, args.destination)
    print(json.dumps({"pdfs": len(manifest["pdfs"]), "ocr_documents": sum(
        bool(record["ocr_page_chars"]) for record in manifest["pdfs"].values())}))


if __name__ == "__main__":
    main()

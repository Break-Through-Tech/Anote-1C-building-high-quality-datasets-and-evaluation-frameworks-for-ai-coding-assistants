"""Offline interactive controls for two reviewed, benign Terminal-Bench tasks."""

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import tempfile
import tomllib
from uuid import uuid4
from xml.etree import ElementTree

from .retrieve import TERMINAL_REV
from .sandbox import IMAGE, docker, local_image_id


TASKS = {"regex-log": "regex.txt", "log-summary-date-ranges": "summary.csv",
         "constraints-scheduling": "meeting_scheduled.ics", "raman-fitting": "results.json",
         "cancel-async-tasks": "run.py", "multi-source-data-merger": "merged_users.parquet",
         "cobol-modernization": "program.py"}
EXTRA_OUTPUTS = {"multi-source-data-merger": ("conflicts.json",),
                 "bn-fit-modify": ("intervened_dag.csv", "final_bn_sample.csv")}
# These configurations are for offline controls. The paid roster requires
# explicit registration and a saved qualification snapshot.
EXPANSION_CANDIDATES = ("gcode-to-text", "chess-best-move", "schemelike-metacircular-eval",
                        "distribution-search", "regex-chess", "bn-fit-modify", "sparql-university")
TASKS.update({"schemelike-metacircular-eval": "eval.scm", "distribution-search": "dist.npy",
              "regex-chess": "re.json", "gcode-to-text": "out.txt", "chess-best-move": "move.txt",
              "bn-fit-modify": "learned_dag.csv", "sparql-university": "solution.sparql"})
VERIFIER_IMAGES = {"multi-source-data-merger": "anote-terminal-parquet-verifier:1"}
VERIFIER_IMAGES["regex-chess"] = "anote-terminal-chess-verifier:1"
VERIFIER_IMAGES["sparql-university"] = "anote-sparql-reviewed:1"
PUBLIC_VERIFIER_FILES = {"constraints-scheduling": ("alice_calendar.ics", "bob_calendar.ics", "carol_calendar.ics")}
PRIVATE_VERIFIER_FILES = {"cancel-async-tasks": ("test.py",)}
VERIFIER_INPUTS = {
    "schemelike-metacircular-eval": {
        "interp.py": "/app/interp.py", "test": "/tests/test", "shadow_test": "/tests/shadow_test",
    },
    "sparql-university": {"university_graph_test.ttl": "/tests/university_graph_test.ttl"},
}
DERIVED_IMAGES = {"raman-fitting": "anote-raman-reviewed:1", "gcode-to-text": "anote-gcode-reviewed:1",
                  "chess-best-move": "anote-chess-reviewed:1", "bn-fit-modify": "anote-bn-reviewed:1",
                  "sparql-university": "anote-sparql-reviewed:1"}
REFERENCE_SETUP = {
    "gcode-to-text": ("apt-get update -y", "apt-get install -y python3-opencv",
                      "pip install matplotlib==3.10.7 pytesseract==0.3.13 pillow==12.0.0 opencv-python==4.12.0.88",
                      "apt install -y tesseract-ocr libtesseract-dev"),
    "chess-best-move": ("apt install -y stockfish",
                        "pip3 install numpy==2.3.2 python-chess==1.2.0 --break-system-packages"),
    "bn-fit-modify": ('R -e \'if (!require("remotes")) install.packages("remotes"); '
                      'remotes::install_version("remotes", version = "2.5.0"); '
                      'remotes::install_version("bnlearn", version = "4.9")\'',),
}
MAX_TURNS = 8
OPTIONS = (
    "--pull", "never", "--network", "none", "--read-only", "--cap-drop", "ALL",
    "--security-opt", "no-new-privileges", "--pids-limit", "64", "--memory", "2g",
    "--cpus", "1", "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m,mode=1777",
)


@contextmanager
def workspace(image, *, lifetime=360):
    name = "anote-offline-" + uuid4().hex
    docker("run", "-d", "--name", name, *OPTIONS, "--mount",
           "type=volume,destination=/app", "--workdir", "/app",
           "--entrypoint", "/bin/sh", image, "-c", "exec sleep ${1}", "workspace", str(lifetime))
    try:
        docker("exec", "--user", "0", name, "chmod", "1777", "/app")
        yield name
    finally:
        docker("rm", "-fv", name)


def observe(name, command, *, seconds=12):
    if not isinstance(command, str) or not command.strip() or len(command.encode()) > 4096:
        raise ValueError("Expected one nonempty command of at most 4096 bytes")
    try:
        result = docker(
            "exec", "--user", "65534:65534", "--env", "HOME=/tmp", name, "sh", "-c",
            'export LC_ALL=C; ulimit -f 32768; out=$(mktemp); err=$(mktemp); '
            'timeout -k 1s "$2" sh -c "$1" >"$out" 2>"$err"; status=$?; '
            'head -c 4096 "$out"; head -c 4096 "$err" >&2; rm -f "$out" "$err"; exit "$status"',
            "command", command, str(seconds), timeout=seconds + 6,
        )
    except subprocess.CalledProcessError as exc:
        result = exc
    return {"exit": result.returncode, "stdout": result.stdout.decode(errors="replace"),
            "stderr": result.stderr.decode(errors="replace")}


def interact(name, prompt, next_action, turn_limit=MAX_TURNS):
    """Feed each public observation back to a scripted offline action source."""
    if not 1 <= turn_limit <= MAX_TURNS:
        raise ValueError("Invalid terminal turn limit")
    transcript = []
    for _ in range(turn_limit):
        action = next_action(prompt, tuple(transcript))
        if action is None:
            return transcript
        transcript.append({"command": action, **observe(name, action)})
    raise ValueError("Turn limit reached before explicit submission")


def save_test_report(destination, stdout, marker, exit_code):
    _, separator, xml = stdout.rpartition(marker)
    report = {"status": "report_unavailable", "pytest_exit_code": exit_code,
              "checks": [], "counts": None, "passed_fraction": None}
    if separator and xml.strip():
        (destination / "verifier-junit.xml").write_bytes(xml)
        try:
            cases = ElementTree.fromstring(xml).iter("testcase")
            counts = dict.fromkeys(("passed", "failed", "skipped", "errored"), 0)
            for case in cases:
                outcome = next((value for tag, value in (("error", "errored"),
                               ("failure", "failed"), ("skipped", "skipped"))
                                if case.find(tag) is not None), "passed")
                name = case.attrib["name"]
                module = case.get("classname")
                identity = f"{module}::{name}" if module else name
                report["checks"].append({"id": identity, "outcome": outcome})
                counts[outcome] += 1
            executed = counts["passed"] + counts["failed"]
            report.update(status="recorded", counts=counts,
                          passed_fraction=counts["passed"] / executed if executed else None)
        except (ElementTree.ParseError, KeyError):
            report["checks"].clear()
    (destination / "verifier-checks.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    return report


def verify(task, artifact, data, public_context=None, extra_outputs=None, *, report_dir=None):
    with tempfile.TemporaryDirectory() as directory:
        tests = task / "tests" / "test_outputs.py"
        mounts = ["--mount", f"type=bind,source={tests},target=/tests/test_outputs.py,readonly"]
        for filename in PRIVATE_VERIFIER_FILES.get(task.name, ()):
            mounts += ["--mount", f"type=bind,source={task / 'tests' / filename},target=/app/{filename},readonly"]
        for source, target in VERIFIER_INPUTS.get(task.name, {}).items():
            mounts += ["--mount", f"type=bind,source={task / 'tests' / source},target={target},readonly"]
        for filename in PUBLIC_VERIFIER_FILES.get(task.name, ()):
            content = (public_context or {}).get(filename)
            if content is not None:
                path = Path(directory) / filename
                path.write_bytes(content)
                mounts += ["--mount", f"type=bind,source={path},target=/app/{filename},readonly"]
        if task.name == "cobol-modernization":
            # The official verifier mutates public data. Seed a fresh evaluator-only directory.
            fixture = Path(directory) / "public-fixtures"
            fixture.mkdir()
            with workspace(task_image(task)) as pristine:
                for name in ("src", "data"):
                    docker("cp", f"{pristine}:/app/{name}", str(fixture / name))
            mounts += ["--mount", f"type=bind,source={fixture},target=/app"]
        candidates = {artifact: data, **(extra_outputs or {})}
        for filename, content in candidates.items():
            if filename not in (artifact, *EXTRA_OUTPUTS.get(task.name, ())):
                raise ValueError("Unexpected Terminal-Bench output")
            if content is not None:
                candidate = Path(directory) / filename
                candidate.write_bytes(content)
                mounts += ["--mount", f"type=bind,source={candidate},target=/app/{filename},readonly"]
        name = "anote-offline-verify-" + uuid4().hex
        command = ["python", "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "/tests/test_outputs.py"]
        if report_dir is not None:
            marker = "\nREPORT-" + uuid4().hex + "\n"
            command = ["sh", "-c",
                       '"$@" --junitxml=/tmp/verifier.xml; status=$?; '
                       'printf "%s" "$REPORT_MARKER"; cat /tmp/verifier.xml; exit "$status"',
                       "verifier", *command]
            mounts += ["--env", f"REPORT_MARKER={marker}"]
        try:
            result = docker("run", "--rm", "--name", name, *OPTIONS, *mounts, "--user", "65534:65534",
                            "--workdir", "/app", local_image_id(VERIFIER_IMAGES.get(task.name, IMAGE)),
                            *command, timeout=120 if task.name == "schemelike-metacircular-eval" else 35)
        except subprocess.TimeoutExpired:
            docker("rm", "-f", name)
            raise
        except subprocess.CalledProcessError as exc:
            stdout = exc.stdout
            if report_dir is not None:
                save_test_report(report_dir, stdout, marker.encode(), exc.returncode)
                stdout = stdout.partition(marker.encode())[0]
            if exc.returncode != 1 or b"failed" not in stdout:
                raise
            return False
        if report_dir is not None:
            save_test_report(report_dir, result.stdout, marker.encode(), 0)
        return True


def task_image(task):
    if task.name not in TASKS:
        raise ValueError("Terminal task has no reviewed adapter configuration")
    config = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))
    image = DERIVED_IMAGES.get(task.name, config["environment"]["docker_image"])
    try:
        return local_image_id(image)
    except subprocess.CalledProcessError:
        if task.name in DERIVED_IMAGES:
            raise
        return local_image_id(f"anote-terminal-local/{task.name}:pinned")


def prepare_image(task):
    """Stage one reviewed task image outside generation or verification."""
    try:
        return task_image(task)
    except subprocess.CalledProcessError:
        if task.name in DERIVED_IMAGES:
            raise
    config = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))["environment"]
    try:
        docker("pull", "--platform", "linux/amd64", config["docker_image"],
               timeout=config.get("build_timeout_sec", 600))
    except subprocess.CalledProcessError:
        tag = f"anote-terminal-local/{task.name}:pinned"
        docker("build", "--platform", "linux/amd64", "-t", tag, str(task / "environment"),
               timeout=config.get("build_timeout_sec", 600))
    return task_image(task)


def read_artifact(name, task_id):
    return read_output(name, TASKS[task_id])


def verifier_context(name, task_id):
    return {filename: read_output(name, filename) for filename in PUBLIC_VERIFIER_FILES.get(task_id, ())}


def read_output(name, filename):
    path = f"/app/{filename}"
    data = docker("exec", "--user", "65534:65534", name, "sh", "-c",
                  'if test -f "$1" && test ! -L "$1"; then head -c 1048577 "$1"; fi',
                  "artifact", path).stdout
    if len(data) > 1048576:
        raise ValueError("Terminal artifact exceeds the offline export limit")
    return data or None


def control(task):
    artifact = TASKS[task.name]
    image_id = task_image(task)
    prompt = (task / "instruction.md").read_text(encoding="utf-8")
    with workspace(image_id) as name:
        def next_action(instruction, history):
            if not instruction.strip():
                raise ValueError("Task instruction is empty")
            if not history:
                return ('test ! -e /tests && test ! -e /solution && '
                        'test -z "${OPENAI_API_KEY+x}" && test "$(id -u)" = 65534 && '
                        'printf offline > /app/.control && ls -a /app')
            if len(history) == 1:
                return "cat /app/.control"
            return None

        trace = interact(name, prompt, next_action)
        if [step["exit"] for step in trace] != [0, 0] or trace[-1]["stdout"] != "offline":
            raise RuntimeError("Public state or isolation control failed")
        if any(observe(name, f"test ! -e /app/{filename}")["exit"] != 0
               for filename in (artifact, *EXTRA_OUTPUTS.get(task.name, ()))):
            raise RuntimeError("Fresh generation image already contains the answer artifact")
    with workspace(image_id) as name:
        solution = (task / "solution" / "solve.sh").read_text(encoding="utf-8")
        if task.name == "cobol-modernization":
            install = "apt-get update && apt-get install -y gnucobol3"
            if solution.count(install) != 1:
                raise ValueError("Unexpected COBOL reference dependency setup")
            solution = solution.replace(install, "command -v cobc")
        if task.name == "raman-fitting":
            install = "pip install scipy==1.16.0 numpy==2.3.1"
            if solution.count(install) != 1:
                raise ValueError("Unexpected pinned reference dependency setup")
            solution = solution.replace(install, "python -c 'import numpy, scipy; "
                'assert numpy.__version__ == "2.3.1" and scipy.__version__ == "1.16.0"' + "'")
        if task.name in REFERENCE_SETUP:
            lines = solution.splitlines(keepends=True)
            for command in REFERENCE_SETUP[task.name]:
                matches = [i for i, line in enumerate(lines) if line.strip() == command]
                if len(matches) != 1:
                    raise ValueError("Unexpected upstream reference dependency setup")
                lines[matches[0]] = ":\n"
            solution = "".join(lines)
        # Only this evaluator-owned fixture execution receives the reference solution.
        if task.name == "regex-chess":
            # The upstream script exceeds the Windows process command-line limit.
            docker("exec", "-i", "--user", "65534:65534", name, "bash", "-s",
                   input_bytes=solution.encode("utf-8"), timeout=60)
        else:
            docker("exec", "--user", "65534:65534", name, "bash", "-c", solution, timeout=60)
        data = read_artifact(name, task.name)
        context = verifier_context(name, task.name)
        extra = {filename: read_output(name, filename) for filename in EXTRA_OUTPUTS.get(task.name, ())}
    positive = verify(task, artifact, data, context, extra)
    negative = verify(task, artifact, None, context)
    if not positive or negative:
        raise RuntimeError(f"Verifier controls failed for {task.name}")
    return {"task": task.name, "image": image_id, "state_round_trip": True,
            "positive": positive, "no_submission_passed": negative}


def check_revision(dataset):
    root = dataset.resolve(strict=True)
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                                       text=True).strip()
    if revision != TERMINAL_REV:
        raise ValueError("Dataset revision differs from the reviewed Terminal-Bench 2.0 pin")
    subprocess.run(["git", "-C", str(root), "diff", "--quiet", "HEAD", "--", *TASKS],
                   check=True)
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    args = parser.parse_args()
    root = check_revision(args.dataset)
    for task_id in (tid for tid in TASKS if tid not in EXPANSION_CANDIDATES):
        print(json.dumps(control(root / task_id)), flush=True)


if __name__ == "__main__":
    main()

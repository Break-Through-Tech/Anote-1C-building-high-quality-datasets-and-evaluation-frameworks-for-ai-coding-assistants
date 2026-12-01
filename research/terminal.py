"""Run the reviewed regex-log task's upstream tests in a separate offline container."""
import json
from subprocess import CalledProcessError, TimeoutExpired
from uuid import uuid4

from .sandbox import IMAGE, docker

ALLOWED_TASK = "regex-log"
OUTPUT = "regex.txt"


def verify_regex(task_id, verifier, output_dir, timeout=35):
    if task_id != ALLOWED_TASK or verifier.parent.name != ALLOWED_TASK:
        raise ValueError("This adapter only supports the reviewed regex-log pilot task")
    candidate = output_dir / OUTPUT
    mount = ["--mount", f"type=bind,source={candidate.resolve()},target=/app/{OUTPUT},readonly"]
    name = "anote-verifier-" + uuid4().hex
    options = (
        "--rm", "--name", name, "--pull", "never", "--network", "none",
        "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--pids-limit", "64", "--memory", "512m", "--cpus", "1", "--user", "65534:65534",
        "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m,mode=1777", "--workdir", "/app",
        "--mount", f"type=bind,source={verifier.resolve()},target=/tests,readonly",
    )
    marker = "\n--- official pytest report ---\n"
    try:
        result = docker("run", *options, *(mount if candidate.is_file() else []), IMAGE,
                        "sh", "-c", 'python -B -m pytest -p no:cacheprovider -rA '
                        '--ctrf /tmp/ctrf.json /tests/test_outputs.py; code=$?; '
                        'printf "\\n--- official pytest report ---\\n"; cat /tmp/ctrf.json; exit "$code"',
                        timeout=timeout)
    except CalledProcessError as exc:
        if exc.returncode != 1:
            raise RuntimeError(exc.stderr.decode(errors="replace")) from exc
        result = exc
    except TimeoutExpired:
        # The candidate regex can consume all verifier time on adversarial input.
        try:
            docker("rm", "-f", name)
        except CalledProcessError as exc:
            if b"No such container" not in exc.stderr:
                raise
        return {"completion": False, "status": "verifier_timeout", "stdout": "", "stderr": ""}
    stdout, separator, report = result.stdout.decode(errors="replace").partition(marker)
    if not separator or not report.strip():
        raise RuntimeError("Terminal-Bench verifier did not produce its test report")
    return {"completion": result.returncode == 0, "status": "official_tests",
            "stdout": stdout, "ctrf": json.loads(report),
            "stderr": result.stderr.decode(errors="replace")}

"""Bounded offline Python for reviewed file-generation tasks."""
from pathlib import PurePosixPath
import subprocess
from uuid import uuid4

IMAGE = "anote-research-files:1"
MAX_FILE_BYTES = 16 * 1024 * 1024
READ_OUTPUT = """
import os
import stat
import sys
limit = int(sys.argv[1])
parent = os.open(sys.argv[2], os.O_DIRECTORY | os.O_NOFOLLOW)
try:
    for part in sys.argv[3:-1]:
        child = os.open(part, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        os.close(parent)
        parent = child
    fd = os.open(sys.argv[-1], os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, 'rb') as stream:
        st = os.fstat(stream.fileno())
        if stat.S_ISREG(st.st_mode) and 0 < st.st_size <= limit:
            data = stream.read(limit + 1)
            if len(data) <= limit:
                sys.stdout.buffer.write(data)
except (FileNotFoundError, NotADirectoryError):
    pass
except OSError as exc:
    import errno
    if exc.errno != errno.ELOOP:
        raise
finally:
    os.close(parent)
"""


def docker(*args, timeout=30, input_bytes=None):
    return subprocess.run(["docker", *args], capture_output=True, check=True, timeout=timeout,
                          input=input_bytes)


def local_image_id(image):
    try:
        return docker("image", "inspect", "--format", "{{.Id}}", image).stdout.decode().strip()
    except subprocess.CalledProcessError:
        ids = set(docker("image", "ls", "--no-trunc", "--filter", f"reference={image}",
                         "--format", "{{.ID}}").stdout.decode().split())
        if len(ids) != 1:
            raise
        return docker("image", "inspect", "--format", "{{.Id}}", ids.pop()).stdout.decode().strip()


def read_result(container, filename, work="/work"):
    relative = PurePosixPath(filename)
    if (not relative.parts or relative.is_absolute() or ".." in relative.parts
            or "\\" in filename or ":" in filename):
        raise ValueError("Invalid output path")
    return docker("exec", container, "python", "-I", "-B", "-c", READ_OUTPUT,
                  str(MAX_FILE_BYTES), work, *relative.parts).stdout or None


def execute(code_path, inputs, output_dir, names, seconds=90, work="/work"):
    """Execute reviewed-task model code once with a fresh temporary filesystem.

    The only host mounts are the explicit, staged read-only input directory and
    the candidate itself. The caller must stage the generation-visible files.
    """
    if not 1 <= seconds <= 180 or work not in ("/work", "/app"):
        raise ValueError("Unsupported execution timeout or working directory")
    name = "anote-files-" + uuid4().hex
    output_dir.mkdir(parents=True, exist_ok=True)
    if any(output_dir.iterdir()):
        raise ValueError("A trial requires an empty output folder")
    options = (
        "--pull", "never", "--network", "none", "--read-only", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--pids-limit", "96", "--memory", "1024m",
        "--cpus", "1", "--user", "65534:65534", "--tmpfs",
        f"{work}:rw,noexec,nosuid,nodev,size=64m,mode=1777", "--tmpfs",
        "/tmp:rw,noexec,nosuid,nodev,size=32m,mode=1777",
        "--mount", f"type=bind,source={inputs.resolve()},target=/inputs,readonly",
        "--mount", f"type=bind,source={code_path.resolve()},target=/candidate.py,readonly",
        "--env", "HOME=/tmp", "--env", "OPENBLAS_NUM_THREADS=1",
        "--log-driver", "none", "--workdir", work,
    )
    # A sleeping supervisor keeps /work intact while the parent collects artifacts.
    try:
        docker("run", "-d", "--name", name, *options, local_image_id(IMAGE), "sleep", str(seconds + 120))
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(exc.stderr.decode(errors="replace").strip()) from exc
    try:
        try:
            result = docker("exec", name, "sh", "-c",
                            "ulimit -f 16384; python -I -B /candidate.py >/tmp/stdout 2>/tmp/stderr",
                            timeout=seconds)
        except subprocess.TimeoutExpired:
            return {"status": "timeout"}
        except subprocess.CalledProcessError as exc:
            result = exc
        for filename in names:
            content = read_result(name, filename, work)
            if content is not None:
                destination = output_dir / filename
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as handle:
                    handle.write(content)
        logs = docker("exec", name, "sh", "-c", "head -c 16000 /tmp/stdout; head -c 16000 /tmp/stderr >&2")
        return {"status": "ok" if result.returncode == 0 else "script_error",
                "stdout": logs.stdout.decode(errors="replace"),
                "stderr": logs.stderr.decode(errors="replace")}
    finally:
        docker("rm", "-f", name)

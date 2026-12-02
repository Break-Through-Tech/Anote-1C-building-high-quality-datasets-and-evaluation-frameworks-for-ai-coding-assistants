"""Download pinned upstream assets to a local, ignored cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
from urllib.parse import quote

HF = {
    "job-bench": ("JobBench/job-bench", "d43a66575635da0d3f6cb9a20976dc1a60f3ffc9"),
    "aa-briefcase-lite": ("ArtificialAnalysis/AA-Briefcase-Lite", "4dec557b47d43867a1648c0974db1d8208c8b677"),
}
TERMINAL_URL = "https://github.com/harbor-framework/terminal-bench-2.git"
TERMINAL_REV = "69671fbaac6d67a7ef0dfec016cc38a64ef7a77c"
CACHE = Path(".benchmark-cache")


def curl(url, *options):
    return subprocess.check_output(["curl.exe" if os.name == "nt" else "curl",
                                    "-fLsS", "--retry", "2", "--max-time", "180", *options, url])


def retrieve_hf(root, name):
    repo, revision = HF[name]
    target = root / name
    target.mkdir(parents=True, exist_ok=True)
    base = "https://huggingface.co"
    metadata = json.loads(curl(f"{base}/api/datasets/{repo}/revision/{revision}"))
    if metadata["sha"] != revision:
        raise ValueError(f"Unexpected revision for {repo}")
    paths = sorted(item["rfilename"] for item in metadata["siblings"]
                   if name != "job-bench" or not item["rfilename"].startswith(("dataset_easy/", "easy.parquet")))

    def fetch(relative):
        parts = relative.split("/")
        if any(part in ("", ".", "..") or ":" in part or "\\" in part for part in parts):
            raise ValueError(f"Invalid repository path: {relative}")
        dest = target.joinpath(*parts)
        if dest.is_file() and dest.stat().st_size:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        partial = dest.with_name(dest.name + ".partial")
        curl(f"{base}/datasets/{repo}/resolve/{revision}/{quote(relative)}", "-o", str(partial))
        if not partial.stat().st_size:
            raise ValueError("Empty download")
        partial.replace(dest)

    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {path: pool.submit(fetch, path) for path in paths}
        failures = {}
        for path, future in futures.items():
            try:
                future.result()
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                failures[path] = str(exc)
    manifest = {"source": repo, "revision": revision, "files": paths, "failures": failures}
    (target / "_download.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{name}: {len(paths) - len(failures)}/{len(paths)} downloaded", flush=True)
    return not failures


def retrieve_terminal(root):
    target = root / "terminal-bench-2"
    target.mkdir(parents=True, exist_ok=True)
    command = ["git", "-C", str(target)]
    if not (target / ".git").is_dir():
        subprocess.run([*command, "init"], check=True)
    head = subprocess.run([*command, "rev-parse", "--verify", "HEAD"], capture_output=True, text=True)
    if head.returncode == 0:
        if head.stdout.strip() != TERMINAL_REV:
            raise ValueError(f"Unexpected Terminal-Bench revision: {head.stdout.strip()}")
        return True
    subprocess.run([*command, "fetch", "--depth=1", TERMINAL_URL, TERMINAL_REV], check=True, timeout=240)
    subprocess.run([*command, "checkout", "--detach", "FETCH_HEAD"], check=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("benchmark", nargs="*")
    parser.add_argument("--root", type=Path, default=CACHE)
    args = parser.parse_args()
    selected = args.benchmark or ["terminal-bench-2", *HF]
    if set(selected) - {"terminal-bench-2", *HF}:
        parser.error("Unknown benchmark")
    succeeded = True
    for name in selected:
        try:
            complete = retrieve_hf(args.root, name) if name in HF else retrieve_terminal(args.root)
            succeeded = succeeded and complete
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            print(f"{name}: {exc}", flush=True)
            succeeded = False
    return 0 if succeeded else 1


if __name__ == "__main__":
    raise SystemExit(main())

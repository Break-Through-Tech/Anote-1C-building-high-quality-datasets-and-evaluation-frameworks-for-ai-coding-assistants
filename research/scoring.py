"""Independently inspect deliverables and aggregate blind criterion decisions."""
from collections import defaultdict
import csv
import json
from pathlib import PurePosixPath
import re
import sqlite3
from statistics import mean
import subprocess
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree

from .evidence import MAX_EXPANDED_BYTES


def inspect_file(path):
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".docx", ".pptx"}:
        with ZipFile(path) as archive:
            if sum(member.file_size for member in archive.infolist()) > MAX_EXPANDED_BYTES:
                return False
    if suffix == ".xlsx":
        from openpyxl import load_workbook
        from openpyxl.utils.exceptions import InvalidFileException
        try:
            workbook = load_workbook(path, read_only=True)
        except (InvalidFileException, SyntaxError):
            return False
        try:
            return bool(workbook.sheetnames)
        finally:
            workbook.close()
    if suffix in {".docx", ".pptx"}:
        with ZipFile(path) as archive:
            part = "word/document.xml" if suffix == ".docx" else "ppt/presentation.xml"
            expected = "document" if suffix == ".docx" else "presentation"
            root = ElementTree.fromstring(archive.read(part))
            if suffix == ".pptx" and not any(node.tag.endswith("}sldId") for node in root.iter()):
                return False
            return root.tag.endswith("}" + expected) and archive.testzip() is None
    if suffix == ".pdf":
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
        try:
            return len(PdfReader(path).pages) > 0
        except PdfReadError:
            return False
    if suffix == ".mp4":
        try:
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=codec_type:format=format_name",
                 "-of", "json", str(path.resolve())],
                check=True, capture_output=True, text=True, timeout=10,
            )
        except subprocess.CalledProcessError:
            return False
        content = json.loads(result.stdout)
        return ("mp4" in content.get("format", {}).get("format_name", "").split(",")
                and bool(content.get("streams")))
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            nonempty = False
            for row in csv.reader(stream, strict=True):
                nonempty = nonempty or any(row)
            return nonempty
    if suffix == ".ipynb":
        notebook = json.loads(path.read_text(encoding="utf-8-sig"))
        return (isinstance(notebook, dict) and notebook.get("nbformat") == 4
                and isinstance(notebook.get("cells"), list)
                and any(isinstance(cell, dict) and cell.get("cell_type") == "code" and cell.get("source")
                        for cell in notebook["cells"]))
    if suffix == ".sql":
        content = path.read_text(encoding="utf-8-sig")
        query = re.match(r"\s*(?:(?:--[^\n]*\n|/\*.*?\*/)\s*)*(?:SELECT|WITH)\b",
                         content, re.IGNORECASE | re.DOTALL)
        return query is not None and "\0" not in content and sqlite3.complete_statement(content)
    if suffix in {".tex", ".txt", ".md", ".srt", ".json"}:
        content = path.read_text(encoding="utf-8-sig")
        if suffix == ".srt":
            return bool(re.search(r"\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}", content))
        if suffix == ".tex":
            return "\\begin{document}" in content and "\\end{document}" in content
        if suffix == ".json":
            json.loads(content)
        return bool(content.strip()) and "\0" not in content
    raise NotImplementedError(f"No completion verifier for {suffix}")


def verify(output_dir, required, *, alternatives=()):
    if not required or len(set(required)) != len(required):
        raise ValueError("Expected a nonempty unique deliverable list")
    results = {}
    for filename in required:
        relative = PurePosixPath(filename)
        if relative.is_absolute() or ".." in relative.parts or "\\" in filename or ":" in filename:
            raise ValueError(f"Unsafe deliverable name: {filename}")
        path = output_dir.joinpath(*relative.parts)
        if not path.resolve().is_relative_to(output_dir.resolve()) or path.is_symlink():
            results[filename] = "unsafe_path"
        elif not path.is_file():
            results[filename] = "missing"
        elif not path.stat().st_size:
            results[filename] = "empty"
        else:
            try:
                results[filename] = "pass" if inspect_file(path) else "invalid_format"
            except FileNotFoundError:
                raise
            except (OSError, ValueError, KeyError, BadZipFile, ElementTree.ParseError, csv.Error):
                results[filename] = "invalid_format"
    if alternatives:
        if len(set(alternatives)) < 2 or not set(alternatives) <= set(required):
            raise ValueError("Conditional outputs must be distinct allowed filenames")
        conditional = [results[name] for name in alternatives]
        return (all(value == "pass" for name, value in results.items() if name not in alternatives)
                and conditional.count("pass") == 1 and conditional.count("missing") == len(conditional) - 1), results
    return all(result == "pass" for result in results.values()), results


def job_scores(criteria, outcomes):
    decisions = {result["id"]: result["pass"] for result in outcomes}
    if (len(decisions) != len(outcomes) or set(decisions) != {criterion["id"] for criterion in criteria}
            or not all(type(value) is bool for value in decisions.values()) or not criteria):
        raise ValueError("Judge must return one boolean per criterion")
    items = defaultdict(list)
    weights = {}
    for criterion in criteria:
        items[criterion["item"]].append(decisions[criterion["id"]])
        weights[criterion["item"]] = criterion["weight"]
    total = sum(weights.values())
    if total <= 0 or any(weight < 0 for weight in weights.values()):
        raise ValueError("Invalid rubric weights")
    return mean(decisions.values()), sum(weights[key] * mean(value) for key, value in items.items()) / total

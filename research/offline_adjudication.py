"""Add workbook diagnostics and independent scoring forms to a blinded review."""

import argparse
import json
from pathlib import Path
import shutil
from zipfile import ZipFile
from xml.etree import ElementTree

from .evidence import MAX_EXPANDED_BYTES


def workbook_diagnostics(path):
    from openpyxl import load_workbook

    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    workbook = load_workbook(path, read_only=True, keep_links=False)
    try:
        with ZipFile(path) as archive:
            if sum(item.file_size for item in archive.infolist()) > MAX_EXPANDED_BYTES:
                raise ValueError(f"Workbook exceeds evidence limit: {path.name}")
            result = {}
            for sheet in workbook:
                xml = ElementTree.fromstring(archive.read(sheet._worksheet_path))
                formulas = []
                for cell in xml.iter(ns + "c"):
                    formula = cell.find(ns + "f")
                    if formula is None:
                        continue
                    cached = cell.findtext(ns + "v") or None
                    formulas.append({"cell": cell.get("r"), "formula": formula.text,
                                     "shared_formula_index": formula.get("si"),
                                     "cached_value": cached, "cell_type": cell.get("t", "n")})
                result[sheet.title] = {"state": sheet.sheet_state, "formulas": formulas}
            return result
    finally:
        workbook.close()


def prepare(source, destination):
    records = json.loads((source / "review.json").read_text(encoding="utf-8"))["sample"]
    if not records:
        raise ValueError("No blinded submissions to review")
    destination.mkdir(parents=True)
    for entry in records:
        review_id = entry["review_id"]
        if len(review_id) != 12 or any(c not in "0123456789abcdef" for c in review_id):
            raise ValueError("Invalid blinded review ID")
        target = destination / review_id
        target.mkdir()
        for name in entry["provided_deliverables"]:
            if name != Path(name).name:
                raise ValueError("Invalid deliverable filename")
            artifact = target / name
            shutil.copyfile(source / review_id / name, artifact)
            if artifact.suffix.lower() == ".xlsx":
                evidence = workbook_diagnostics(artifact)
                (target / (name + ".formulas.json")).write_text(
                    json.dumps(evidence, indent=2, ensure_ascii=False), encoding="utf-8")
        form = {"review_id": review_id, "reviewer": None, "completion": None,
                "outcomes": [{"criterion_id": c.get("check_id") or c["id"],
                              "verdict": None, "evidence_location": None, "rationale": None}
                             for c in entry["criteria"]]}
        (target / "scorecard.json").write_text(json.dumps(form, indent=2), encoding="utf-8")
    shutil.copyfile(source / "review.json", destination / "review.json")
    (destination / "README.md").write_text(
        "# Independent full-artifact review\n\n"
        "Give each reviewer a separate packet. Open the original files and apply the criteria "
        "in review.json. Use pass, fail, or insufficient evidence and cite exact locations. "
        "Recalculate a copy if needed and record the application and version. A cached value "
        "may be absent or stale. Formula metadata does not establish recalculation or layout. "
        "Check whether ABC classification actually affects reorder decisions, and cite exact "
        "wording when assessing language. Lock both review copies before adjudicating "
        "disagreements or inspecting the model verdicts and condition mapping.\n", encoding="utf-8")
    return len(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(f"Prepared {prepare(args.source, args.destination)} blinded submissions")

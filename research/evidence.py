"""Extract reviewable evidence from the pilot's workbook and Word deliverables."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

MAX_EXPANDED_BYTES = 24 * 1024 * 1024
MAX_CELLS = 100_000


def artifact_evidence(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in {".xlsx", ".docx"}:
        raise NotImplementedError(f"Unsupported pilot evidence format: {suffix}")
    with ZipFile(path) as archive:
        if sum(member.file_size for member in archive.infolist()) > MAX_EXPANDED_BYTES:
            raise ValueError("Artifact exceeds the bounded evidence parser size")
        if suffix == ".docx":
            return word_evidence(archive)
    return workbook_evidence(path)


def word_evidence(archive):
    # Include table paragraphs and record tracked changes as separate segments.
    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = ElementTree.fromstring(archive.read("word/document.xml"))
    output = []
    for paragraph in root.iter(namespace + "p"):
        tokens = []
        for node in paragraph.iter():
            if node.tag == namespace + "t" and node.text:
                tokens.append(node.text)
            elif node.tag == namespace + "delText" and node.text:
                tokens.append("[deleted: " + node.text + "]")
        if tokens:
            output.append("".join(tokens))
    return {"paragraphs_including_table_cells": output}


def workbook_evidence(path):
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=False, data_only=False, keep_links=False)
    try:
        sheets = {}
        remaining = MAX_CELLS
        for sheet in workbook:
            cells = {"cells": {}, "column_widths": {},
                     "merged_ranges": sorted(map(str, sheet.merged_cells.ranges))}
            if sheet.max_row is None or sheet.max_column is None:
                raise ValueError(f"Workbook sheet has no declared dimensions: {sheet.title}")
            remaining -= sheet.max_row * sheet.max_column
            if remaining < 0:
                raise ValueError("Workbook exceeds the bounded evidence parser cell count")
            for row in sheet.rows:
                for cell in row:
                    if cell.value is not None:
                        cells["cells"][cell.coordinate] = {
                            "value": str(cell.value), "type": cell.data_type,
                            "format": cell.number_format,
                        }
            cells["column_widths"] = {
                name: {"width": dimension.width, "hidden": dimension.hidden}
                for name, dimension in sheet.column_dimensions.items()
            }
            sheets[sheet.title] = cells
        return {"sheets": sheets}
    finally:
        workbook.close()

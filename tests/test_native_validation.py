from zipfile import ZipFile

import pytest

from research.scoring import verify


@pytest.mark.parametrize(("filename", "content"), [
    ("draft.pdf", b"Draft"),
    ("broken.csv", b'header\n"unterminated'),
    ("broken.ipynb", b'{"nbformat":4,"cells":null}'),
])
def test_malformed_artifact_does_not_prevent_other_validation(tmp_path, filename, content):
    (tmp_path / filename).write_bytes(content)
    (tmp_path / "valid.csv").write_text("label,value\na,1\n", encoding="utf8")
    assert verify(tmp_path, [filename, "valid.csv"]) == (
        False, {filename: "invalid_format", "valid.csv": "pass"})


def test_malformed_ooxml_parts_are_invalid(tmp_path):
    docx = tmp_path / "broken.docx"
    with ZipFile(docx, "w") as archive:
        archive.writestr("word/document.xml", "<broken")
    xlsx = tmp_path / "broken.xlsx"
    with ZipFile(xlsx, "w") as archive:
        archive.writestr("[Content_Types].xml", "<broken")
    assert verify(tmp_path, [docx.name, xlsx.name]) == (
        False, {docx.name: "invalid_format", xlsx.name: "invalid_format"})


def test_valid_native_pdf_still_passes(tmp_path):
    from pypdf import PdfWriter

    path = tmp_path / "valid.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with path.open("wb") as stream:
        writer.write(stream)
    assert verify(tmp_path, [path.name]) == (True, {path.name: "pass"})

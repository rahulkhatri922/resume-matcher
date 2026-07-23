import io

import pytest

from app.schemas import ResumeData
from app.services import extraction, parser
from app.services.parser import _validate
from app.services.text_extract import UnsupportedFileType
from tests.conftest import SAMPLE_RESUME_TEXT


def test_heuristic_extract_fields():
    d = extraction.heuristic_extract_resume(SAMPLE_RESUME_TEXT)
    assert d["name"] == "Jane Doe"
    assert d["email"] == "jane.doe@example.com"
    assert "415" in d["phone"]
    assert "python" in d["skills"]
    assert "fastapi" in d["skills"]
    assert len(d["experience"]) == 2
    assert d["experience"][0]["role"] == "Senior Software Engineer"
    assert d["experience"][0]["company"] == "Acme Corp"
    assert d["experience"][0]["duration"] == "2020-2023"
    assert d["experience"][0]["description"]
    assert len(d["education"]) == 1
    assert d["education"][0]["degree"].startswith("B.S.")
    assert d["education"][0]["year"] == "2017"
    assert "backend engineer" in d["summary"].lower()


def test_parse_resume_txt_end_to_end():
    data, raw = parser.parse_resume(SAMPLE_RESUME_TEXT.encode(), "resume.txt")
    assert isinstance(data, ResumeData)
    assert data.name == "Jane Doe"
    assert data.experience[0].company == "Acme Corp"
    assert raw.strip()


def test_parse_docx():
    docx = pytest.importorskip("docx")
    document = docx.Document()
    for line in SAMPLE_RESUME_TEXT.split("\n"):
        document.add_paragraph(line)
    buf = io.BytesIO()
    document.save(buf)
    data, _raw = parser.parse_resume(buf.getvalue(), "resume.docx")
    assert data.name == "Jane Doe"
    assert "python" in data.skills


def test_parse_pdf():
    fitz = pytest.importorskip("fitz")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(
        fitz.Rect(50, 50, 545, 780), SAMPLE_RESUME_TEXT, fontsize=10, fontname="helv"
    )
    content = doc.tobytes()
    doc.close()
    data, _raw = parser.parse_resume(content, "resume.pdf")
    assert data.name == "Jane Doe"
    assert "python" in data.skills


def test_unsupported_file_type():
    with pytest.raises(UnsupportedFileType):
        parser.parse_resume(b"nope", "resume.rtf")


def test_lenient_validation():
    data = _validate(
        {
            "name": "X",
            "skills": ["a", "b"],
            "experience": [{"company": "C"}, "junk"],
            "education": [{}],
            "summary": "s",
        }
    )
    assert data.name == "X"
    assert data.experience[0].company == "C"
    assert data.education[0].institution == ""

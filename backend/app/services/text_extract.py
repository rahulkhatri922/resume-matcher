"""Extract raw text from PDF (PyMuPDF) and DOCX (python-docx)."""
import io


class UnsupportedFileType(Exception):
    pass


def extract_text(content: bytes, filename: str) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _extract_pdf(content)
    if name.endswith(".docx"):
        return _extract_docx(content)
    if name.endswith(".txt"):
        return content.decode("utf-8", "replace")
    raise UnsupportedFileType(f"Unsupported file type: {filename!r} (use .pdf or .docx)")


def _extract_pdf(content: bytes) -> str:
    import fitz  # PyMuPDF, imported lazily

    parts = []
    with fitz.open(stream=content, filetype="pdf") as doc:
        for page in doc:
            parts.append(page.get_text())
    return "\n".join(parts)


def _extract_docx(content: bytes) -> str:
    from docx import Document

    document = Document(io.BytesIO(content))
    return "\n".join(p.text for p in document.paragraphs)

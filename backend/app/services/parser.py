"""Resume parser: raw text -> structured, Pydantic-validated ResumeData."""
import logging
from typing import Tuple

from ..schemas import Education, Experience, ResumeData
from . import extraction, text_extract

logger = logging.getLogger(__name__)


def _validate(data: dict) -> ResumeData:
    """Coerce a (possibly messy) extraction dict into a valid ResumeData."""
    try:
        return ResumeData(**data)
    except Exception:  # noqa: BLE001 - fall back to a lenient field-by-field build
        logger.warning("Strict ResumeData validation failed; coercing leniently.")

        def _experiences(items):
            out = []
            for e in items or []:
                if isinstance(e, dict):
                    out.append(
                        Experience(
                            company=str(e.get("company", "")),
                            role=str(e.get("role", "")),
                            duration=str(e.get("duration", "")),
                            description=str(e.get("description", "")),
                        )
                    )
            return out

        def _education(items):
            out = []
            for e in items or []:
                if isinstance(e, dict):
                    out.append(
                        Education(
                            institution=str(e.get("institution", "")),
                            degree=str(e.get("degree", "")),
                            year=str(e.get("year", "")),
                        )
                    )
            return out

        return ResumeData(
            name=str(data.get("name", "")),
            email=str(data.get("email", "")),
            phone=str(data.get("phone", "")),
            skills=[str(s) for s in (data.get("skills") or []) if str(s).strip()],
            experience=_experiences(data.get("experience")),
            education=_education(data.get("education")),
            summary=str(data.get("summary", "")),
        )


def parse_resume(content: bytes, filename: str) -> Tuple[ResumeData, str]:
    """Extract text, run structured extraction, validate. Returns (data, raw_text)."""
    raw_text = text_extract.extract_text(content, filename)
    extracted = extraction.extract_resume(raw_text)
    return _validate(extracted), raw_text

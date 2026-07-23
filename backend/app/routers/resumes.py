"""Resume upload / list / get."""
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from .. import models
from ..config import settings
from ..database import get_db
from ..schemas import ResumeData, ResumeListItem, ResumeOut
from ..services import parser
from ..services.text_extract import UnsupportedFileType

router = APIRouter(tags=["resumes"])


def _to_out(resume: models.Resume) -> ResumeOut:
    return ResumeOut(
        id=resume.id,
        created_at=resume.created_at,
        filename=resume.filename,
        data=ResumeData(**resume.data),
    )


@router.post("/resumes/upload", response_model=ResumeOut, status_code=201)
async def upload_resume(
    file: UploadFile = File(...), db: Session = Depends(get_db)
):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File too large.")
    try:
        data, raw_text = parser.parse_resume(content, file.filename or "")
    except UnsupportedFileType as exc:
        raise HTTPException(status_code=415, detail=str(exc))
    except Exception as exc:  # noqa: BLE001 - corrupt file etc.
        raise HTTPException(status_code=400, detail=f"Could not parse file: {exc}")

    resume = models.Resume(
        filename=file.filename or "",
        name=data.name,
        email=data.email,
        phone=data.phone,
        summary=data.summary,
        skills=data.skills,
        data=data.model_dump(),
        raw_text=raw_text,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return _to_out(resume)


@router.get("/resumes", response_model=List[ResumeListItem])
def list_resumes(db: Session = Depends(get_db)):
    return (
        db.query(models.Resume).order_by(models.Resume.created_at.desc()).all()
    )


@router.get("/resumes/{resume_id}", response_model=ResumeOut)
def get_resume(resume_id: str, db: Session = Depends(get_db)):
    resume = db.get(models.Resume, resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return _to_out(resume)

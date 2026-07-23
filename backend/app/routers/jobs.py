"""Job create / get / candidate ranking."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..schemas import CandidateRank, JobCreate, JobOut
from ..services import extraction, matcher

router = APIRouter(tags=["jobs"])


@router.post("/jobs", response_model=JobOut, status_code=201)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    if not payload.description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")
    required = extraction.extract_required_skills(payload.description)
    job = models.Job(
        title=payload.title,
        description=payload.description,
        required_skills=required,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/jobs", response_model=List[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(models.Job).order_by(models.Job.created_at.desc()).all()


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(models.Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job


@router.get("/jobs/{job_id}/candidates", response_model=List[CandidateRank])
def rank_candidates(job_id: str, db: Session = Depends(get_db)):
    job = db.get(models.Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    resumes = db.query(models.Resume).all()
    return matcher.rank_candidates(resumes, job)

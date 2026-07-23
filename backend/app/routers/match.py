"""Match a single resume against a single job."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..schemas import MatchRequest, MatchResult
from ..services import matcher

router = APIRouter(tags=["match"])


@router.post("/match", response_model=MatchResult)
def do_match(payload: MatchRequest, db: Session = Depends(get_db)):
    resume = db.get(models.Resume, payload.resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found.")
    job = db.get(models.Job, payload.job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    return matcher.match(resume, job)

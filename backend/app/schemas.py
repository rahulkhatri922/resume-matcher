"""Pydantic schemas."""
import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class Experience(BaseModel):
    company: str = ""
    role: str = ""
    duration: str = ""
    description: str = ""


class Education(BaseModel):
    institution: str = ""
    degree: str = ""
    year: str = ""


class ResumeData(BaseModel):
    """The structured extraction contract."""

    name: str = ""
    email: str = ""
    phone: str = ""
    skills: List[str] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    summary: str = ""


class ResumeOut(BaseModel):
    id: str
    created_at: datetime.datetime
    filename: str
    data: ResumeData

    model_config = {"from_attributes": True}


class ResumeListItem(BaseModel):
    id: str
    created_at: datetime.datetime
    filename: str
    name: str
    email: str
    skills: List[str]

    model_config = {"from_attributes": True}


class JobCreate(BaseModel):
    title: str = ""
    description: str


class JobOut(BaseModel):
    id: str
    created_at: datetime.datetime
    title: str
    description: str
    required_skills: List[str]

    model_config = {"from_attributes": True}


class MatchRequest(BaseModel):
    resume_id: str
    job_id: str


class MatchResult(BaseModel):
    resume_id: str
    job_id: str
    score: int  # 0-100
    semantic_similarity: float  # 0-1
    skill_coverage: float  # 0-1
    matched_skills: List[str]
    missing_skills: List[str]
    explanation: str


class CandidateRank(BaseModel):
    resume_id: str
    name: str
    filename: str
    score: int
    matched_skills: List[str]
    missing_skills: List[str]

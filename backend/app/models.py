"""ORM models."""
import datetime
import uuid

from sqlalchemy import Column, DateTime, JSON, String, Text

from .database import Base


def _uid() -> str:
    return uuid.uuid4().hex


def _utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(String, primary_key=True, default=_uid)
    created_at = Column(DateTime(timezone=True), default=_utcnow, index=True)
    filename = Column(String, default="")
    name = Column(String, default="", index=True)
    email = Column(String, default="")
    phone = Column(String, default="")
    summary = Column(Text, default="")
    skills = Column(JSON, default=list)  # list[str]
    data = Column(JSON, default=dict)    # full structured ResumeData
    raw_text = Column(Text, default="")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, default=_uid)
    created_at = Column(DateTime(timezone=True), default=_utcnow, index=True)
    title = Column(String, default="")
    description = Column(Text, default="")
    required_skills = Column(JSON, default=list)  # list[str]

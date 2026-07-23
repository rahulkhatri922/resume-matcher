"""Test config: temp SQLite DB, heuristic providers, fresh state per test."""
import os
import tempfile

_TMP = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["OPENAI_API_KEY"] = ""  # force heuristic providers

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture
def client():
    from app import models  # noqa: F401
    from app.database import Base, engine
    from app.main import app

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        yield c


SAMPLE_RESUME_TEXT = """Jane Doe
jane.doe@example.com | (415) 555-0142 | San Francisco, CA

SUMMARY
Senior backend engineer with 8 years of experience building APIs.

SKILLS
Python, FastAPI, PostgreSQL, Docker, AWS

EXPERIENCE
Senior Software Engineer — Acme Corp (2020-2023)
Led a team building a payments platform.
Software Engineer — Beta Inc (2017-2020)
Built Python microservices.

EDUCATION
B.S. Computer Science — MIT (2017)
"""

JD_TEXT = (
    "We need a backend engineer skilled in Python, FastAPI, PostgreSQL, and AWS. "
    "Experience with Docker and Kubernetes is a plus."
)

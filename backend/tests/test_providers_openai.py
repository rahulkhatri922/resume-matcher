"""OpenAI provider dispatch + graceful fallback (OpenAI calls mocked)."""
from app.config import settings
from app.services import embeddings as em
from app.services import extraction as ex


def test_extract_resume_uses_openai(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "k")
    monkeypatch.setattr(
        ex, "_chat_json",
        lambda system, user: {
            "name": "Al", "email": "a@b.com", "phone": "", "skills": ["python"],
            "experience": [], "education": [], "summary": "s",
        },
    )
    out = ex.extract_resume("some resume text")
    assert out["name"] == "Al"
    assert out["skills"] == ["python"]


def test_extract_resume_falls_back_to_heuristic(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "k")

    def boom(system, user):
        raise RuntimeError("api down")

    monkeypatch.setattr(ex, "_chat_json", boom)
    out = ex.extract_resume("Jane Doe\njane@example.com\n\nSKILLS\nPython, AWS")
    assert out["name"] == "Jane Doe"  # heuristic kicked in
    assert "python" in out["skills"]


def test_jd_skills_openai_and_fallback(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "k")
    monkeypatch.setattr(ex, "_chat_json", lambda s, u: {"skills": ["Python", "AWS"]})
    assert "python" in ex.extract_required_skills("irrelevant")

    def boom(s, u):
        raise RuntimeError("x")

    monkeypatch.setattr(ex, "_chat_json", boom)
    result = ex.extract_required_skills("looking for python and aws experience")
    assert "python" in result  # heuristic fallback


def test_embed_openai_and_fallback(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "k")
    monkeypatch.setattr(em, "_openai_embed", lambda t: [0.1, 0.2, 0.3])
    assert em.embed("x") == [0.1, 0.2, 0.3]

    def boom(t):
        raise RuntimeError("x")

    monkeypatch.setattr(em, "_openai_embed", boom)
    vec = em.embed("hello world")  # falls back to local hashed embedding
    assert len(vec) == settings.local_embed_dim

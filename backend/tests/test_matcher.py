from types import SimpleNamespace

from app.services import matcher


def _resume(rid, name, skills, text=None):
    return SimpleNamespace(
        id=rid,
        name=name,
        summary="",
        skills=skills,
        filename=f"{name}.pdf",
        raw_text=text or (name + " " + " ".join(skills)),
    )


def _job(desc, required):
    return SimpleNamespace(id="j1", description=desc, required_skills=required)


def test_match_scores_and_skill_gap():
    r = _resume(
        "r1", "Jane",
        ["python", "fastapi", "postgresql", "docker", "aws"],
        text="python fastapi postgresql docker aws backend engineer apis",
    )
    j = _job(
        "backend engineer python fastapi postgresql aws kubernetes docker",
        ["python", "fastapi", "postgresql", "aws", "kubernetes", "docker"],
    )
    result = matcher.match(r, j)
    assert 0 <= result.score <= 100
    assert "python" in result.matched_skills
    assert "kubernetes" in result.missing_skills
    assert result.skill_coverage == round(5 / 6, 4)
    assert 0.0 <= result.semantic_similarity <= 1.0
    assert result.explanation


def test_rank_candidates_sorted_desc():
    strong = _resume("r1", "Strong", ["python", "fastapi", "aws"], text="python fastapi aws")
    weak = _resume("r2", "Weak", ["java"], text="java spring hibernate")
    job = _job("python fastapi aws backend", ["python", "fastapi", "aws"])
    ranked = matcher.rank_candidates([weak, strong], job)
    assert ranked[0].name == "Strong"
    assert ranked[0].score >= ranked[1].score
    assert ranked[0].matched_skills


def test_no_required_skills_uses_semantic_only():
    r = _resume("r1", "Jane", ["python"], text="python backend engineer")
    j = _job("python backend engineer", [])
    result = matcher.match(r, j)
    assert result.skill_coverage == 0.0
    assert result.matched_skills == []
    assert 0 <= result.score <= 100

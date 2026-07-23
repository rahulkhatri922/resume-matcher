"""Job matching: semantic similarity + skill-gap analysis."""
from typing import List

from ..schemas import CandidateRank, MatchResult
from .embeddings import cosine_similarity, embed
from .skills import normalize_all

SEMANTIC_WEIGHT = 0.6
SKILL_WEIGHT = 0.4


def _resume_text(resume) -> str:
    if getattr(resume, "raw_text", ""):
        return resume.raw_text
    parts = [resume.name or "", resume.summary or ""]
    parts += list(resume.skills or [])
    return " ".join(parts)


def _score(resume, jd_embedding, required):
    sim = max(0.0, cosine_similarity(embed(_resume_text(resume)), jd_embedding))
    resume_skills = set(normalize_all(resume.skills or []))
    matched = [s for s in required if s in resume_skills]
    missing = [s for s in required if s not in resume_skills]
    coverage = len(matched) / len(required) if required else 0.0
    if required:
        score = round(100 * (SEMANTIC_WEIGHT * sim + SKILL_WEIGHT * coverage))
    else:
        score = round(100 * sim)
    return sim, coverage, matched, missing, score


def _explain(name, matched, missing, required, sim, coverage) -> str:
    who = name or "The candidate"
    msg = (
        f"{who} covers {len(matched)}/{len(required)} required skills "
        f"({round(coverage * 100)}%) with {round(sim * 100)}% semantic similarity to "
        f"the role."
    )
    if matched:
        msg += f" Strong in {', '.join(matched[:5])}."
    if missing:
        msg += f" Missing: {', '.join(missing[:5])}."
    return msg


def match(resume, job) -> MatchResult:
    required = normalize_all(job.required_skills or [])
    jd_embedding = embed(job.description or "")
    sim, coverage, matched, missing, score = _score(resume, jd_embedding, required)
    return MatchResult(
        resume_id=resume.id,
        job_id=job.id,
        score=score,
        semantic_similarity=round(sim, 4),
        skill_coverage=round(coverage, 4),
        matched_skills=matched,
        missing_skills=missing,
        explanation=_explain(resume.name, matched, missing, required, sim, coverage),
    )


def rank_candidates(resumes, job) -> List[CandidateRank]:
    required = normalize_all(job.required_skills or [])
    jd_embedding = embed(job.description or "")  # embed the JD once
    ranked = []
    for resume in resumes:
        _sim, _cov, matched, missing, score = _score(resume, jd_embedding, required)
        ranked.append(
            CandidateRank(
                resume_id=resume.id,
                name=resume.name,
                filename=resume.filename,
                score=score,
                matched_skills=matched,
                missing_skills=missing,
            )
        )
    ranked.sort(key=lambda c: c.score, reverse=True)
    return ranked

"""Structured extraction: resume fields and JD required-skills.

OpenAI (JSON mode) when a key is configured, else deterministic heuristics.
Both paths fall back to heuristics on any OpenAI error.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Dict, List

from ..config import settings
from .skills import extract_skills_from_text, normalize_all

logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\(?\+?\d[\d\s().\-]{7,}\d)")
ENTRY_RE = re.compile(r"^(?P<a>.+?)\s+[—–-]\s+(?P<b>.+?)\s*\((?P<c>[^)]+)\)\s*$")

HEADERS = {
    "SUMMARY", "OBJECTIVE", "PROFILE",
    "SKILLS", "TECHNICAL SKILLS",
    "EXPERIENCE", "WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE",
    "EDUCATION", "PROJECTS", "CONTACT",
}

RESUME_SYSTEM = """You are a precise resume parser. Extract structured data from the
resume text. Return ONLY a JSON object with these keys:
{"name": str, "email": str, "phone": str, "skills": [str],
 "experience": [{"company": str, "role": str, "duration": str, "description": str}],
 "education": [{"institution": str, "degree": str, "year": str}],
 "summary": str}
Use an empty string or empty array when a field is not present. Do not invent data."""

JD_SYSTEM = """Extract the required technical skills and technologies from this job
description. Return ONLY a JSON object: {"skills": [concise skill names]}. Include
only concrete skills/tools (languages, frameworks, databases, cloud, etc.)."""


# ---------------- heuristic ----------------
def _split_sections(lines: List[str]) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"_HEAD": []}
    current = "_HEAD"
    for line in lines:
        key = line.strip().rstrip(":").upper()
        if key in HEADERS:
            current = key
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def _section(sections, *names) -> List[str]:
    for n in names:
        if n in sections:
            return sections[n]
    return []


def _parse_entries(lines: List[str], kind: str) -> List[dict]:
    entries: List[dict] = []
    current = None
    for line in lines:
        s = line.strip()
        if not s:
            continue
        m = ENTRY_RE.match(s)
        if m:
            if current:
                entries.append(current)
            a, b, c = m.group("a").strip(), m.group("b").strip(), m.group("c").strip()
            if kind == "exp":
                current = {"role": a, "company": b, "duration": c, "description": ""}
            else:
                current = {"degree": a, "institution": b, "year": c}
        elif current is not None and kind == "exp":
            current["description"] = (current["description"] + " " + s).strip()
    if current:
        entries.append(current)
    return entries


def heuristic_extract_resume(text: str) -> dict:
    lines = text.splitlines()
    name = ""
    for line in lines:
        s = line.strip()
        if not s or EMAIL_RE.search(s) or PHONE_RE.search(s):
            continue
        name = s
        break

    email_m = EMAIL_RE.search(text)
    phone_m = PHONE_RE.search(text)
    sections = _split_sections(lines)

    skills: List[str] = []
    for line in _section(sections, "SKILLS", "TECHNICAL SKILLS"):
        for part in re.split(r"[,\n;•|]", line):
            p = part.strip()
            if p:
                skills.append(p)
    if not skills:
        skills = extract_skills_from_text(text)

    summary = " ".join(
        x.strip() for x in _section(sections, "SUMMARY", "OBJECTIVE", "PROFILE")
    ).strip()

    return {
        "name": name,
        "email": email_m.group(0) if email_m else "",
        "phone": phone_m.group(0).strip() if phone_m else "",
        "skills": normalize_all(skills),
        "experience": _parse_entries(
            _section(sections, "EXPERIENCE", "WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE"),
            "exp",
        ),
        "education": _parse_entries(_section(sections, "EDUCATION"), "edu"),
        "summary": summary,
    }


def heuristic_jd_skills(jd_text: str) -> List[str]:
    return normalize_all(extract_skills_from_text(jd_text))


# ---------------- openai ----------------
def _chat_json(system: str, user: str) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )
    return json.loads(resp.choices[0].message.content or "{}")


def openai_extract_resume(text: str) -> dict:
    return _chat_json(RESUME_SYSTEM, text[:12000])


def openai_jd_skills(jd_text: str) -> List[str]:
    data = _chat_json(JD_SYSTEM, jd_text[:8000])
    return normalize_all(data.get("skills", []))


# ---------------- dispatch ----------------
def extract_resume(text: str) -> dict:
    if settings.provider == "openai":
        try:
            return openai_extract_resume(text)
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI resume extraction failed; using heuristic: %s", exc)
    return heuristic_extract_resume(text)


def extract_required_skills(jd_text: str) -> List[str]:
    if settings.provider == "openai":
        try:
            return openai_jd_skills(jd_text)
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI JD skill extraction failed; using heuristic: %s", exc)
    return heuristic_jd_skills(jd_text)

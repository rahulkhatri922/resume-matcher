"""Skill vocabulary + keyword-based skill extraction (used by the heuristic
providers and to normalise skills for matching)."""
import re
from typing import List

# A pragmatic vocabulary of common technical skills. Multi-word entries are
# matched as phrases. Extend freely.
SKILL_VOCAB = [
    "python", "java", "javascript", "typescript", "go", "golang", "c++", "c#",
    "ruby", "rust", "php", "scala", "kotlin", "swift", "r",
    "react", "redux", "next.js", "vue", "angular", "svelte", "node.js", "express",
    "html", "css", "sass", "tailwind", "webpack", "vite", "jest", "graphql",
    "fastapi", "django", "flask", "spring", "rails", "laravel", ".net",
    "rest apis", "grpc", "microservices", "celery",
    "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "sql", "nosql",
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ansible",
    "ci/cd", "jenkins", "github actions", "gitops", "linux", "bash",
    "prometheus", "grafana", "datadog", "kafka", "rabbitmq", "spark", "airflow",
    "machine learning", "deep learning", "nlp", "computer vision",
    "pytorch", "tensorflow", "scikit-learn", "keras", "pandas", "numpy",
    "data science", "statistics", "recommendation systems",
    "figma", "agile", "scrum", "pytest", "unit testing", "tdd",
]

_VOCAB_SORTED = sorted(SKILL_VOCAB, key=len, reverse=True)


def normalize(skill: str) -> str:
    s = skill.strip().lower()
    aliases = {
        "golang": "go",
        "js": "javascript",
        "ts": "typescript",
        "postgres": "postgresql",
        "k8s": "kubernetes",
        "ml": "machine learning",
    }
    return aliases.get(s, s)


def normalize_all(skills: List[str]) -> List[str]:
    seen = []
    for s in skills:
        n = normalize(s)
        if n and n not in seen:
            seen.append(n)
    return seen


def extract_skills_from_text(text: str) -> List[str]:
    """Find known-vocabulary skills mentioned anywhere in the text."""
    low = text.lower()
    found = []
    for skill in _VOCAB_SORTED:
        # word-ish boundary that tolerates symbols like + # . /
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, low):
            n = normalize(skill)
            if n not in found:
                found.append(n)
    return found

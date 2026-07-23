"""Embeddings: OpenAI text-embedding-ada-002 when keyed, else a deterministic
local hashed bag-of-words. Plus cosine similarity."""
from __future__ import annotations

import hashlib
import logging
import math
import re
from typing import List

from ..config import settings

logger = logging.getLogger(__name__)

_TOKEN_RE = re.compile(r"[a-z0-9+.#]+")
_STOP = frozenset(
    "a an and the of to in for with on at by is are as be this that from or".split()
)


def _local_embed(text: str) -> List[float]:
    dim = settings.local_embed_dim
    counts: dict[int, float] = {}
    toks = [t for t in _TOKEN_RE.findall(text.lower()) if len(t) > 1 and t not in _STOP]
    tf: dict[str, int] = {}
    for t in toks:
        tf[t] = tf.get(t, 0) + 1
    for tok, freq in tf.items():
        bucket = int(hashlib.md5(tok.encode()).hexdigest(), 16) % dim
        counts[bucket] = counts.get(bucket, 0.0) + 1.0 + math.log(freq)
    vec = [0.0] * dim
    for b, v in counts.items():
        vec[b] = v
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _openai_embed(text: str) -> List[float]:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.embeddings.create(
        model=settings.openai_embedding_model, input=text[:8000]
    )
    return resp.data[0].embedding


def embed(text: str) -> List[float]:
    if settings.provider == "openai":
        try:
            return _openai_embed(text)
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI embedding failed; using local embeddings: %s", exc)
    return _local_embed(text or "")


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)

"""Rumour DNA: decide whether two messages carry the same underlying claim.

Two backends:
  * sentence-transformers multilingual model (USE_TRANSFORMERS=true): matches across languages.
  * character n-gram cosine (default, no extra install): matches rewordings in the same language.
"""
import math
import re
import unicodedata
from collections import Counter

from ..config import settings

_model = None
_cache: dict[str, object] = {}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[^\w\u0B80-\u0BFF\u0900-\u097F\s₹]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _ngrams(text: str, n: int = 3) -> Counter:
    t = f" {normalize(text)} "
    return Counter(t[i:i + n] for i in range(max(len(t) - n + 1, 1)))


def _load_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer  # optional dependency
        _model = SentenceTransformer(settings.embed_model)
    return _model


def vectorize(text: str):
    key = normalize(text)
    if key not in _cache:
        if settings.use_transformers:
            _cache[key] = _load_model().encode(key, normalize_embeddings=True).tolist()
        else:
            _cache[key] = _ngrams(key)
        if len(_cache) > 20000:
            _cache.clear()
    return _cache[key]


def cosine(a, b) -> float:
    if isinstance(a, Counter):
        dot = sum(v * b.get(k, 0) for k, v in a.items())
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
        return dot / (na * nb) if na and nb else 0.0
    return float(sum(x * y for x, y in zip(a, b)))


def similarity(a: str, b: str) -> float:
    return cosine(vectorize(a), vectorize(b))


def best_match(text: str, candidates: list[tuple[int, str]]):
    """candidates: [(id, text)]. Returns (id, score) of the closest one at or above the threshold, else None."""
    best = None
    v = vectorize(text)
    for cid, ctext in candidates:
        s = cosine(v, vectorize(ctext))
        if best is None or s > best[1]:
            best = (cid, s)
    if best and best[1] >= settings.match_threshold:
        return best
    return None

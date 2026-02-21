from __future__ import annotations

import hashlib
import math
import os

EMBEDDING_DIMS = 768


def _normalize(values: list[float]) -> list[float]:
    magnitude = math.sqrt(sum(v * v for v in values))
    if magnitude == 0:
        return values
    return [v / magnitude for v in values]


def _hash_embedding(text: str, dims: int = EMBEDDING_DIMS) -> list[float]:
    vector = [0.0] * dims
    if not text:
        return vector
    for token in text.split():
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % dims
        signed = (int.from_bytes(digest[4:8], "big") % 2000) / 1000.0 - 1.0
        vector[bucket] += signed
    return _normalize(vector)


def embed_code(text: str, dims: int = EMBEDDING_DIMS) -> list[float]:
    """
    Embeds code text.

    Priority:
    1) OpenAI embedding API if OPENAI_API_KEY is present.
    2) Deterministic hash embedding fallback for offline/dev use.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    if api_key:
        try:
            from openai import OpenAI  # type: ignore
        except ImportError:
            return _hash_embedding(text, dims=dims)
        try:  # pragma: no cover - external API path
            client = OpenAI(api_key=api_key)
            response = client.embeddings.create(model=model, input=text[:8000])
            vector = response.data[0].embedding
            if len(vector) != dims:
                return _normalize(vector[:dims] + [0.0] * max(0, dims - len(vector)))
            return _normalize(vector)
        except Exception:
            return _hash_embedding(text, dims=dims)
    return _hash_embedding(text, dims=dims)


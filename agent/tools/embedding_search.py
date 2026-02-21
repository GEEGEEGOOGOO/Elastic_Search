from __future__ import annotations

import os
from typing import Any

from integrations.elasticsearch_client import ElasticsearchClient, ElasticsearchClientError
from integrations.embedder import embed_code


def search_similar_prs(
    diff_text: str,
    repo_name: str,
    top_k: int = 5,
    es_client: ElasticsearchClient | None = None,
    index_name: str | None = None,
) -> list[dict[str, Any]]:
    """Find semantically similar PRs from vector store."""
    if not diff_text.strip():
        return []
    index = index_name or os.getenv("PR_HISTORY_INDEX", "pr_history")
    client = es_client or ElasticsearchClient()
    query_embedding = embed_code(diff_text[:2000])
    try:
        hits = client.knn_search(
            index_name=index,
            query_vector=query_embedding,
            top_k=top_k,
            repo_name=repo_name,
            source_fields=["pr_id", "title", "risk_level", "was_bug", "diff_summary"],
        )
    except ElasticsearchClientError:
        return []

    results: list[dict[str, Any]] = []
    for hit in hits:
        source = hit.get("_source", {})
        results.append({**source, "score": hit.get("_score", 0.0)})
    return results


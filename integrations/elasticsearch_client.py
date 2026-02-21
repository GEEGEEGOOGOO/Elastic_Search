from __future__ import annotations

import os
from typing import Any


class ElasticsearchClientError(RuntimeError):
    """Raised when Elasticsearch operations fail."""


class ElasticsearchClient:
    def __init__(
        self,
        url: str | None = None,
        api_key: str | None = None,
        raw_client: Any | None = None,
    ) -> None:
        self._url = url or os.getenv("ELASTICSEARCH_URL")
        self._api_key = api_key or os.getenv("ELASTICSEARCH_API_KEY")
        self._raw_client = raw_client

    def _client(self) -> Any:
        if self._raw_client is not None:
            return self._raw_client
        if not self._url:
            raise ElasticsearchClientError("Missing ELASTICSEARCH_URL.")
        try:
            from elasticsearch import Elasticsearch  # type: ignore
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise ElasticsearchClientError("elasticsearch package is not installed.") from exc

        kwargs: dict[str, Any] = {"hosts": [self._url]}
        if self._api_key:
            kwargs["api_key"] = self._api_key
        self._raw_client = Elasticsearch(**kwargs)
        return self._raw_client

    def ensure_index(self, index_name: str, mapping: dict[str, Any]) -> bool:
        client = self._client()
        try:
            exists = client.indices.exists(index=index_name)
            if exists:
                return False
            client.indices.create(index=index_name, body=mapping)
            return True
        except Exception as exc:  # pragma: no cover - external service path
            raise ElasticsearchClientError(
                f"Unable to create or verify index '{index_name}'."
            ) from exc

    def index_document(self, index_name: str, doc_id: str, document: dict[str, Any]) -> None:
        client = self._client()
        try:
            client.index(index=index_name, id=doc_id, document=document)
        except Exception as exc:  # pragma: no cover - external service path
            raise ElasticsearchClientError(
                f"Unable to index document '{doc_id}' in '{index_name}'."
            ) from exc

    def knn_search(
        self,
        index_name: str,
        query_vector: list[float],
        top_k: int,
        repo_name: str,
        source_fields: list[str],
    ) -> list[dict[str, Any]]:
        client = self._client()
        body = {
            "knn": {
                "field": "diff_embedding",
                "query_vector": query_vector,
                "k": top_k,
                "num_candidates": max(top_k * 10, 20),
                "filter": {"term": {"repo_name": repo_name}},
            },
            "_source": source_fields,
        }
        try:
            response = client.search(index=index_name, body=body)
        except Exception as exc:  # pragma: no cover - external service path
            raise ElasticsearchClientError("Unable to run vector search.") from exc
        return response.get("hits", {}).get("hits", [])


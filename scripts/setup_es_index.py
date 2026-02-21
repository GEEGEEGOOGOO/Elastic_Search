from __future__ import annotations

import os

from integrations.elasticsearch_client import ElasticsearchClient
from integrations.embedder import EMBEDDING_DIMS


INDEX_NAME = os.getenv("PR_HISTORY_INDEX", "pr_history")

MAPPING = {
    "mappings": {
        "properties": {
            "pr_id": {"type": "keyword"},
            "repo_name": {"type": "keyword"},
            "title": {"type": "text"},
            "author": {"type": "keyword"},
            "base_branch": {"type": "keyword"},
            "timestamp": {"type": "date"},
            "risk_level": {"type": "keyword"},
            "was_bug": {"type": "boolean"},
            "diff_summary": {"type": "text"},
            "diff_embedding": {
                "type": "dense_vector",
                "dims": EMBEDDING_DIMS,
                "index": True,
                "similarity": "cosine",
            },
        }
    }
}


def main() -> int:
    client = ElasticsearchClient()
    created = client.ensure_index(INDEX_NAME, MAPPING)
    if created:
        print(f"Index '{INDEX_NAME}' created.")
    else:
        print(f"Index '{INDEX_NAME}' already exists.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


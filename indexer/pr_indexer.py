from __future__ import annotations

import datetime as dt
import os
from typing import Any

from agent.tools.fetch_pr import fetch_pr_data, flatten_diff_text
from integrations.elasticsearch_client import ElasticsearchClient
from integrations.embedder import embed_code
from integrations.github_client import GitHubClient


def _utc_iso_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def build_pr_document(repo_name: str, pr_data: dict[str, Any], risk_level: str = "UNKNOWN") -> dict[str, Any]:
    diff_summary = flatten_diff_text(pr_data.get("files", []), max_chars=4000)
    embedding = embed_code(diff_summary)
    return {
        "pr_id": str(pr_data.get("pr_number")),
        "repo_name": repo_name,
        "title": pr_data.get("title", ""),
        "author": pr_data.get("author", ""),
        "base_branch": pr_data.get("base_branch", ""),
        "timestamp": _utc_iso_now(),
        "risk_level": risk_level,
        "was_bug": False,
        "diff_summary": diff_summary,
        "diff_embedding": embedding,
    }


def index_pull_request(
    repo_name: str,
    pr_number: int,
    risk_level: str = "UNKNOWN",
    github_client: GitHubClient | None = None,
    es_client: ElasticsearchClient | None = None,
    index_name: str | None = None,
) -> str:
    pr_data = fetch_pr_data(repo_name, pr_number, github_client=github_client)
    document = build_pr_document(repo_name, pr_data, risk_level=risk_level)
    index = index_name or os.getenv("PR_HISTORY_INDEX", "pr_history")
    client = es_client or ElasticsearchClient()
    doc_id = f"{repo_name}#{pr_number}"
    client.index_document(index, doc_id=doc_id, document=document)
    return doc_id


def backfill_merged_prs(
    repo_name: str,
    limit: int = 50,
    github_client: GitHubClient | None = None,
    es_client: ElasticsearchClient | None = None,
    index_name: str | None = None,
) -> list[str]:
    gh = github_client or GitHubClient()
    indexed_ids: list[str] = []
    for pr in gh.list_closed_pull_requests(repo_name, limit=limit):
        if not getattr(pr, "merged", False):
            continue
        pr_number = int(getattr(pr, "number"))
        doc_id = index_pull_request(
            repo_name=repo_name,
            pr_number=pr_number,
            risk_level="UNKNOWN",
            github_client=gh,
            es_client=es_client,
            index_name=index_name,
        )
        indexed_ids.append(doc_id)
    return indexed_ids


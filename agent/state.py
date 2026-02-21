from __future__ import annotations

from typing import Optional, TypedDict


class AgentState(TypedDict):
    repo_name: str
    pr_number: int
    pr_data: Optional[dict]
    diff_chunks: Optional[list[str]]
    static_findings: Optional[list[dict]]
    heuristics: Optional[dict]
    similar_prs: Optional[list[dict]]
    llm_report: Optional[dict]
    comment_posted: bool
    error: Optional[str]


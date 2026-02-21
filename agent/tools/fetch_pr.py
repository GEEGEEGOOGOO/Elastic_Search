from __future__ import annotations

from typing import Any

from integrations.github_client import GitHubClient


def fetch_pr_data(
    repo_name: str,
    pr_number: int,
    github_client: GitHubClient | None = None,
) -> dict[str, Any]:
    """Fetch PR metadata and changed file patches."""
    client = github_client or GitHubClient()
    pr = client.get_pull_request(repo_name, pr_number)

    files: list[dict[str, Any]] = []
    for file_item in client.iter_pull_request_files(repo_name, pr_number):
        files.append(
            {
                "filename": getattr(file_item, "filename", ""),
                "status": getattr(file_item, "status", "modified"),
                "additions": int(getattr(file_item, "additions", 0) or 0),
                "deletions": int(getattr(file_item, "deletions", 0) or 0),
                "patch": getattr(file_item, "patch", "") or "",
            }
        )

    return {
        "pr_number": pr_number,
        "title": getattr(pr, "title", ""),
        "body": getattr(pr, "body", "") or "",
        "author": getattr(getattr(pr, "user", None), "login", "unknown"),
        "base_branch": getattr(getattr(pr, "base", None), "ref", ""),
        "head_branch": getattr(getattr(pr, "head", None), "ref", ""),
        "total_additions": int(getattr(pr, "additions", 0) or 0),
        "total_deletions": int(getattr(pr, "deletions", 0) or 0),
        "changed_files": int(getattr(pr, "changed_files", len(files)) or len(files)),
        "files": files,
    }


def chunk_diff(files: list[dict[str, Any]], max_chars: int = 12000) -> list[str]:
    """Split changed file diffs into bounded chunks for LLM context windows."""
    chunks: list[str] = []
    current_entries: list[str] = []
    size = 0

    for file_info in files:
        filename = file_info.get("filename", "unknown")
        patch = file_info.get("patch", "") or ""
        entry = f"### {filename}\n{patch}\n"
        if current_entries and size + len(entry) > max_chars:
            chunks.append("\n".join(current_entries))
            current_entries = []
            size = 0
        current_entries.append(entry)
        size += len(entry)

    if current_entries:
        chunks.append("\n".join(current_entries))
    return chunks or [""]


def flatten_diff_text(files: list[dict[str, Any]], max_chars: int = 20000) -> str:
    merged = "\n".join(
        f"### {f.get('filename', 'unknown')}\n{f.get('patch', '') or ''}" for f in files
    )
    return merged[:max_chars]


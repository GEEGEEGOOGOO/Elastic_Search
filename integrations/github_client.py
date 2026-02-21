from __future__ import annotations

import os
from typing import Any, Iterable


class GitHubClientError(RuntimeError):
    """Raised when GitHub client operations fail."""


class GitHubClient:
    """Thin wrapper over PyGithub with lazy import and test-friendly surface."""

    def __init__(self, token: str | None = None, raw_client: Any | None = None) -> None:
        self._token = token or os.getenv("GITHUB_TOKEN")
        self._raw_client = raw_client

    def _client(self) -> Any:
        if self._raw_client is not None:
            return self._raw_client
        if not self._token:
            raise GitHubClientError("Missing GITHUB_TOKEN.")
        try:
            from github import Github  # type: ignore
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise GitHubClientError("PyGithub is not installed.") from exc
        self._raw_client = Github(self._token)
        return self._raw_client

    def _repo(self, repo_name: str) -> Any:
        try:
            return self._client().get_repo(repo_name)
        except Exception as exc:  # pragma: no cover - external service path
            raise GitHubClientError(f"Unable to access repo '{repo_name}'.") from exc

    def get_pull_request(self, repo_name: str, pr_number: int) -> Any:
        try:
            return self._repo(repo_name).get_pull(pr_number)
        except Exception as exc:  # pragma: no cover - external service path
            raise GitHubClientError(
                f"Unable to fetch PR #{pr_number} for '{repo_name}'."
            ) from exc

    def iter_pull_request_files(self, repo_name: str, pr_number: int) -> Iterable[Any]:
        pr = self.get_pull_request(repo_name, pr_number)
        return pr.get_files()

    def create_issue_comment(self, repo_name: str, pr_number: int, body: str) -> None:
        pr = self.get_pull_request(repo_name, pr_number)
        try:
            pr.create_issue_comment(body)
        except Exception as exc:  # pragma: no cover - external service path
            raise GitHubClientError(
                f"Unable to post comment to PR #{pr_number} in '{repo_name}'."
            ) from exc

    def list_closed_pull_requests(self, repo_name: str, limit: int = 100) -> list[Any]:
        repo = self._repo(repo_name)
        prs = repo.get_pulls(state="closed", sort="updated", direction="desc")
        results: list[Any] = []
        for pr in prs:
            results.append(pr)
            if len(results) >= limit:
                break
        return results


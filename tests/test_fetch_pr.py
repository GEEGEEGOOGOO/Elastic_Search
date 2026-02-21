from __future__ import annotations

import unittest
from types import SimpleNamespace

from agent.tools.fetch_pr import chunk_diff, fetch_pr_data


class FakeGitHubClient:
    def __init__(self) -> None:
        self._pr = SimpleNamespace(
            title="Improve validation",
            body="Adds guard checks",
            user=SimpleNamespace(login="alice"),
            base=SimpleNamespace(ref="main"),
            head=SimpleNamespace(ref="feature/validation"),
            additions=12,
            deletions=3,
            changed_files=1,
        )
        self._files = [
            SimpleNamespace(
                filename="service/main.py",
                status="modified",
                additions=12,
                deletions=3,
                patch="@@\n+print('x')",
            )
        ]

    def get_pull_request(self, repo_name: str, pr_number: int):
        return self._pr

    def iter_pull_request_files(self, repo_name: str, pr_number: int):
        return self._files


class FetchPrTests(unittest.TestCase):
    def test_fetch_pr_data(self) -> None:
        data = fetch_pr_data("owner/repo", 42, github_client=FakeGitHubClient())
        self.assertEqual(data["pr_number"], 42)
        self.assertEqual(data["author"], "alice")
        self.assertEqual(data["files"][0]["filename"], "service/main.py")

    def test_chunk_diff_splits(self) -> None:
        files = [{"filename": "a.py", "patch": "x" * 50}, {"filename": "b.py", "patch": "y" * 50}]
        chunks = chunk_diff(files, max_chars=80)
        self.assertGreaterEqual(len(chunks), 2)


if __name__ == "__main__":
    unittest.main()


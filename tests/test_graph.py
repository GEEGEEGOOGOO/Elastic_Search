from __future__ import annotations

import unittest
from unittest import mock

from agent.graph import run_agent


class GraphTests(unittest.TestCase):
    @mock.patch("agent.graph.send_slack_alert")
    @mock.patch("agent.graph.post_risk_comment")
    @mock.patch("agent.graph.analyze_large_pr")
    @mock.patch("agent.graph.search_similar_prs")
    @mock.patch("agent.graph.compute_risk_heuristics")
    @mock.patch("agent.graph.run_all_static_analysis")
    @mock.patch("agent.graph.fetch_pr_data")
    def test_run_agent_happy_path(
        self,
        mock_fetch_pr_data,
        mock_run_static,
        mock_heuristics,
        mock_search,
        mock_analyze,
        mock_post,
        mock_slack,
    ) -> None:
        mock_fetch_pr_data.return_value = {
            "title": "Add endpoint",
            "author": "alice",
            "files": [{"filename": "api.py", "patch": "+print('ok')"}],
            "total_additions": 10,
            "total_deletions": 1,
            "changed_files": 1,
        }
        mock_run_static.return_value = []
        mock_heuristics.return_value = {"is_high_churn": False, "dangerous_patterns": []}
        mock_search.return_value = []
        mock_analyze.return_value = {
            "risk_level": "LOW",
            "risk_score": 20,
            "summary": "safe",
            "security_issues": [],
            "logic_issues": [],
            "suggested_tests": [],
            "recommendation": "APPROVE",
            "reasoning": "ok",
        }

        result = run_agent("owner/repo", 7)
        self.assertFalse(result.get("error"))
        self.assertEqual(result["llm_report"]["risk_level"], "LOW")
        mock_post.assert_called_once()
        mock_slack.assert_not_called()


if __name__ == "__main__":
    unittest.main()


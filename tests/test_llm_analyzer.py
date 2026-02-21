from __future__ import annotations

import os
import unittest
from unittest import mock

from agent.tools.llm_analyzer import analyze_with_llm, synthesize_chunk_reports


class LlmAnalyzerTests(unittest.TestCase):
    @mock.patch.dict(os.environ, {}, clear=True)
    def test_analyze_with_fallback(self) -> None:
        report = analyze_with_llm(
            pr_data={"title": "Refactor", "changed_files": 1},
            static_findings=[{"tool": "bandit", "rule_id": "B101", "file": "a.py", "line": 2, "message": "x"}],
            similar_prs=[],
            heuristics={"is_high_churn": False, "dangerous_patterns": []},
            diff_chunk="+print('hello')",
        )
        self.assertIn(report["risk_level"], {"LOW", "MEDIUM", "HIGH", "CRITICAL"})
        self.assertIn("risk_score", report)

    def test_synthesize_chunk_reports(self) -> None:
        reports = [
            {"risk_level": "MEDIUM", "risk_score": 50, "security_issues": ["A"], "logic_issues": [], "suggested_tests": ["T1"], "recommendation": "REQUEST_CHANGES", "summary": "s1", "reasoning": "r1"},
            {"risk_level": "HIGH", "risk_score": 80, "security_issues": ["B"], "logic_issues": ["L1"], "suggested_tests": ["T2"], "recommendation": "BLOCK", "summary": "s2", "reasoning": "r2"},
        ]
        merged = synthesize_chunk_reports(reports)
        self.assertEqual(merged["risk_score"], 80)
        self.assertEqual(merged["risk_level"], "HIGH")
        self.assertIn("B", merged["security_issues"])


if __name__ == "__main__":
    unittest.main()


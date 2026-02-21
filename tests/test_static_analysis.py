from __future__ import annotations

import unittest

from agent.tools.static_analysis import (
    build_file_contents,
    compute_risk_heuristics,
    patch_to_candidate_source,
)


class StaticAnalysisTests(unittest.TestCase):
    def test_patch_to_candidate_source(self) -> None:
        patch = """@@ -1,2 +1,3 @@
 line1
-line2
 line3
"""
        source = patch_to_candidate_source(patch)
        self.assertIn("line1", source)
        self.assertIn("line3", source)
        self.assertNotIn("@@", source)

    def test_build_file_contents(self) -> None:
        files = [{"filename": "a.py", "patch": "@@\n+print('hello')\n"}]
        contents = build_file_contents(files)
        self.assertEqual(list(contents.keys()), ["a.py"])
        self.assertIn("print('hello')", contents["a.py"])

    def test_compute_risk_heuristics(self) -> None:
        pr_data = {
            "total_additions": 400,
            "total_deletions": 200,
            "changed_files": 3,
            "files": [{"filename": "app.py", "patch": "+eval(user_input)"}],
        }
        heuristics = compute_risk_heuristics(pr_data)
        self.assertTrue(heuristics["is_high_churn"])
        self.assertGreater(len(heuristics["dangerous_patterns"]), 0)


if __name__ == "__main__":
    unittest.main()


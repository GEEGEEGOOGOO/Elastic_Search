from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


DANGEROUS_PATTERNS = [
    "eval(",
    "exec(",
    "os.system(",
    "subprocess.call(",
    "subprocess.Popen(",
    "password =",
    "secret =",
    "TODO",
    "FIXME",
    "HACK",
]


def patch_to_candidate_source(patch: str) -> str:
    """
    Convert unified diff text to an approximate source snapshot.
    Only added/context lines are used to avoid running scanners on diff markers.
    """
    output: list[str] = []
    for line in (patch or "").splitlines():
        if line.startswith(("+++", "---", "@@")):
            continue
        if line.startswith("+"):
            output.append(line[1:])
        elif line.startswith(" "):
            output.append(line[1:])
    return "\n".join(output).strip()


def build_file_contents(files: list[dict[str, Any]]) -> dict[str, str]:
    file_contents: dict[str, str] = {}
    for file_info in files:
        filename = file_info.get("filename", "")
        patch = file_info.get("patch", "")
        if not filename:
            continue
        candidate = patch_to_candidate_source(patch)
        file_contents[filename] = candidate
    return file_contents


def _run_subprocess(command: list[str]) -> tuple[int, str, str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return 127, "", f"{command[0]} not found"
    return result.returncode, result.stdout or "", result.stderr or ""


def run_semgrep(file_contents: dict[str, str], semgrep_bin: str = "semgrep") -> list[dict]:
    findings: list[dict] = []
    if not file_contents:
        return findings
    if shutil.which(semgrep_bin) is None:
        return findings

    with tempfile.TemporaryDirectory() as tmpdir:
        for filename, content in file_contents.items():
            file_path = Path(tmpdir) / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content or "\n", encoding="utf-8")

        code, stdout, _ = _run_subprocess([semgrep_bin, "--config=auto", "--json", tmpdir])
        if code != 0 and not stdout:
            return findings
        try:
            payload = json.loads(stdout or "{}")
        except json.JSONDecodeError:
            return findings
        for item in payload.get("results", []):
            findings.append(
                {
                    "tool": "semgrep",
                    "file": item.get("path", ""),
                    "line": item.get("start", {}).get("line", 1),
                    "severity": item.get("extra", {}).get("severity", "INFO"),
                    "message": item.get("extra", {}).get("message", ""),
                    "rule_id": item.get("check_id", ""),
                }
            )
    return findings


def run_bandit(file_contents: dict[str, str], bandit_bin: str = "bandit") -> list[dict]:
    findings: list[dict] = []
    if shutil.which(bandit_bin) is None:
        return findings

    py_files = {path: content for path, content in file_contents.items() if path.endswith(".py")}
    if not py_files:
        return findings

    with tempfile.TemporaryDirectory() as tmpdir:
        for filename, content in py_files.items():
            file_path = Path(tmpdir) / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content or "\n", encoding="utf-8")

        code, stdout, _ = _run_subprocess([bandit_bin, "-r", tmpdir, "-f", "json"])
        if code != 0 and not stdout:
            return findings
        try:
            payload = json.loads(stdout or "{}")
        except json.JSONDecodeError:
            return findings

        for item in payload.get("results", []):
            findings.append(
                {
                    "tool": "bandit",
                    "file": item.get("filename", ""),
                    "line": item.get("line_number", 1),
                    "severity": item.get("issue_severity", "LOW"),
                    "message": item.get("issue_text", ""),
                    "rule_id": item.get("test_id", ""),
                }
            )
    return findings


def compute_risk_heuristics(pr_data: dict[str, Any]) -> dict[str, Any]:
    flags: list[str] = []
    for file_info in pr_data.get("files", []):
        patch = file_info.get("patch", "") or ""
        name = file_info.get("filename", "unknown")
        lower = patch.lower()
        for pattern in DANGEROUS_PATTERNS:
            if pattern.lower() in lower:
                flags.append(f"Pattern `{pattern}` found in `{name}`")
    churn_score = int(pr_data.get("total_additions", 0)) + int(pr_data.get("total_deletions", 0))
    changed_files = int(pr_data.get("changed_files", 0))
    return {
        "churn_score": churn_score,
        "file_count": changed_files,
        "dangerous_patterns": flags,
        "is_high_churn": churn_score > 500,
        "is_large_pr": changed_files > 50,
    }


def run_all_static_analysis(files: list[dict[str, Any]]) -> list[dict]:
    file_contents = build_file_contents(files)
    semgrep_results = run_semgrep(file_contents)
    bandit_results = run_bandit(file_contents)
    return semgrep_results + bandit_results


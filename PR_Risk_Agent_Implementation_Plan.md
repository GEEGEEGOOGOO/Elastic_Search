# PR Risk Detection Agent — Full Implementation Plan

> **Verdict:** Yes, this agent is fully buildable. Every component described in the source document maps to mature, open-source tooling. This plan provides a concrete, sequenced engineering roadmap — from local dev setup to production deployment.

---

## Table of Contents

1. [System Overview & Architecture](#1-system-overview--architecture)
2. [Tech Stack — Full Ingredient List](#2-tech-stack--full-ingredient-list)
3. [Repository & Project Structure](#3-repository--project-structure)
4. [Phase 1 — GitHub Integration & Event Triggering](#4-phase-1--github-integration--event-triggering)
5. [Phase 2 — PR Fetching & Diff Extraction](#5-phase-2--pr-fetching--diff-extraction)
6. [Phase 3 — Static Analysis Pipeline](#6-phase-3--static-analysis-pipeline)
7. [Phase 4 — LLM Risk Analysis](#7-phase-4--llm-risk-analysis)
8. [Phase 5 — Embeddings & Vector Store (RAG)](#8-phase-5--embeddings--vector-store-rag)
9. [Phase 6 — Agent Orchestration (LangGraph)](#9-phase-6--agent-orchestration-langgraph)
10. [Phase 7 — Output — PR Comments & Alerts](#10-phase-7--output--pr-comments--alerts)
11. [Phase 8 — Monitoring & Feedback Loop](#11-phase-8--monitoring--feedback-loop)
12. [Environment Variables & Secrets](#12-environment-variables--secrets)
13. [Deployment Options](#13-deployment-options)
14. [End-to-End Flow Diagram](#14-end-to-end-flow-diagram)
15. [Development Timeline](#15-development-timeline)
16. [Cost Estimate](#16-cost-estimate)

---

## 1. System Overview & Architecture

The agent is a **multi-step pipeline** triggered on every PR event. It does five things in sequence:

```
GitHub PR Event
      │
      ▼
[1] Fetch Diff & Metadata        ← PyGithub / GitHub API
      │
      ▼
[2] Static Analysis               ← Semgrep, Bandit, CodeQL
      │
      ▼
[3] LLM Risk Reasoning            ← Claude / OpenAI GPT-4o
      │
      ▼
[4] Similarity Search (RAG)       ← Elasticsearch + Embeddings
      │
      ▼
[5] Post Risk Report              ← GitHub PR Comment + Slack Alert
```

The **orchestrator** is a LangGraph state machine that controls which tools run and in what order. The **brain** is an LLM. The **memory** is Elasticsearch.

---

## 2. Tech Stack — Full Ingredient List

### Core Language
| Item | Choice | Why |
|------|--------|-----|
| Language | **Python 3.11+** | Best ecosystem for LLM, GitHub, and ML tooling |
| Package Manager | **uv** or pip + virtualenv | Fast, reproducible |

### GitHub Integration
| Item | Library/Tool | Purpose |
|------|-------------|---------|
| GitHub Events | **GitHub Actions** (`on: pull_request`) | Trigger agent on PR open/update |
| API Access | **PyGithub** (`PyGithub==2.x`) | Fetch PR metadata, diffs, files |
| Webhook Security | **HMAC SHA-256** validation | Secure event payloads |
| Token Auth | **GitHub App** or `GITHUB_TOKEN` | Authenticate API calls |

### Static Analysis
| Tool | Language/Type | What It Catches |
|------|--------------|----------------|
| **Semgrep** | Any language, diff-aware | Security patterns, bad practices |
| **Bandit** | Python only | Python-specific vulns (SQLi, shell injection) |
| **ESLint** | JavaScript/TypeScript | Style + security for JS |
| **Safety / pip-audit** | Python deps | Known CVEs in requirements |
| **npm audit** | JS deps | Known CVEs in package.json |
| **Trivy** | Multi-language | Container + dependency scanning |

### LLM Layer
| Item | Choice | Notes |
|------|--------|-------|
| Primary LLM | **Claude claude-sonnet-4-6** (Anthropic) | Best code reasoning, large context |
| Fallback LLM | **GPT-4o** (OpenAI) | Alternative if needed |
| LLM SDK | `anthropic` Python SDK or `openai` | Direct API calls |
| Prompt Management | **LangChain PromptTemplate** | Structured, reusable prompts |

### Embeddings & Vector Store
| Item | Choice | Notes |
|------|--------|-------|
| Code Embedding Model | **`jinaai/jina-embeddings-v2-base-code`** | 768-dim, code-optimized, free |
| Alternative Embeddings | `text-embedding-3-small` (OpenAI) | 1536-dim, higher quality |
| Vector Store | **Elasticsearch 8.x** | Production-grade, hybrid search |
| Local Dev Alternative | **FAISS** or **ChromaDB** | Zero-infra for prototyping |
| ES Client | `elasticsearch-py` | Official Python client |

### Agent Orchestration
| Item | Choice | Notes |
|------|--------|-------|
| Orchestration Framework | **LangGraph** | Graph-based multi-step agent |
| Tool Layer | **LangChain Tools** | Modular tool definitions |
| State Management | LangGraph `StateGraph` | Tracks agent step-by-step state |

### Notifications & Output
| Item | Tool | Purpose |
|------|------|---------|
| PR Comments | GitHub API (PyGithub) | Post risk report inline on PR |
| Slack Alerts | **Slack Webhooks** or `slack_sdk` | Notify team on high-risk PRs |
| Email (optional) | **SendGrid** | Summary digest |

### Infrastructure & DevOps
| Item | Choice | Notes |
|------|--------|-------|
| CI/CD | **GitHub Actions** | Trigger + run agent |
| Container | **Docker** | Package the agent |
| Secrets | **GitHub Secrets** or **AWS Secrets Manager** | Store API keys safely |
| Logging | **Loguru** + **CloudWatch/Datadog** | Observability |
| Database | **PostgreSQL** (via SQLAlchemy) | Track PR history, feedback |

---

## 3. Repository & Project Structure

```
pr-risk-agent/
│
├── .github/
│   └── workflows/
│       └── pr_analysis.yml          # GitHub Action trigger
│
├── agent/
│   ├── __init__.py
│   ├── graph.py                     # LangGraph state machine (main orchestrator)
│   ├── state.py                     # AgentState dataclass
│   │
│   ├── tools/
│   │   ├── fetch_pr.py              # GitHub PR fetcher tool
│   │   ├── static_analysis.py       # Semgrep/Bandit runner tool
│   │   ├── embedding_search.py      # Elasticsearch vector search tool
│   │   ├── llm_analyzer.py          # LLM risk reasoning tool
│   │   └── post_comment.py          # GitHub comment poster tool
│   │
│   ├── prompts/
│   │   ├── risk_analysis.py         # LLM risk analysis prompt
│   │   └── test_suggestion.py       # Test suggestion prompt
│   │
│   └── models/
│       └── risk_report.py           # Pydantic output schema
│
├── integrations/
│   ├── github_client.py             # PyGithub wrapper
│   ├── elasticsearch_client.py      # ES connection + index helpers
│   ├── slack_notifier.py            # Slack webhook integration
│   └── embedder.py                  # Code embedding model wrapper
│
├── indexer/
│   ├── pr_indexer.py                # Indexes merged PRs into ES
│   └── run_indexer.py               # CLI entrypoint for bulk indexing
│
├── scripts/
│   ├── setup_es_index.py            # Creates ES index with mappings
│   └── seed_historical_prs.py       # Backfills past PRs into ES
│
├── tests/
│   ├── test_fetch_pr.py
│   ├── test_static_analysis.py
│   ├── test_llm_analyzer.py
│   └── test_graph.py
│
├── Dockerfile
├── docker-compose.yml               # Local ES + app stack
├── requirements.txt
├── .env.example
└── README.md
```

---

## 4. Phase 1 — GitHub Integration & Event Triggering

### GitHub Actions Workflow

**File:** `.github/workflows/pr_analysis.yml`

```yaml
name: PR Risk Analysis

on:
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  analyze:
    runs-on: ubuntu-latest
    permissions:
      pull-requests: write   # needed to post comments
      contents: read

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run PR Risk Agent
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          ELASTICSEARCH_URL: ${{ secrets.ELASTICSEARCH_URL }}
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
          PR_NUMBER: ${{ github.event.pull_request.number }}
          REPO_NAME: ${{ github.repository }}
        run: python -m agent.graph
```

### What This Does
- Fires on every PR open or commit push
- Provides `GITHUB_TOKEN` automatically (no manual token needed for read/comment)
- Passes PR number + repo name as env variables to the agent

---

## 5. Phase 2 — PR Fetching & Diff Extraction

**File:** `agent/tools/fetch_pr.py`

```python
from github import Github
import os

def fetch_pr_data(repo_name: str, pr_number: int) -> dict:
    """Fetches PR metadata, file list, and full diff."""
    g = Github(os.environ["GITHUB_TOKEN"])
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)

    files = []
    for f in pr.get_files():
        files.append({
            "filename": f.filename,
            "status": f.status,          # added/modified/removed
            "additions": f.additions,
            "deletions": f.deletions,
            "patch": f.patch or "",      # the actual diff
        })

    return {
        "pr_number": pr_number,
        "title": pr.title,
        "body": pr.body or "",
        "author": pr.user.login,
        "base_branch": pr.base.ref,
        "head_branch": pr.head.ref,
        "total_additions": pr.additions,
        "total_deletions": pr.deletions,
        "changed_files": pr.changed_files,
        "files": files,
    }
```

### Handling Large Diffs

For PRs with >200 changed files or very large patches, apply a chunking strategy:

```python
def chunk_diff(files: list, max_chars: int = 12000) -> list[str]:
    """Splits PR files into LLM-sized chunks."""
    chunks, current, size = [], [], 0
    for f in files:
        entry = f"### {f['filename']}\n{f['patch']}\n"
        if size + len(entry) > max_chars and current:
            chunks.append("\n".join(current))
            current, size = [], 0
        current.append(entry)
        size += len(entry)
    if current:
        chunks.append("\n".join(current))
    return chunks
```

---

## 6. Phase 3 — Static Analysis Pipeline

**File:** `agent/tools/static_analysis.py`

This tool runs Semgrep and Bandit on the changed files. Results are normalized into a shared schema.

```python
import subprocess, json, tempfile, os
from pathlib import Path

def run_semgrep(file_contents: dict[str, str]) -> list[dict]:
    """Runs Semgrep diff-aware scan on provided file contents."""
    findings = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for filename, content in file_contents.items():
            path = Path(tmpdir) / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)

        result = subprocess.run(
            ["semgrep", "--config=auto", "--json", tmpdir],
            capture_output=True, text=True
        )
        if result.stdout:
            data = json.loads(result.stdout)
            for r in data.get("results", []):
                findings.append({
                    "tool": "semgrep",
                    "file": r["path"],
                    "line": r["start"]["line"],
                    "severity": r["extra"]["severity"],
                    "message": r["extra"]["message"],
                    "rule_id": r["check_id"],
                })
    return findings


def run_bandit(file_contents: dict[str, str]) -> list[dict]:
    """Runs Bandit on Python files."""
    findings = []
    py_files = {k: v for k, v in file_contents.items() if k.endswith(".py")}
    if not py_files:
        return findings

    with tempfile.TemporaryDirectory() as tmpdir:
        for filename, content in py_files.items():
            path = Path(tmpdir) / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)

        result = subprocess.run(
            ["bandit", "-r", tmpdir, "-f", "json"],
            capture_output=True, text=True
        )
        if result.stdout:
            data = json.loads(result.stdout)
            for r in data.get("results", []):
                findings.append({
                    "tool": "bandit",
                    "file": r["filename"],
                    "line": r["line_number"],
                    "severity": r["issue_severity"],
                    "message": r["issue_text"],
                    "rule_id": r["test_id"],
                })
    return findings


def run_all_static_analysis(files: list[dict]) -> list[dict]:
    file_contents = {f["filename"]: f.get("patch", "") for f in files}
    semgrep_results = run_semgrep(file_contents)
    bandit_results = run_bandit(file_contents)
    return semgrep_results + bandit_results
```

### Risk Heuristics (Rule-Based Flags)

```python
DANGEROUS_PATTERNS = ["eval(", "exec(", "os.system(", "subprocess.call(",
                       "password =", "secret =", "TODO", "FIXME", "HACK"]

def compute_risk_heuristics(pr_data: dict) -> dict:
    flags = []
    for f in pr_data["files"]:
        patch = f.get("patch", "")
        for pattern in DANGEROUS_PATTERNS:
            if pattern.lower() in patch.lower():
                flags.append(f"Pattern `{pattern}` found in `{f['filename']}`")
    return {
        "churn_score": pr_data["total_additions"] + pr_data["total_deletions"],
        "file_count": pr_data["changed_files"],
        "dangerous_patterns": flags,
        "is_high_churn": (pr_data["total_additions"] + pr_data["total_deletions"]) > 500,
    }
```

---

## 7. Phase 4 — LLM Risk Analysis

**File:** `agent/prompts/risk_analysis.py`

```python
RISK_ANALYSIS_PROMPT = """
You are a senior software security engineer performing a code review.

## Pull Request Information
- Title: {title}
- Author: {author}
- Files changed: {file_count}
- Lines added: {additions} | Lines deleted: {deletions}

## Diff (changed code)
{diff_text}

## Static Analysis Findings
{static_findings}

## Similar Past PRs (from historical search)
{similar_prs}

## Your Task
Analyze this PR and return a structured JSON risk report with these fields:
- risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
- risk_score: integer 0-100
- summary: 2-3 sentence plain-English summary of what this PR does
- security_issues: list of specific security concerns with file + line references
- logic_issues: list of potential bugs or logic errors
- suggested_tests: list of test cases that should be added
- recommendation: "APPROVE" | "REQUEST_CHANGES" | "BLOCK"
- reasoning: explanation of the risk level assigned

Return ONLY valid JSON, no markdown.
"""
```

**File:** `agent/tools/llm_analyzer.py`

```python
import anthropic, json, os
from agent.prompts.risk_analysis import RISK_ANALYSIS_PROMPT

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

def analyze_with_llm(pr_data: dict, static_findings: list, similar_prs: list, diff_chunk: str) -> dict:
    prompt = RISK_ANALYSIS_PROMPT.format(
        title=pr_data["title"],
        author=pr_data["author"],
        file_count=pr_data["changed_files"],
        additions=pr_data["total_additions"],
        deletions=pr_data["total_deletions"],
        diff_text=diff_chunk,
        static_findings=json.dumps(static_findings, indent=2),
        similar_prs=json.dumps(similar_prs, indent=2),
    )

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    return json.loads(raw)


def analyze_large_pr(pr_data: dict, chunks: list[str], static_findings: list, similar_prs: list) -> dict:
    """Analyzes large PRs chunk by chunk, then synthesizes a final verdict."""
    chunk_results = []
    for chunk in chunks:
        result = analyze_with_llm(pr_data, static_findings, similar_prs, chunk)
        chunk_results.append(result)

    # Synthesize: take the highest risk level found across chunks
    max_score = max(r.get("risk_score", 0) for r in chunk_results)
    all_security = [issue for r in chunk_results for issue in r.get("security_issues", [])]
    all_tests = [t for r in chunk_results for t in r.get("suggested_tests", [])]

    return {
        "risk_score": max_score,
        "risk_level": chunk_results[0]["risk_level"],  # from highest-score chunk
        "security_issues": all_security,
        "suggested_tests": all_tests,
        "summary": chunk_results[0].get("summary", ""),
        "recommendation": chunk_results[0].get("recommendation", "REQUEST_CHANGES"),
    }
```

---

## 8. Phase 5 — Embeddings & Vector Store (RAG)

### Elasticsearch Index Setup

**File:** `scripts/setup_es_index.py`

```python
from elasticsearch import Elasticsearch
import os

es = Elasticsearch(os.environ["ELASTICSEARCH_URL"])

INDEX_NAME = "pr_history"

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
                "dims": 768,
                "index": True,
                "similarity": "cosine"
            }
        }
    }
}

if not es.indices.exists(index=INDEX_NAME):
    es.indices.create(index=INDEX_NAME, body=MAPPING)
    print(f"Index '{INDEX_NAME}' created.")
```

### Embedding & Search Tool

**File:** `integrations/embedder.py`

```python
from transformers import AutoTokenizer, AutoModel
import torch

MODEL_NAME = "jinaai/jina-embeddings-v2-base-code"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
model = AutoModel.from_pretrained(MODEL_NAME, trust_remote_code=True)

def embed_code(text: str) -> list[float]:
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = model(**inputs)
    embedding = outputs.last_hidden_state.mean(dim=1).squeeze().tolist()
    return embedding
```

**File:** `agent/tools/embedding_search.py`

```python
from elasticsearch import Elasticsearch
from integrations.embedder import embed_code
import os

es = Elasticsearch(os.environ["ELASTICSEARCH_URL"])

def search_similar_prs(diff_text: str, repo_name: str, top_k: int = 5) -> list[dict]:
    """Find semantically similar past PRs using vector search."""
    query_embedding = embed_code(diff_text[:2000])  # embed first 2000 chars

    response = es.search(
        index="pr_history",
        body={
            "knn": {
                "field": "diff_embedding",
                "query_vector": query_embedding,
                "k": top_k,
                "num_candidates": 50,
                "filter": {"term": {"repo_name": repo_name}}
            },
            "_source": ["pr_id", "title", "risk_level", "was_bug", "diff_summary"]
        }
    )

    return [
        {**hit["_source"], "score": hit["_score"]}
        for hit in response["hits"]["hits"]
    ]
```

---

## 9. Phase 6 — Agent Orchestration (LangGraph)

**File:** `agent/state.py`

```python
from typing import TypedDict, Optional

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
```

**File:** `agent/graph.py`

```python
import os
from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.tools.fetch_pr import fetch_pr_data, chunk_diff
from agent.tools.static_analysis import run_all_static_analysis, compute_risk_heuristics
from agent.tools.embedding_search import search_similar_prs
from agent.tools.llm_analyzer import analyze_large_pr
from agent.tools.post_comment import post_risk_comment
from integrations.slack_notifier import send_slack_alert

# ── Node Definitions ─────────────────────────────────────────────────────────

def node_fetch_pr(state: AgentState) -> AgentState:
    pr_data = fetch_pr_data(state["repo_name"], state["pr_number"])
    chunks = chunk_diff(pr_data["files"])
    return {**state, "pr_data": pr_data, "diff_chunks": chunks}

def node_static_analysis(state: AgentState) -> AgentState:
    findings = run_all_static_analysis(state["pr_data"]["files"])
    heuristics = compute_risk_heuristics(state["pr_data"])
    return {**state, "static_findings": findings, "heuristics": heuristics}

def node_vector_search(state: AgentState) -> AgentState:
    first_chunk = state["diff_chunks"][0] if state["diff_chunks"] else ""
    similar = search_similar_prs(first_chunk, state["repo_name"])
    return {**state, "similar_prs": similar}

def node_llm_analysis(state: AgentState) -> AgentState:
    report = analyze_large_pr(
        pr_data=state["pr_data"],
        chunks=state["diff_chunks"],
        static_findings=state["static_findings"],
        similar_prs=state["similar_prs"],
    )
    return {**state, "llm_report": report}

def node_post_results(state: AgentState) -> AgentState:
    post_risk_comment(state["repo_name"], state["pr_number"], state["llm_report"])
    if state["llm_report"]["risk_level"] in ("HIGH", "CRITICAL"):
        send_slack_alert(state["pr_data"], state["llm_report"])
    return {**state, "comment_posted": True}

# ── Routing Logic ─────────────────────────────────────────────────────────────

def should_alert(state: AgentState) -> str:
    return "post_results" if state["llm_report"] else END

# ── Graph Assembly ────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    g = StateGraph(AgentState)
    g.add_node("fetch_pr", node_fetch_pr)
    g.add_node("static_analysis", node_static_analysis)
    g.add_node("vector_search", node_vector_search)
    g.add_node("llm_analysis", node_llm_analysis)
    g.add_node("post_results", node_post_results)

    g.set_entry_point("fetch_pr")
    g.add_edge("fetch_pr", "static_analysis")
    g.add_edge("static_analysis", "vector_search")
    g.add_edge("vector_search", "llm_analysis")
    g.add_conditional_edges("llm_analysis", should_alert)
    g.add_edge("post_results", END)
    return g.compile()

# ── Entrypoint ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    graph = build_graph()
    result = graph.invoke({
        "repo_name": os.environ["REPO_NAME"],
        "pr_number": int(os.environ["PR_NUMBER"]),
        "pr_data": None,
        "diff_chunks": None,
        "static_findings": None,
        "heuristics": None,
        "similar_prs": None,
        "llm_report": None,
        "comment_posted": False,
        "error": None,
    })
    print("Agent completed. Risk level:", result["llm_report"]["risk_level"])
```

---

## 10. Phase 7 — Output — PR Comments & Alerts

**File:** `agent/tools/post_comment.py`

```python
from github import Github
import os

def post_risk_comment(repo_name: str, pr_number: int, report: dict):
    g = Github(os.environ["GITHUB_TOKEN"])
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)

    risk_emoji = {
        "LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴", "CRITICAL": "🚨"
    }.get(report["risk_level"], "⚪")

    body = f"""## {risk_emoji} PR Risk Analysis Report

**Risk Level:** `{report["risk_level"]}` — Score: **{report["risk_score"]}/100**
**Recommendation:** `{report["recommendation"]}`

### Summary
{report["summary"]}

### Security Issues Found ({len(report.get("security_issues", []))})
"""
    for issue in report.get("security_issues", []):
        body += f"- {issue}\n"

    body += f"""
### Suggested Tests
"""
    for test in report.get("suggested_tests", [])[:5]:
        body += f"- {test}\n"

    body += f"""
---
*Generated by PR Risk Agent. React 👍 if helpful, 👎 if not.*
"""
    pr.create_issue_comment(body)
```

**File:** `integrations/slack_notifier.py`

```python
import requests, os

def send_slack_alert(pr_data: dict, report: dict):
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return

    payload = {
        "text": f":rotating_light: *HIGH RISK PR Detected* — {report['risk_level']}",
        "attachments": [{
            "color": "#FF0000" if report["risk_level"] == "CRITICAL" else "#FF8C00",
            "fields": [
                {"title": "PR Title", "value": pr_data["title"], "short": True},
                {"title": "Author", "value": pr_data["author"], "short": True},
                {"title": "Risk Score", "value": str(report["risk_score"]) + "/100", "short": True},
                {"title": "Recommendation", "value": report["recommendation"], "short": True},
                {"title": "Summary", "value": report["summary"]},
            ]
        }]
    }
    requests.post(webhook_url, json=payload)
```

---

## 11. Phase 8 — Monitoring & Feedback Loop

### Track Agent Performance

Store every run result in PostgreSQL:

```sql
CREATE TABLE agent_runs (
    id SERIAL PRIMARY KEY,
    repo_name TEXT NOT NULL,
    pr_number INTEGER NOT NULL,
    risk_level TEXT,
    risk_score INTEGER,
    recommendation TEXT,
    static_findings_count INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    developer_feedback TEXT,  -- 'helpful' | 'not_helpful' | NULL
    was_actual_bug BOOLEAN    -- filled in post-merge
);
```

### Continuous Improvement Loop

```
Every PR → Agent runs → Result stored in DB
         ↓
Developer reacts (👍/👎) → Feedback stored
         ↓
Monthly: Review low-score predictions that were actual bugs
         ↓
Update Semgrep rules + LLM prompt templates
         ↓
Re-run evaluation on historical dataset
```

### Key Metrics to Track

| Metric | Target |
|--------|--------|
| False Positive Rate | < 5% |
| True Positive Rate | > 90% on HIGH/CRITICAL PRs |
| Latency per PR | < 60 seconds |
| LLM Token Cost per PR | < $0.05 |
| ES Query p99 | < 200ms |

---

## 12. Environment Variables & Secrets

```bash
# .env.example

# GitHub
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
REPO_NAME=myorg/myrepo

# LLM
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
# OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  (optional fallback)

# Elasticsearch
ELASTICSEARCH_URL=https://my-es-cluster:9200
ELASTICSEARCH_API_KEY=xxxxxxxxxx

# Notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T.../B.../xxx

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/pr_agent

# Runtime
PR_NUMBER=123
LOG_LEVEL=INFO
```

---

## 13. Deployment Options

### Option A: GitHub Actions Only (Simplest)

The agent runs entirely inside GitHub Actions. No servers needed. Best for small teams.

- **Cost:** Free (GitHub Actions minutes) + LLM API calls
- **Latency:** ~30–90 seconds per PR
- **Elasticseach:** Use Elastic Cloud (managed)

### Option B: Docker + Cloud Run (Scalable)

Package agent as Docker container, deploy to Google Cloud Run or AWS Lambda. GitHub Actions calls the endpoint via webhook.

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["python", "-m", "agent.graph"]
```

### Option C: GitHub App (Enterprise)

Build a full GitHub App that installs across an organization. Handles webhooks natively, works for all repos without per-repo Action setup.

---

## 14. End-to-End Flow Diagram

```
Developer opens PR
       │
       ▼
GitHub Actions triggers
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                   LangGraph Agent                       │
│                                                         │
│  [fetch_pr] ──→ [static_analysis] ──→ [vector_search]  │
│                                              │          │
│                                       Similar PRs       │
│                                       from ES           │
│                                              │          │
│                                   [llm_analysis]        │
│                                   (Claude claude-sonnet-4-6)    │
│                                              │          │
│                                   Risk Report (JSON)    │
│                                              │          │
│                                   [post_results]        │
└─────────────────────────────────────────────────────────┘
       │                        │
       ▼                        ▼
 GitHub PR Comment         Slack Alert
 (risk level + details)   (if HIGH/CRITICAL)
       │
       ▼
 ES Index Updated
 (this PR stored for future similarity search)
```

---

## 15. Development Timeline

| Week | Milestone |
|------|-----------|
| **Week 1** | Repo setup, GitHub Actions trigger, PyGithub PR fetcher working |
| **Week 2** | Semgrep + Bandit integration, heuristic scoring |
| **Week 3** | LLM integration (Claude), prompt engineering, JSON output parsing |
| **Week 4** | Elasticsearch index setup, Jina embeddings, vector search working |
| **Week 5** | LangGraph orchestration, all nodes wired together, end-to-end test |
| **Week 6** | PR comment posting, Slack alerts, feedback tracking DB |
| **Week 7** | Historical PR indexing (backfill), evaluation on real PRs |
| **Week 8** | Hardening, error handling, monitoring, documentation |

**Total: ~8 weeks for a production-ready v1**

---

## 16. Cost Estimate

| Component | Cost |
|-----------|------|
| **Claude claude-sonnet-4-6** (per PR, avg 4K tokens) | ~$0.012 / PR |
| **Jina Embeddings** | Free (local model) |
| **Elastic Cloud** (2GB, 1 zone) | ~$16 / month |
| **GitHub Actions** (public repos) | Free |
| **GitHub Actions** (private repos, ~200 PRs/mo) | ~$0 (within free tier) |
| **Total at 200 PRs/month** | **~$18.40/month** |

---

## Quick Start Checklist

- [ ] Clone repo, create `.env` from `.env.example`
- [ ] Run `pip install -r requirements.txt`
- [ ] Run `python scripts/setup_es_index.py` to create ES index
- [ ] Add GitHub Secrets: `ANTHROPIC_API_KEY`, `ELASTICSEARCH_URL`, `SLACK_WEBHOOK_URL`
- [ ] Push `.github/workflows/pr_analysis.yml` to your repo
- [ ] Open a test PR and watch the agent run
- [ ] Check PR for risk comment
- [ ] Backfill historical PRs: `python scripts/seed_historical_prs.py`

---

*Implementation Plan v1.0 — Ready for engineering kickoff*

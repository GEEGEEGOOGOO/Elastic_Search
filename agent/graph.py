from __future__ import annotations

import os
from typing import Any, Callable

from agent.state import AgentState
from agent.tools.embedding_search import search_similar_prs
from agent.tools.fetch_pr import chunk_diff, fetch_pr_data
from agent.tools.llm_analyzer import analyze_large_pr
from agent.tools.post_comment import post_risk_comment
from agent.tools.static_analysis import compute_risk_heuristics, run_all_static_analysis
from integrations.slack_notifier import send_slack_alert


def node_fetch_pr(state: AgentState) -> AgentState:
    pr_data = fetch_pr_data(state["repo_name"], state["pr_number"])
    diff_chunks = chunk_diff(pr_data.get("files", []))
    return {**state, "pr_data": pr_data, "diff_chunks": diff_chunks}


def node_static_analysis(state: AgentState) -> AgentState:
    pr_data = state.get("pr_data") or {}
    files = pr_data.get("files", [])
    findings = run_all_static_analysis(files)
    heuristics = compute_risk_heuristics(pr_data)
    return {**state, "static_findings": findings, "heuristics": heuristics}


def node_vector_search(state: AgentState) -> AgentState:
    chunks = state.get("diff_chunks") or [""]
    similar = search_similar_prs(chunks[0], state["repo_name"])
    return {**state, "similar_prs": similar}


def node_llm_analysis(state: AgentState) -> AgentState:
    report = analyze_large_pr(
        pr_data=state.get("pr_data") or {},
        chunks=state.get("diff_chunks") or [""],
        static_findings=state.get("static_findings") or [],
        similar_prs=state.get("similar_prs") or [],
        heuristics=state.get("heuristics") or {},
    )
    return {**state, "llm_report": report}


def node_post_results(state: AgentState) -> AgentState:
    report = state.get("llm_report") or {}
    post_risk_comment(state["repo_name"], state["pr_number"], report)
    if report.get("risk_level") in {"HIGH", "CRITICAL"}:
        send_slack_alert(state.get("pr_data") or {}, report)
    return {**state, "comment_posted": True}


class SequentialGraph:
    """Fallback graph if langgraph is unavailable."""

    def __init__(self, nodes: list[Callable[[AgentState], AgentState]]) -> None:
        self._nodes = nodes

    def invoke(self, state: AgentState) -> AgentState:
        current = state
        for node in self._nodes:
            current = node(current)
        return current


def _build_with_langgraph() -> Any:
    from langgraph.graph import END, StateGraph  # type: ignore

    graph = StateGraph(AgentState)
    graph.add_node("fetch_pr", node_fetch_pr)
    graph.add_node("static_analysis", node_static_analysis)
    graph.add_node("vector_search", node_vector_search)
    graph.add_node("llm_analysis", node_llm_analysis)
    graph.add_node("post_results", node_post_results)

    graph.set_entry_point("fetch_pr")
    graph.add_edge("fetch_pr", "static_analysis")
    graph.add_edge("static_analysis", "vector_search")
    graph.add_edge("vector_search", "llm_analysis")
    graph.add_edge("llm_analysis", "post_results")
    graph.add_edge("post_results", END)
    return graph.compile()


def build_graph() -> Any:
    try:
        return _build_with_langgraph()
    except Exception:
        return SequentialGraph(
            [node_fetch_pr, node_static_analysis, node_vector_search, node_llm_analysis, node_post_results]
        )


def run_agent(repo_name: str, pr_number: int) -> AgentState:
    graph = build_graph()
    initial_state: AgentState = {
        "repo_name": repo_name,
        "pr_number": pr_number,
        "pr_data": None,
        "diff_chunks": None,
        "static_findings": None,
        "heuristics": None,
        "similar_prs": None,
        "llm_report": None,
        "comment_posted": False,
        "error": None,
    }
    try:
        result = graph.invoke(initial_state)
    except Exception as exc:
        return {**initial_state, "error": str(exc)}
    return result


if __name__ == "__main__":
    repo_name = os.environ.get("REPO_NAME")
    pr_number = os.environ.get("PR_NUMBER")
    if not repo_name or not pr_number:
        raise SystemExit("REPO_NAME and PR_NUMBER are required.")

    result = run_agent(repo_name, int(pr_number))
    if result.get("error"):
        raise SystemExit(f"Agent failed: {result['error']}")
    report = result.get("llm_report") or {}
    print("Agent completed. Risk level:", report.get("risk_level", "UNKNOWN"))


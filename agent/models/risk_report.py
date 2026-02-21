from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


RISK_LEVELS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
RECOMMENDATIONS = {"APPROVE", "REQUEST_CHANGES", "BLOCK"}


@dataclass
class RiskReport:
    risk_level: str = "MEDIUM"
    risk_score: int = 50
    summary: str = ""
    security_issues: list[str] = field(default_factory=list)
    logic_issues: list[str] = field(default_factory=list)
    suggested_tests: list[str] = field(default_factory=list)
    recommendation: str = "REQUEST_CHANGES"
    reasoning: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _coerce_str_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value]
    if value is None:
        return []
    return [str(value)]


def normalize_risk_report(payload: dict[str, Any]) -> RiskReport:
    risk_level = str(payload.get("risk_level", "MEDIUM")).upper()
    recommendation = str(payload.get("recommendation", "REQUEST_CHANGES")).upper()
    risk_score = payload.get("risk_score", 50)
    try:
        risk_score = int(risk_score)
    except (TypeError, ValueError):
        risk_score = 50
    risk_score = min(100, max(0, risk_score))

    if risk_level not in RISK_LEVELS:
        risk_level = "MEDIUM"
    if recommendation not in RECOMMENDATIONS:
        recommendation = "REQUEST_CHANGES"

    return RiskReport(
        risk_level=risk_level,
        risk_score=risk_score,
        summary=str(payload.get("summary", "")),
        security_issues=_coerce_str_list(payload.get("security_issues")),
        logic_issues=_coerce_str_list(payload.get("logic_issues")),
        suggested_tests=_coerce_str_list(payload.get("suggested_tests")),
        recommendation=recommendation,
        reasoning=str(payload.get("reasoning", "")),
    )


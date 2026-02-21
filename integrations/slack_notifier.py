from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def send_slack_alert(pr_data: dict, report: dict, webhook_url: str | None = None) -> bool:
    webhook_url = webhook_url or os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return False

    risk_level = report.get("risk_level", "UNKNOWN")
    payload = {
        "text": f"HIGH RISK PR Detected - {risk_level}",
        "attachments": [
            {
                "color": "#FF0000" if risk_level == "CRITICAL" else "#FF8C00",
                "fields": [
                    {"title": "PR Title", "value": pr_data.get("title", ""), "short": True},
                    {"title": "Author", "value": pr_data.get("author", ""), "short": True},
                    {
                        "title": "Risk Score",
                        "value": f"{report.get('risk_score', 0)}/100",
                        "short": True,
                    },
                    {
                        "title": "Recommendation",
                        "value": report.get("recommendation", "REQUEST_CHANGES"),
                        "short": True,
                    },
                    {"title": "Summary", "value": report.get("summary", "")},
                ],
            }
        ],
    }

    req = urllib.request.Request(
        webhook_url,
        method="POST",
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload).encode("utf-8"),
    )
    try:  # pragma: no cover - network-dependent
        with urllib.request.urlopen(req, timeout=10):
            return True
    except (urllib.error.URLError, TimeoutError):
        return False


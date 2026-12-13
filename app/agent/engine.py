
import os
import json
import time
import urllib.request

from app.database import get_connection
from app.agent.tools import (
    search_logs,
    check_ip_reputation,
    search_previous_cases
)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/chat"
)
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


def investigate_alert(alert_id):
    start_time = time.time()
    connection = get_connection()

    alert = connection.execute("""
        SELECT alerts.*, security_events.source_ip
        FROM alerts
        LEFT JOIN security_events
        ON alerts.event_id = security_events.id
        WHERE alerts.id = ?
    """, (alert_id,)).fetchone()

    connection.close()

    if alert is None:
        raise ValueError(f"Alert {alert_id} not found")

    source_ip = alert["source_ip"]
    logs = search_logs(source_ip) if source_ip else []
    reputation = check_ip_reputation(source_ip) if source_ip else {}
    previous_cases = search_previous_cases(source_ip) if source_ip else []

    trace = [
        {"tool": "search_logs", "result_count": len(logs)},
        {"tool": "check_ip_reputation", "result": reputation},
        {"tool": "search_previous_cases", "result_count": len(previous_cases)}
    ]

    ai_status = "completed"

    prompt = f"""
You are a cybersecurity SOC analyst.
Analyze this alert using only the supplied evidence.

Alert: {alert['title']}
Severity: {alert['severity']}
Description: {alert['description']}
Source IP: {source_ip}
Logs: {json.dumps(logs, default=str)}
IP Reputation: {json.dumps(reputation, default=str)}
Previous Cases: {json.dumps(previous_cases, default=str)}

Return only valid JSON:
{{
  "suggested_verdict": "Needs Analyst Review",
  "confidence": 0.5,
  "reason": "Evidence-based explanation"
}}

Allowed verdicts: True Positive, False Positive,
Needs Analyst Review, Insufficient Evidence.
Confidence must be between 0 and 1.
"""

    try:
        payload = {
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "format": "json"
        }

        request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            output = json.loads(response.read().decode("utf-8"))

        ai_result = json.loads(output["message"]["content"])

        allowed = [
            "True Positive",
            "False Positive",
            "Needs Analyst Review",
            "Insufficient Evidence"
        ]

        verdict = ai_result.get("suggested_verdict")
        if verdict not in allowed:
            verdict = "Needs Analyst Review"

        confidence = float(ai_result.get("confidence", 0.5))
        confidence = max(0.0, min(1.0, confidence))

        trace.append({
            "tool": "local_qwen_ai",
            "result": {
                "verdict": verdict,
                "confidence": confidence,
                "reason": ai_result.get("reason", "")
            }
        })

    except Exception as error:
        ai_status = "fallback"

        if reputation.get("status") == "listed" and len(logs) >= 3:
            verdict, confidence = "True Positive", 0.90
        elif len(logs) >= 3:
            verdict, confidence = "Needs Analyst Review", 0.65
        else:
            verdict, confidence = "Insufficient Evidence", 0.30

        trace.append({
            "tool": "local_qwen_ai",
            "result": f"AI unavailable; fallback used: {error}"
        })

    return {
        "alert_id": alert_id,
        "source_ip": source_ip,
        "suggested_verdict": verdict,
        "confidence": confidence,
        "log_count": len(logs),
        "reputation": reputation,
        "previous_case_count": len(previous_cases),
        "ai_status": ai_status,
        "trace": trace,
        "duration_ms": int((time.time() - start_time) * 1000)
    }

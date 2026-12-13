import os
import json
import time
import urllib.request
import urllib.error

from app.database import get_connection
from app.agent.tools import (
    search_logs,
    check_ip_reputation,
    search_previous_cases,
)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/chat"
)
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:1.5b")


def ask_local_ai(alert, source_ip, logs, reputation, previous_cases):
    prompt = f"""
You are a cybersecurity SOC analyst assistant.

Analyze this security alert using ONLY the supplied evidence.

Alert: {alert['title']}
Severity: {alert['severity']}
Description: {alert['description']}
Source IP: {source_ip}

Log evidence:
{json.dumps(logs, default=str)}

IP reputation:
{json.dumps(reputation, default=str)}

Previous cases:
{json.dumps(previous_cases, default=str)}

Return ONLY valid JSON in this format:
{{
  "suggested_verdict": "True Positive",
  "confidence": 0.85,
  "reason": "Short explanation"
}}

Allowed verdicts:
True Positive, False Positive, Needs Analyst Review, Insufficient Evidence.

Do not invent evidence. If evidence is insufficient, choose
Needs Analyst Review or Insufficient Evidence.
Confidence must be between 0 and 1.
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "format": "json"
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    return json.loads(result["message"]["content"])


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
    reputation = (
        check_ip_reputation(source_ip)
        if source_ip else {"status": "unknown"}
    )
    previous_cases = (
        search_previous_cases(source_ip)
        if source_ip else []
    )

    trace = [
        {"tool": "search_logs", "result_count": len(logs)},
        {"tool": "check_ip_reputation", "result": reputation},
        {
            "tool": "search_previous_cases",
            "result_count": len(previous_cases)
        }
    ]

    ai_status = "completed"

    try:
        ai_result = ask_local_ai(
            alert,
            source_ip,
            logs,
            reputation,
            previous_cases
        )

        allowed_verdicts = [
            "True Positive",
            "False Positive",
            "Needs Analyst Review",
            "Insufficient Evidence"
        ]

        verdict = ai_result.get(
            "suggested_verdict",
            "Needs Analyst Review"
        )

        if verdict not in allowed_verdicts:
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
            verdict = "True Positive"
            confidence = 0.90
        elif len(logs) >= 3:
            verdict = "Needs Analyst Review"
            confidence = 0.65
        else:
            verdict = "Insufficient Evidence"
            confidence = 0.30

        trace.append({
            "tool": "local_qwen_ai",
            "result": f"AI unavailable; fallback used: {error}"
        })

    duration_ms = int((time.time() - start_time) * 1000)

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
        "duration_ms": duration_ms
    }

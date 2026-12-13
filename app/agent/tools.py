import json
from app.database import get_connection


def search_logs(source_ip, limit=20):
    """Search security events associated with an IP address."""

    connection = get_connection()

    events = connection.execute(
        """
        SELECT id, source, event_type, timestamp,
               hostname, username, source_ip, raw_log
        FROM security_events
        WHERE source_ip = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (source_ip, limit)
    ).fetchall()

    results = [dict(event) for event in events]

    connection.close()

    return results

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent
REPUTATION_FILE = BASE_DIR / "data" / "reputation" / "known_bad_ips.txt"


def check_ip_reputation(source_ip):
    """Check an IP against the local reputation list."""

    if not REPUTATION_FILE.exists():
        return {
            "ip": source_ip,
            "status": "unknown",
            "message": "Reputation file not found"
        }

    with open(REPUTATION_FILE, "r", encoding="utf-8") as file:
        known_bad_ips = {
            line.strip()
            for line in file
            if line.strip()
        }

    if source_ip in known_bad_ips:
        return {
            "ip": source_ip,
            "status": "listed",
            "message": "IP found in local test reputation list"
        }

    return {
        "ip": source_ip,
        "status": "not_listed",
        "message": "IP not found in local reputation list"
    }

def search_previous_cases(source_ip):
    """Find previous cases associated with an IP address."""

    connection = get_connection()

    cases = connection.execute(
        """
        SELECT
            cases.id AS case_id,
            cases.status,
            cases.assigned_to,
            cases.verdict,
            cases.closure_reason,
            alerts.title,
            alerts.severity,
            security_events.source_ip
        FROM cases
        JOIN alerts ON cases.alert_id = alerts.id
        JOIN security_events ON alerts.event_id = security_events.id
        WHERE security_events.source_ip = ?
        ORDER BY cases.id DESC
        LIMIT 10
        """,
        (source_ip,)
    ).fetchall()

    results = [dict(case) for case in cases]

    connection.close()

    return results

def lookup_process_tree(hostname):
    """Find process relationships from structured security logs."""

    connection = get_connection()

    events = connection.execute(
        """
        SELECT id, timestamp, hostname, raw_log
        FROM security_events
        WHERE hostname = ?
        ORDER BY id DESC
        LIMIT 100
        """,
        (hostname,)
    ).fetchall()

    connection.close()

    processes = []

    for event in events:
        try:
            log_data = json.loads(event["raw_log"])

            if not isinstance(log_data, dict):
                continue

            process_id = log_data.get("process_id")
            parent_id = log_data.get("parent_process_id")

            if process_id is not None:
                processes.append({
                    "event_id": event["id"],
                    "timestamp": event["timestamp"],
                    "hostname": event["hostname"],
                    "process_id": process_id,
                    "process_name": log_data.get("process_name"),
                    "parent_process_id": parent_id,
                    "parent_process_name": log_data.get(
                        "parent_process_name"
                    )
                })

        except (json.JSONDecodeError, TypeError):
            continue

    return processes


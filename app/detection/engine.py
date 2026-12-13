
from app.database import get_connection


def detect_brute_force():
    connection = get_connection()

    suspicious_ips = connection.execute("""
        WITH latest AS (
            SELECT
                source_ip,
                username,
                MAX(timestamp) AS latest_timestamp
            FROM security_events
            WHERE event_type = 'failed_login'
              AND timestamp IS NOT NULL
            GROUP BY source_ip, username
        )
        SELECT
            e.source_ip,
            e.username,
            COUNT(DISTINCT e.raw_log) AS attempts,
            MAX(e.id) AS latest_event_id
        FROM security_events e
        JOIN latest l
          ON e.source_ip = l.source_ip
         AND e.username = l.username
        WHERE e.event_type = 'failed_login'
          AND e.timestamp IS NOT NULL
          AND datetime(e.timestamp) >=
              datetime(l.latest_timestamp, '-10 minutes')
          AND datetime(e.timestamp) <= datetime(l.latest_timestamp)
        GROUP BY e.source_ip, e.username
        HAVING COUNT(DISTINCT e.raw_log) >= 3
    """).fetchall()

    alerts_created = 0

    for item in suspicious_ips:
        title = (
            f"Possible brute-force attack from {item['source_ip']}"
        )

        existing = connection.execute("""
            SELECT id FROM alerts
            WHERE title = ? AND status = 'open'
        """, (title,)).fetchone()

        if existing:
            continue

        connection.execute("""
            INSERT INTO alerts
            (title, severity, description, event_id)
            VALUES (?, ?, ?, ?)
        """, (
            title,
            "HIGH",
            f"{item['attempts']} distinct failed login attempts "
            f"for user {item['username']} from "
            f"{item['source_ip']} within 10 minutes.",
            item["latest_event_id"]
        ))

        alerts_created += 1

    connection.commit()
    connection.close()

    print(f"Detection completed. New alerts: {alerts_created}")


if __name__ == "__main__":
    detect_brute_force()


import json

from app.database import get_connection
from app.ingestion.windows_parser import parse_windows_event


def ingest_windows_logs(file_path):
    connection = get_connection()
    inserted = 0

    with open(file_path, "r", encoding="utf-8") as file:
        events = json.load(file)

    for event in events:
        parsed = parse_windows_event(event)

        if parsed is None:
            continue

        connection.execute(
            """
            INSERT INTO security_events
            (source, event_type, timestamp, username, source_ip, raw_log)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                parsed["source"],
                parsed["event_type"],
                parsed["timestamp"],
                parsed["username"],
                parsed["source_ip"],
                parsed["raw_log"]
            )
        )

        inserted += 1

    connection.commit()
    connection.close()

    return inserted

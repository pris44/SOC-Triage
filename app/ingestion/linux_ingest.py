
from app.database import get_connection
from app.ingestion.linux_parser import parse_linux_auth_log


def ingest_linux_logs(file_path):
    connection = get_connection()
    inserted = 0

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            event = parse_linux_auth_log(line)

            if event is None:
                continue

            connection.execute(
                """
                INSERT INTO security_events
                (source, event_type, timestamp, username, source_ip, raw_log)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    event["source"],
                    event["event_type"],
                    event["timestamp"],
                    event["username"],
                    event["source_ip"],
                    event["raw_log"]
                )
            )

            inserted += 1

    connection.commit()
    connection.close()

    return inserted

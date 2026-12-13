
from app.database import get_connection

connection = get_connection()

for i in range(2):
    connection.execute("""
        INSERT INTO security_events
        (source, event_type, timestamp, hostname,
         username, source_ip, raw_log)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        "Linux",
        "failed_login",
        f"2026-12-05 09:1{i+2}:00",
        "linux-server-01",
        "admin",
        "192.168.1.50",
        "Failed password for admin from 192.168.1.50"
    ))

connection.commit()
connection.close()

print("2 additional test events inserted!")

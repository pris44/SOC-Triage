
from app.database import get_connection

sample_events = [
    {
        "source": "Linux",
        "event_type": "failed_login",
        "timestamp": "2026-12-05 09:10:00",
        "hostname": "linux-server-01",
        "username": "admin",
        "source_ip": "192.168.1.50",
        "raw_log": "Failed password for admin from 192.168.1.50"
    },
    {
        "source": "Linux",
        "event_type": "failed_login",
        "timestamp": "2026-12-05 09:11:00",
        "hostname": "linux-server-01",
        "username": "admin",
        "source_ip": "192.168.1.50",
        "raw_log": "Failed password for admin from 192.168.1.50"
    },
    {
        "source": "Linux",
        "event_type": "failed_login",
        "timestamp": "2026-12-05 09:12:00",
        "hostname": "linux-server-01",
        "username": "admin",
        "source_ip": "192.168.1.50",
        "raw_log": "Failed password for admin from 192.168.1.50"
    },
    {
        "source": "Linux",
        "event_type": "failed_login",
        "timestamp": "2026-12-05 09:13:00",
        "hostname": "linux-server-01",
        "username": "admin",
        "source_ip": "192.168.1.50",
        "raw_log": "Failed password for admin from 192.168.1.50"
    },
    {
        "source": "Windows",
        "event_type": "new_admin_user",
        "timestamp": "2026-12-05 09:15:00",
        "hostname": "windows-pc-01",
        "username": "newuser",
        "source_ip": "192.168.1.60",
        "raw_log": "A new administrator account was created"
    }
]

connection = get_connection()

for event in sample_events:
    connection.execute(
        """
        INSERT INTO security_events
        (source, event_type, timestamp, hostname,
         username, source_ip, raw_log)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event["source"],
            event["event_type"],
            event["timestamp"],
            event["hostname"],
            event["username"],
            event["source_ip"],
            event["raw_log"]
        )
    )

connection.commit()
connection.close()

print("5 sample security events inserted successfully!")

from app.database import get_connection

connection = get_connection()

count = connection.execute("""
    SELECT COUNT(*) FROM security_events
    WHERE source = 'windows'
      AND event_type = 'failed_login'
      AND source_ip = '192.168.1.70'
      AND username = 'admin'
""").fetchone()[0]

if count < 3:
    connection.execute("""
        INSERT INTO security_events
        (source, event_type, username, source_ip, raw_log)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "windows",
        "failed_login",
        "admin",
        "192.168.1.70",
        "Synthetic third failed Windows login"
    ))
    connection.commit()
    print("Third failed login event added!")
else:
    print("Three or more events already exist.")

connection.close()
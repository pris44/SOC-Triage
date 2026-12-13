from app.database import get_connection

connection = get_connection()

rows = connection.execute("""
    SELECT id, source, event_type, username, source_ip
    FROM security_events
    WHERE source = 'linux'
    ORDER BY id DESC
    LIMIT 4
""").fetchall()

print("===== STORED LINUX EVENTS =====")

for row in rows:
    print(dict(row))

connection.close()
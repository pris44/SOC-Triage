from app.database import get_connection

connection = get_connection()

alerts = connection.execute(
    "SELECT id, title, severity, status FROM alerts"
).fetchall()

for alert in alerts:
    print(dict(alert))

connection.close()
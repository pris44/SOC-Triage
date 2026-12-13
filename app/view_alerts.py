
from app.database import get_connection

connection = get_connection()

alerts = connection.execute(
    "SELECT * FROM alerts"
).fetchall()

print("\n========== SOC ALERTS ==========\n")

if not alerts:
    print("No alerts found.")
else:
    for alert in alerts:
        print("Alert ID:", alert["id"])
        print("Title:", alert["title"])
        print("Severity:", alert["severity"])
        print("Description:", alert["description"])
        print("Status:", alert["status"])
        print("--------------------------------")

connection.close()

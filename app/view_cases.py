
from app.database import get_connection

connection = get_connection()

cases = connection.execute("""
    SELECT
        cases.id,
        cases.alert_id,
        cases.status,
        cases.assigned_to,
        cases.verdict,
        cases.closure_reason,
        alerts.title,
        alerts.severity
    FROM cases
    LEFT JOIN alerts ON cases.alert_id = alerts.id
    ORDER BY cases.id DESC
""").fetchall()

print("\n========== SOC INVESTIGATION CASES ==========\n")

if not cases:
    print("No cases found.")
else:
    for case in cases:
        print(f"Case ID: {case['id']}")
        print(f"Alert ID: {case['alert_id']}")
        print(f"Alert: {case['title']}")
        print(f"Severity: {case['severity']}")
        print(f"Status: {case['status']}")
        print(f"Assigned To: {case['assigned_to']}")
        print(f"Verdict: {case['verdict']}")
        print(f"Closure Reason: {case['closure_reason']}")
        print("--------------------------------------------")

connection.close()


from app.database import get_connection
import json

connection = get_connection()

runs = connection.execute("""
    SELECT *
    FROM agent_runs
    ORDER BY id DESC
""").fetchall()

print("\n===== AGENT INVESTIGATION HISTORY =====")

for run in runs:
    print("\nRun ID:", run["id"])
    print("Case ID:", run["case_id"])
    print("Status:", run["status"])
    print("Suggested Verdict:", run["suggested_verdict"])
    print("Confidence:", run["confidence"])
    print("Duration:", run["duration_ms"], "ms")

    print("Investigation Trace:")
    trace = json.loads(run["trace_json"])

    for step in trace:
        print(step)

connection.close()

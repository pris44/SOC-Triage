
import json

from app.database import get_connection
from app.agent.engine import investigate_alert


def run_and_save(alert_id):
    result = investigate_alert(alert_id)

    if "error" in result:
        print(result["error"])
        return

    connection = get_connection()

    case = connection.execute(
        "SELECT id FROM cases WHERE alert_id = ?",
        (alert_id,)
    ).fetchone()

    if case is None:
        print("No investigation case exists for this alert.")
        connection.close()
        return

    connection.execute(
        """
        INSERT INTO agent_runs
        (case_id, status, suggested_verdict, confidence,
         trace_json, duration_ms)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            case["id"],
            "completed",
            result["suggested_verdict"],
            result["confidence"],
            json.dumps(result["trace"]),
            result["duration_ms"]
        )
    )

    connection.commit()
    connection.close()

    print("Investigation result saved successfully!")
    print("Case ID:", case["id"])
    print("Suggested verdict:", result["suggested_verdict"])
    print("Confidence:", result["confidence"])


if __name__ == "__main__":
    run_and_save(1)

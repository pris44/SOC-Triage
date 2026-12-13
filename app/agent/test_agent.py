
from app.agent.engine import investigate_alert

if __name__ == "__main__":
    result = investigate_alert(2)

    print("\n===== LOCAL AI SOC INVESTIGATION =====")
    print("Alert ID:", result["alert_id"])
    print("Source IP:", result["source_ip"])
    print("AI Status:", result["ai_status"])
    print("Suggested Verdict:", result["suggested_verdict"])
    print("Confidence:", result["confidence"])
    print("Duration:", result["duration_ms"], "ms")

    print("\nInvestigation Trace:")
    for item in result["trace"]:
        print(item)

    print("\n===== INVESTIGATION COMPLETED =====")

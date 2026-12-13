
from app.database import initialize_database

initialize_database()

print("SOC database created successfully!")
print("Tables: security_events, alerts, cases, agent_runs")

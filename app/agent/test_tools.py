
from app.database import get_connection
from app.agent.tools import (
    search_logs,
    check_ip_reputation,
    search_previous_cases,
    lookup_process_tree
)

test_ip = "192.168.1.50"

print("\n===== SOC AGENT TOOL TESTS =====")

print("\n1. LOG SEARCH")
logs = search_logs(test_ip)
print(f"Events found: {len(logs)}")

print("\n2. IP REPUTATION")
print(check_ip_reputation(test_ip))

print("\n3. PREVIOUS CASE SEARCH")
cases = search_previous_cases(test_ip)
print(f"Previous cases found: {len(cases)}")
for case in cases:
    print(case)

print("\n4. PROCESS TREE LOOKUP")
connection = get_connection()
host = connection.execute(
    "SELECT hostname FROM security_events "
    "WHERE hostname IS NOT NULL LIMIT 1"
).fetchone()
connection.close()

if host:
    processes = lookup_process_tree(host["hostname"])
    print(f"Processes found: {len(processes)}")
else:
    print("No hostname available for testing.")

print("\n===== TESTS COMPLETED =====")

from app.ingestion.windows_parser import parse_windows_event

sample_event = {
    "EventID": 4625,
    "TargetUserName": "admin",
    "IpAddress": "192.168.1.70"
}

result = parse_windows_event(sample_event)

print("===== WINDOWS EVENT PARSER TEST =====")
print(result)
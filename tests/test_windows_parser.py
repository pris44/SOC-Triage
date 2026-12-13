from app.ingestion.windows_parser import parse_windows_event


def test_windows_failed_login():
    event = {
        "EventID": 4625,
        "TargetUserName": "admin",
        "IpAddress": "192.168.1.70"
    }

    result = parse_windows_event(event)

    assert result["event_type"] == "failed_login"
    assert result["username"] == "admin"
    assert result["source_ip"] == "192.168.1.70"
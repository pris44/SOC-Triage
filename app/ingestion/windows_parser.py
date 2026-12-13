
def parse_windows_event(event):
    event_id = event.get("EventID") or event.get("event_id")
    username = event.get("TargetUserName") or event.get("username")
    source_ip = event.get("IpAddress") or event.get("source_ip")
    timestamp = event.get("TimeCreated") or event.get("timestamp")

    if str(event_id) == "4625":
        event_type = "failed_login"
    elif str(event_id) == "4624":
        event_type = "successful_login"
    elif str(event_id) == "4720":
        event_type = "new_user_created"
    else:
        return None

    return {
        "source": "windows",
        "event_type": event_type,
        "username": username,
        "source_ip": source_ip,
        "timestamp": timestamp,
        "raw_log": str(event)
    }

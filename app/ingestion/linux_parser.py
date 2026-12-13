
import re
from datetime import datetime


def parse_linux_auth_log(line):
    """Parse a Linux authentication log line."""

    timestamp_match = re.search(
        r"^(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})",
        line
    )

    timestamp = None

    if timestamp_match:
        parsed_time = datetime.strptime(
            f"{datetime.now().year} {timestamp_match.group(1)}",
            "%Y %b %d %H:%M:%S"
        )
        timestamp = parsed_time.strftime("%Y-%m-%d %H:%M:%S")

    failed_login = re.search(
        r"Failed password for (?:invalid user )?(\w+) from ([\d.]+)",
        line
    )

    if failed_login:
        return {
            "source": "linux",
            "event_type": "failed_login",
            "username": failed_login.group(1),
            "source_ip": failed_login.group(2),
            "timestamp": timestamp,
            "raw_log": line.strip()
        }

    successful_login = re.search(
        r"Accepted password for (\w+) from ([\d.]+)",
        line
    )

    if successful_login:
        return {
            "source": "linux",
            "event_type": "successful_login",
            "username": successful_login.group(1),
            "source_ip": successful_login.group(2),
            "timestamp": timestamp,
            "raw_log": line.strip()
        }

    return None

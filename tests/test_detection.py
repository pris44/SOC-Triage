
import sqlite3

from app.detection import engine


def test_brute_force_detection_uses_10_minute_window(
    tmp_path, monkeypatch
):
    db_path = tmp_path / "test_soc.db"

    def test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(engine, "get_connection", test_connection)

    connection = test_connection()

    connection.executescript("""
        CREATE TABLE security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            event_type TEXT,
            timestamp TEXT,
            username TEXT,
            source_ip TEXT,
            raw_log TEXT
        );

        CREATE TABLE alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            severity TEXT,
            description TEXT,
            event_id INTEGER,
            status TEXT DEFAULT 'open'
        );
    """)

    events = [
        ("linux", "failed_login", "2026-12-06 10:00:00",
         "admin", "192.168.1.50", "failure-1"),
        ("linux", "failed_login", "2026-12-06 10:01:00",
         "admin", "192.168.1.50", "failure-2"),
        ("linux", "failed_login", "2026-12-06 10:02:00",
         "admin", "192.168.1.50", "failure-3"),
        ("windows", "failed_login", "2026-12-06 10:03:00",
         "admin", "192.168.1.70", "failure-4"),
        ("windows", "failed_login", "2026-12-06 10:04:00",
         "admin", "192.168.1.70", "failure-5"),
        ("windows", "failed_login", "2026-12-06 10:05:00",
         "admin", "192.168.1.70", "failure-6"),
        ("linux", "successful_login", "2026-12-06 10:06:00",
         "user1", "192.168.1.80", "success-1"),
                 # Duplicate event: should not increase the distinct attempt count
        ("linux", "failed_login", "2026-12-06 10:00:00", "admin", "192.168.1.50", "failure-1"),

        # Only 2 attempts: should NOT trigger an alert
        ("linux", "failed_login", "2026-12-06 10:00:00", "admin", "192.168.1.100", "failure-7"),
        ("linux", "failed_login", "2026-12-06 10:01:00", "admin", "192.168.1.100", "failure-8"),

        # 3 attempts, but spread beyond 10 minutes: should NOT trigger
        ("linux", "failed_login", "2026-12-06 10:00:00", "admin", "192.168.1.90", "failure-9"),
        ("linux", "failed_login", "2026-12-06 10:20:00", "admin", "192.168.1.90", "failure-10"),
        ("linux", "failed_login", "2026-12-06 10:21:00", "admin", "192.168.1.90", "failure-11"),
    ]

    connection.executemany("""
        INSERT INTO security_events
        (source, event_type, timestamp, username, source_ip, raw_log)
        VALUES (?, ?, ?, ?, ?, ?)
    """, events)

    connection.commit()
    connection.close()

    engine.detect_brute_force()

    connection = test_connection()
    alerts = connection.execute(
        "SELECT title FROM alerts ORDER BY title"
    ).fetchall()
    connection.close()

    titles = [alert["title"] for alert in alerts]

    assert len(titles) == 2
    assert any("192.168.1.50" in title for title in titles)
    assert any("192.168.1.70" in title for title in titles)
    assert not any("192.168.1.80" in title for title in titles)

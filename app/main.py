
import json
import urllib.request
from html import escape

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse

from app.database import get_connection
from app.agent.save_run import run_and_save
from reports.daily_report import REPORT_DIR


app = FastAPI(title="SOC Triage Console")


@app.get("/daily-report")
def daily_report():
    report_file = REPORT_DIR / "daily_soc_report.html"

    if not report_file.exists():
        return {"error": "Report not generated yet"}

    return FileResponse(report_file)


@app.get("/", response_class=HTMLResponse)
def dashboard():
    connection = get_connection()

    total_alerts = connection.execute(
        "SELECT COUNT(*) FROM alerts"
    ).fetchone()[0]

    high_alerts = connection.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity = 'HIGH'"
    ).fetchone()[0]

    open_alerts = connection.execute(
        "SELECT COUNT(*) FROM alerts WHERE status = 'open'"
    ).fetchone()[0]

    total_events = connection.execute(
        "SELECT COUNT(*) FROM security_events"
    ).fetchone()[0]

    alerts = connection.execute(
        "SELECT * FROM alerts ORDER BY id DESC"
    ).fetchall()

    connection.close()

    rows = ""

    for alert in alerts:
        rows += f"""
        <tr>
            <td>{alert['id']}</td>
            <td><a href="/alerts/{alert['id']}">{escape(str(alert['title']))}</a></td>
            <td>{escape(str(alert['severity']))}</td>
            <td>{escape(str(alert['status']))}</td>
        </tr>
        """

    return f"""
    <html>
    <head>
        <title>SOC Triage Dashboard</title>
        <style>
            body {{
                background: #101827;
                color: white;
                font-family: Arial;
                padding: 30px;
            }}
            .cards {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 15px;
            }}
            .card {{
                background: #1e293b;
                padding: 20px;
                border-radius: 10px;
            }}
            .number {{
                font-size: 30px;
                font-weight: bold;
                color: #38bdf8;
            }}
            table {{
                width: 100%;
                margin-top: 30px;
                border-collapse: collapse;
                background: #1e293b;
            }}
            th, td {{
                padding: 15px;
                border-bottom: 1px solid #334155;
                text-align: left;
            }}
            a {{ color: #38bdf8; }}
        </style>
    </head>
    <body>
        <h1>🛡️ SOC Triage Console</h1>
        <p><a href="/agent-runs">View Agent Investigation History</a></p>
        <p><a href="/ai-health">Check AI Model Health</a></p>
        <p><a href="/daily-report">View Daily SOC Report</a></p>
        <p>Security Operations Dashboard</p>

        <div class="cards">
            <div class="card">Total Alerts
                <div class="number">{total_alerts}</div>
            </div>
            <div class="card">High Severity
                <div class="number">{high_alerts}</div>
            </div>
            <div class="card">Open Alerts
                <div class="number">{open_alerts}</div>
            </div>
            <div class="card">Security Events
                <div class="number">{total_events}</div>
            </div>
        </div>

        <h2>Alert Queue</h2>
        <table>
            <tr>
                <th>ID</th>
                <th>Alert</th>
                <th>Severity</th>
                <th>Status</th>
            </tr>
            {rows}
        </table>
    </body>
    </html>
    """


@app.get("/alerts/{alert_id}", response_class=HTMLResponse)
def alert_details(alert_id: int):
    connection = get_connection()

    alert = connection.execute(
        "SELECT * FROM alerts WHERE id = ?",
        (alert_id,)
    ).fetchone()

    if alert is None:
        connection.close()
        return HTMLResponse("<h1>Alert not found</h1>", status_code=404)

    event = connection.execute(
        "SELECT * FROM security_events WHERE id = ?",
        (alert["event_id"],)
    ).fetchone()

    case = connection.execute(
        "SELECT * FROM cases WHERE alert_id = ? ORDER BY id DESC LIMIT 1",
        (alert_id,)
    ).fetchone()

    # Create a case automatically if this alert does not have one.
    if case is None:
        connection.execute(
            "INSERT INTO cases (alert_id, status) VALUES (?, ?)",
            (alert_id, "open")
        )
        connection.commit()

        case = connection.execute(
            "SELECT * FROM cases WHERE alert_id = ? ORDER BY id DESC LIMIT 1",
            (alert_id,)
        ).fetchone()

    connection.close()

    if case is None:
        return HTMLResponse(
            "<h1>Could not create investigation case.</h1>",
            status_code=500
        )

    case_id = case["id"]

    event_details = "<p>No linked security event found.</p>"

    if event:
        event_details = f"""
        <p><b>Event type:</b> {escape(str(event['event_type']))}</p>
        <p><b>Timestamp:</b> {escape(str(event['timestamp']))}</p>
        <p><b>Hostname:</b> {escape(str(event['hostname']))}</p>
        <p><b>Username:</b> {escape(str(event['username']))}</p>
        <p><b>Source IP:</b> {escape(str(event['source_ip']))}</p>
        <h3>Raw Log Evidence</h3>
        <pre>{escape(str(event['raw_log']))}</pre>
        """

    if case["comments"]:
        comments_html = f"""
        <h2>Analyst Comments</h2>
        <pre>{escape(case['comments'])}</pre>
        """
    else:
        comments_html = "<p>No analyst comments yet.</p>"

    return f"""
    <html>
    <head>
        <title>Alert Details</title>
        <style>
            body {{
                background: #101827;
                color: white;
                font-family: Arial;
                padding: 30px;
            }}
            .panel {{
                background: #1e293b;
                padding: 25px;
                border-radius: 10px;
                margin-top: 20px;
            }}
            a {{ color: #38bdf8; }}
            pre {{
                white-space: pre-wrap;
                background: #0f172a;
                padding: 15px;
                border-radius: 8px;
            }}
            button {{
                padding: 9px 15px;
                margin: 5px;
                cursor: pointer;
            }}
        </style>
    </head>
    <body>
        <a href="/">← Back to Dashboard</a>
        <h1>Alert Investigation</h1>

        <div class="panel">
            <h2>{escape(str(alert['title']))}</h2>
            <p><b>Alert ID:</b> {alert['id']}</p>
            <p><b>Severity:</b> {escape(str(alert['severity']))}</p>
            <p><b>Status:</b> {escape(str(alert['status']))}</p>
            <p><b>Description:</b> {escape(str(alert['description']))}</p>

            <h3>AI Agent Investigation</h3>
            <form action="/alerts/{alert_id}/run-agent" method="post">
                <button type="submit">Run AI Investigation</button>
            </form>

            <h3>Investigation Verdict</h3>

            <form action="/cases/{case_id}/verdict?verdict=True%20Positive" method="post">
                <button type="submit">True Positive</button>
            </form>

            <form action="/cases/{case_id}/verdict?verdict=False%20Positive" method="post">
                <button type="submit">False Positive</button>
            </form>

            <form action="/cases/{case_id}/verdict?verdict=Benign" method="post">
                <button type="submit">Benign</button>
            </form>

            <h3>Close Investigation Case</h3>
            <form action="/cases/{case_id}/close?reason=Investigation%20completed" method="post">
                <button type="submit">Close Case</button>
            </form>

            <form action="/cases/{case_id}/assign?analyst=Analyst1" method="post">
                <button type="submit">Assign to Analyst1</button>
            </form>

            <form action="/alerts/{alert_id}/create-case" method="post">
                <button type="submit">Create Investigation Case</button>
            </form>
        </div>

        <div class="panel">
            <h2>Supporting Evidence</h2>
            {event_details}
            {comments_html}

            <form action="/cases/{case_id}/comment" method="post">
                <h3>Add Analyst Comment</h3>
                <textarea name="comment" rows="4" required
                    placeholder="Enter your investigation notes here"></textarea>
                <br>
                <button type="submit">Save Comment</button>
            </form>
        </div>
    </body>
    </html>
    """


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/alerts/{alert_id}/create-case")
def create_case(alert_id: int):
    connection = get_connection()

    alert = connection.execute(
        "SELECT id FROM alerts WHERE id = ?",
        (alert_id,)
    ).fetchone()

    if alert is None:
        connection.close()
        return HTMLResponse("Alert not found", status_code=404)

    existing_case = connection.execute(
        "SELECT id FROM cases WHERE alert_id = ?",
        (alert_id,)
    ).fetchone()

    if existing_case is None:
        connection.execute(
            "INSERT INTO cases (alert_id, status) VALUES (?, ?)",
            (alert_id, "open")
        )
        connection.commit()

    connection.close()

    return RedirectResponse(
        url=f"/alerts/{alert_id}",
        status_code=303
    )


@app.post("/cases/{case_id}/assign")
def assign_case(case_id: int, analyst: str):
    connection = get_connection()

    case = connection.execute(
        "SELECT alert_id FROM cases WHERE id = ?",
        (case_id,)
    ).fetchone()

    if case is None:
        connection.close()
        return HTMLResponse("Case not found", status_code=404)

    connection.execute(
        "UPDATE cases SET assigned_to = ? WHERE id = ?",
        (analyst, case_id)
    )

    connection.commit()
    alert_id = case["alert_id"]
    connection.close()

    return RedirectResponse(
        url=f"/alerts/{alert_id}",
        status_code=303
    )


@app.post("/cases/{case_id}/verdict")
def update_verdict(case_id: int, verdict: str):
    allowed_verdicts = ["True Positive", "False Positive", "Benign"]

    if verdict not in allowed_verdicts:
        return HTMLResponse("Invalid verdict", status_code=400)

    connection = get_connection()

    case = connection.execute(
        "SELECT alert_id FROM cases WHERE id = ?",
        (case_id,)
    ).fetchone()

    if case is None:
        connection.close()
        return HTMLResponse("Case not found", status_code=404)

    connection.execute(
        "UPDATE cases SET verdict = ? WHERE id = ?",
        (verdict, case_id)
    )

    connection.commit()
    alert_id = case["alert_id"]
    connection.close()

    return RedirectResponse(
        url=f"/alerts/{alert_id}",
        status_code=303
    )


@app.post("/cases/{case_id}/close")
def close_case(case_id: int, reason: str):
    connection = get_connection()

    case = connection.execute(
        "SELECT alert_id FROM cases WHERE id = ?",
        (case_id,)
    ).fetchone()

    if case is None:
        connection.close()
        return HTMLResponse("Case not found", status_code=404)

    connection.execute(
        "UPDATE cases SET status = ?, closure_reason = ? WHERE id = ?",
        ("closed", reason, case_id)
    )

    connection.commit()
    alert_id = case["alert_id"]
    connection.close()

    return RedirectResponse(
        url=f"/alerts/{alert_id}",
        status_code=303
    )


@app.get("/agent-runs", response_class=HTMLResponse)
def agent_runs():
    connection = get_connection()

    runs = connection.execute("""
        SELECT agent_runs.*, cases.alert_id
        FROM agent_runs
        JOIN cases ON agent_runs.case_id = cases.id
        ORDER BY agent_runs.id DESC
    """).fetchall()

    connection.close()

    html = """
    <html>
    <head>
        <title>Agent Investigation History</title>
        <style>
            body { font-family: Arial; background: #f4f6f9; padding: 30px; }
            .card { background: white; padding: 20px; margin-bottom: 20px;
                    border-radius: 10px; }
            pre { background: #eef1f5; padding: 12px; white-space: pre-wrap; }
        </style>
    </head>
    <body>
        <h1>Agent Investigation History</h1>
    """

    for run in runs:
        trace = json.loads(run["trace_json"])

        html += f"""
        <div class="card">
            <h2>Run ID: {run['id']}</h2>
            <p>Case ID: {run['case_id']}</p>
            <p>Status: {run['status']}</p>
            <p>Suggested Verdict: {run['suggested_verdict']}</p>
            <p>Confidence: {run['confidence']}</p>
            <p>Duration: {run['duration_ms']} ms</p>
            <h3>Investigation Trace</h3>
            <pre>{escape(json.dumps(trace, indent=2))}</pre>
            <a href="/alerts/{run['alert_id']}">Open Related Alert</a>
        </div>
        """

    if not runs:
        html += "<p>No agent investigations found.</p>"

    html += "</body></html>"
    return html


@app.post("/cases/{case_id}/comment")
def add_case_comment(case_id: int, comment: str = Form(...)):
    connection = get_connection()

    case = connection.execute(
        "SELECT comments, alert_id FROM cases WHERE id = ?",
        (case_id,)
    ).fetchone()

    if case is None:
        connection.close()
        return {"error": "Case not found"}

    old_comments = case["comments"] or ""
    updated_comments = old_comments + "\n" + comment

    connection.execute(
        "UPDATE cases SET comments = ? WHERE id = ?",
        (updated_comments.strip(), case_id)
    )

    connection.commit()
    alert_id = case["alert_id"]
    connection.close()

    return RedirectResponse(
        url=f"/alerts/{alert_id}",
        status_code=303
    )


@app.get("/ai-health", response_class=HTMLResponse)
def ai_health():
    try:
        request = urllib.request.Request(
            "http://ollama:11434/api/tags"
        )

        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({})
        )

        with opener.open(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        models = [
            model["name"]
            for model in data.get("models", [])
        ]

        model_available = any(
            name.startswith("qwen2.5:1.5b")
            for name in models
        )

        status = "Available" if model_available else "Model Not Found"
        color = "green" if model_available else "orange"
        error_message = ""

    except Exception as error:
        status = "Connection Error"
        color = "red"
        models = []
        error_message = str(error)

    model_list = "".join(
        f"<li>{escape(name)}</li>" for name in models
    )

    return f"""
    <html>
    <body style="font-family:Arial;padding:30px;">
        <h1>AI Model Health</h1>
        <h2 style="color:{color};">Status: {status}</h2>
        <h3>Installed Models</h3>
        <ul>{model_list}</ul>
        <p>Required Model: qwen2.5:1.5b</p>
        <p>Error: {escape(error_message)}</p>
        <a href="/">Back to Dashboard</a>
    </body>
    </html>
    """


@app.post("/alerts/{alert_id}/run-agent")
def run_agent_from_alert(alert_id: int):
    connection = get_connection()

    alert = connection.execute(
        "SELECT id FROM alerts WHERE id = ?",
        (alert_id,)
    ).fetchone()

    if alert is None:
        connection.close()
        return HTMLResponse("Alert not found", status_code=404)

    case = connection.execute(
        "SELECT id FROM cases WHERE alert_id = ?",
        (alert_id,)
    ).fetchone()

    if case is None:
        connection.execute(
            "INSERT INTO cases (alert_id, status) VALUES (?, ?)",
            (alert_id, "open")
        )
        connection.commit()

    connection.close()

    try:
        run_and_save(alert_id)
    except Exception as error:
        return HTMLResponse(
            f"AI investigation failed: {escape(str(error))}",
            status_code=500
        )

    return RedirectResponse(
        url="/agent-runs",
        status_code=303
    )


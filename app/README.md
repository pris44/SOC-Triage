# Agentic SOC Triage Console

## Project Overview
An installable, locally hosted Security Operations Center (SOC) triage console designed for small offices. It collects security logs, detects suspicious login activity, creates alerts, and uses a local AI agent to assist analysts with investigations.

## Key Features
- Linux authentication log ingestion
- Windows event log ingestion
- Brute-force login detection
- Alert dashboard and alert details
- Case management and analyst verdicts
- AI-assisted alert investigation using Ollama
- Investigation history and tool execution traces
- Daily SOC report generation
- SQLite database for local storage

## Technology Stack
- Python
- FastAPI
- SQLite
- Ollama
- Qwen 2.5 1.5B
- HTML
- Pytest

## Installation and Setup

1. Install Python 3.10 or later.
2. Install Ollama and download the model:

```bash
ollama pull qwen2.5:1.5b
```

3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Start the application:

```bash
python -m uvicorn app.main:app --reload
```

5. Open in your browser:

`http://127.0.0.1:8000/`

## Run Tests

```bash
python -m pytest tests -v
```

## Safety
The application is intended for local testing with sample security logs. AI recommendations are advisory only. Analysts must review alerts and make final decisions. No automatic blocking or remediation is performed.

## Project Status
Core ingestion, detection, alert management, AI-assisted investigation, reporting, and automated tests have been implemented. The project uses synthetic/local test data for demonstration.
## Triage Evaluation

The following preliminary evaluation uses two planted failed-login scenarios from the local sample dataset.

| Incident | Source IP | Observed activity | Detection result | Latest AI verdict |
|---|---|---|---|---|
| Incident 1 | 192.168.1.50 | 4 failed admin login attempts | Alert generated | Needs Analyst Review |
| Incident 2 | 192.168.1.70 | 3 failed login attempts | Alert generated | Needs Analyst Review |

### Evaluation Notes
- Both planted login patterns generated alerts.
- The AI investigation completed successfully for both cases.
- The AI recommended analyst review rather than making an unsupported definitive verdict.
- No false positives or missed incidents were established in this two-incident test.
- This is a preliminary evaluation, not a statistically representative accuracy measurement.

### Limitations
The evaluation dataset is small. More benign and malicious scenarios are required to calculate reliable precision, recall, and false-positive rates.

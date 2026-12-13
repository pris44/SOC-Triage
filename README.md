# SOC Triage – Agentic Security Operations Console

## 1. Project Overview

SOC Triage is a locally deployable, AI-assisted Security Operations Center (SOC) triage application designed for small offices. It collects security events, detects suspicious activity, creates alerts, and assists analysts with investigation.

## 2. Key Features

- Linux authentication log parsing.
- Windows security event JSON parsing.
- Brute-force login detection using a 10-minute detection window.
- Security alert dashboard and alert details.
- Case management and analyst verdicts.
- AI-assisted alert investigation using Ollama and Qwen 2.5 1.5B.
- Investigation history with tool execution traces.
- Daily SOC report generation.
- SQLite database storage.
- Docker Compose deployment.

## 3. Technology Stack

- Python
- FastAPI
- SQLite
- Ollama
- Qwen 2.5 1.5B
- Docker and Docker Compose
- HTML

## 4. Installation

### Requirements

- Windows, Linux, or macOS.
- Docker Desktop or Docker Engine with Docker Compose.
- Internet connection for initial Docker image and AI model downloads.
- Sufficient disk space for the Docker images and AI model.

### Windows Installation

1. Install and start Docker Desktop.
2. Extract the release ZIP file.
3. Open the extracted project folder.
4. Double-click `setup.bat`.
5. Wait for the containers and AI model to finish setting up.
6. Open http://127.0.0.1:8000 in your browser.

### Manual Docker Installation

Alternatively, open a terminal in the project directory and run:

```bash
docker compose up -d --build
```

Download the AI model:

```bash
docker exec soc-triage-ollama ollama pull qwen2.5:1.5b
```

Open http://127.0.0.1:8000.

## 5. Configuration

The Docker Compose configuration is stored in `docker-compose.yml`.

Important environment variables:

| Variable | Default Value | Purpose |
|---|---|---|
| OLLAMA_URL | http://ollama:11434/api/chat | Internal Ollama API endpoint |
| MODEL_NAME | qwen2.5:1.5b | AI model used for investigations |

To change the AI model, update `MODEL_NAME` in the Docker Compose configuration and download the selected model into the Ollama container.

The application stores its SQLite database in the `data` directory and generated reports in the `reports` directory.

## 6. How to Use

1. Start the application using `setup.bat` or Docker Compose.
2. Open the SOC dashboard in your browser.
3. Review the available security alerts.
4. Open an alert to inspect its details.
5. Start an AI investigation when required.
6. Review the suggested verdict, confidence, and investigation history.
7. Review generated daily SOC reports.
8. Verify AI recommendations before taking security actions.

## 7. AI Investigation Workflow

1. Security events are collected and parsed.
2. Detection rules identify suspicious activity.
3. Alerts are displayed on the dashboard.
4. An analyst can start an AI investigation.
5. The AI agent uses investigation tools to examine logs and available context.
6. The investigation verdict, confidence, and execution trace are saved for review.

## 8. Testing

Run the tests locally using:

```bash
python -m pytest tests -v
```

The controlled detection accuracy report is available at:

`tests/ACCURACY.md`

## 9. Troubleshooting

### Docker is not running

- Start Docker Desktop.
- Wait until its engine is fully running.
- Retry the Docker Compose command.

### Application is not opening

Check application logs:

```bash
docker compose logs -f app
```

Confirm that port `8000` is available.

### AI model is missing

Download the model again:

```bash
docker exec soc-triage-ollama ollama pull qwen2.5:1.5b
```

### AI investigation is failing

Check Ollama logs:

```bash
docker compose logs -f ollama
```

Restart the application:

```bash
docker compose restart
```

## 10. Stop and Uninstall

To stop the application:

```bash
docker compose down
```

This stops and removes the containers while retaining the named Ollama model volume and local project data.

To completely remove the containers and the downloaded Ollama model volume:

```bash
docker compose down -v
```

**Warning:** The `-v` option deletes the named Docker volume containing the downloaded AI model. Back up any important project data before deleting the project folder.

## 11. Responsible Use and Limitations

AI-generated verdicts are advisory and must be reviewed by a human analyst. This project is a prototype intended for educational and demonstration purposes, not a replacement for a production SOC or a validated enterprise security product.

Detection accuracy results are based on a small synthetic test dataset and should not be interpreted as production-level performance.

## 12. Project Status

Version 1.0.0 – December 2026

Developed as an AI Engineering internship project.
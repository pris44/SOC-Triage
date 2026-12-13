@echo off
echo =====================================
echo    SOC TRIAGE - DOCKER SETUP
echo =====================================

docker compose up -d --build

if errorlevel 1 (
    echo Docker setup failed. Check Docker Desktop.
    pause
    exit /b 1
)

echo Waiting for Ollama...
timeout /t 15 /nobreak >nul

echo Downloading AI model...
docker exec soc-triage-ollama ollama pull qwen2.5:1.5b

if errorlevel 1 (
    echo Model download failed. Run setup.bat again.
    pause
    exit /b 1
)

echo.
echo SOC Triage is ready!
echo Open http://127.0.0.1:8000
pause
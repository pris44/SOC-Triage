# Changelog

## Version 1.0.0 — December 10, 2026

### Added
- FastAPI-based SOC triage dashboard.
- Linux authentication log ingestion.
- Windows event log ingestion.
- Brute-force login detection.
- Alert details and case management.
- AI-assisted investigations using Ollama and Qwen 2.5 1.5B.
- Investigation tool traces and run history.
- Daily SOC report generation.
- Automated tests for parsers, detection and agent tools.

### Fixed
- Corrected alert detail page case handling.
- Fixed investigation result saving.
- Improved local Ollama API connectivity.

### Known Limitations
- Preliminary evaluation uses two planted incidents.
- Analyst login and Docker Compose packaging are not included in this release.
- AI verdicts require human review.
